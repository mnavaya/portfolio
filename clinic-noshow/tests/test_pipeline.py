"""Lightweight smoke and invariant tests for the clinic no-show pipeline.

Run from the project root after the pipeline has been executed:

    pytest -q

The tests read the artifacts written by generate_synthetic.py,
train_baseline.py, reminder_policy.py, and overbooking_sim.py. If an artifact
is missing, the test is skipped with a hint to run the pipeline.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"


def need(path: Path) -> Path:
    if not path.exists():
        pytest.skip(f"{path.relative_to(ROOT)} missing — run the pipeline first")
    return path


# ---------------------------------------------------------------- data
def test_raw_data_integrity():
    appts = pd.read_csv(need(RAW / "synthetic_appointments.csv"), parse_dates=["appointment_datetime"])
    assert len(appts) > 20_000
    assert appts["appointment_id"].is_unique
    assert set(appts["no_show"].unique()) <= {0, 1}
    assert set(appts["reminder_sent"].unique()) <= {0, 1}
    assert (appts["lead_time_days"] >= 0).all()
    # Same-day bookings never receive an SMS in this synthetic clinic.
    assert (appts.loc[appts["lead_time_days"] == 0, "reminder_sent"] == 0).all()
    # History features are non-negative and prior no-shows cannot exceed prior visits.
    assert (appts["prior_no_shows"] >= 0).all()
    assert (appts["prior_no_shows"] <= appts["prior_visits"]).all()
    assert 0.15 < appts["no_show"].mean() < 0.35


def test_time_split_is_chronological():
    train = pd.read_csv(need(PROCESSED / "train.csv"), parse_dates=["appointment_datetime"])
    test = pd.read_csv(need(PROCESSED / "test_scored.csv"), parse_dates=["appointment_datetime"])
    split = pd.Timestamp("2025-10-01")
    assert (train["appointment_datetime"] < split).all()
    assert (test["appointment_datetime"] >= split).all()
    assert set(train["appointment_id"]).isdisjoint(set(test["appointment_id"]))


# ---------------------------------------------------------------- model scoring
def test_scored_test_set_probabilities():
    test = pd.read_csv(need(PROCESSED / "test_scored.csv"))
    p = test["no_show_probability"]
    assert p.notna().all()
    assert ((p >= 0) & (p <= 1)).all()
    metrics = json.loads(need(REPORTS / "metrics.json").read_text())
    assert test["model_used"].nunique() == 1
    assert test["model_used"].iloc[0] == metrics["primary_model"]
    briers = {m["model"]: m["brier"] for m in metrics["metrics"]}
    assert metrics["primary_model"] == min(briers, key=briers.get)


def test_daily_utilization_matches_scores():
    test = pd.read_csv(need(PROCESSED / "test_scored.csv"), parse_dates=["appointment_datetime"])
    daily = pd.read_csv(need(PROCESSED / "daily_utilization.csv"), parse_dates=["date"])
    test["date"] = test["appointment_datetime"].dt.normalize()
    exp = test.groupby("date")["no_show_probability"].apply(lambda s: (1 - s).sum())
    merged = daily.set_index("date")["expected_attended"].reindex(exp.index)
    assert np.allclose(merged.to_numpy(), exp.to_numpy())
    assert (daily["n_booked"] <= daily["slot_capacity"]).all()
    assert len(daily) == 76


# ---------------------------------------------------------------- reminder policy
def test_error_analysis_slices_partition_test_set():
    err = pd.read_csv(need(REPORTS / "error_analysis.csv"))
    n_test = len(pd.read_csv(PROCESSED / "test_scored.csv"))
    for slice_name, g in err[err["slice"] != "overall"].groupby("slice"):
        assert g["n"].sum() == n_test, slice_name
        assert g["no_shows"].sum() == err.loc[err["slice"] == "overall", "no_shows"].iloc[0]
    assert {"service_type", "lead_time_band", "month", "season", "distance_band", "prior_no_shows"} <= set(err["slice"])
    assert np.allclose(err["calibration_error"], err["mean_predicted"] - err["no_show_rate"], atol=1e-5)


def test_reminder_policy_outputs():
    import reminder_policy as rp

    pol = pd.read_csv(need(REPORTS / "reminder_policy.csv"))
    df = rp.add_bands(rp.load_scored())
    assert set(pol["rule"]) == {"A_unreminded_only", "B_any_reminder_status"}
    assert pol["recommended"].sum() == 1
    for rule, g in pol.groupby("rule"):
        g = g.sort_values("threshold")
        # Raising the threshold can never send more messages or lower precision much by construction;
        # message counts must be monotone non-increasing.
        assert (g["reminders_sent"].diff().dropna() <= 0).all()
        assert (g["recall"].diff().dropna() <= 1e-12).all()
    a = pol[pol["rule"] == "A_unreminded_only"]
    # Rule A only messages appointments without an SMS yet.
    assert (a["reminders_sent"] <= (df["reminder_sent"] == 0).sum()).all()
    # Recompute the recommended row directly from the scored test set.
    rec = pol[pol["recommended"]].iloc[0]
    flag = (df["no_show_probability"] >= rec["threshold"]) & (df["reminder_sent"] == 0)
    assert int(flag.sum()) == rec["reminders_sent"]
    assert np.isclose(df.loc[flag, "no_show"].mean(), rec["precision"])
    pool_ns = ((df["reminder_sent"] == 0) & (df["no_show"] == 1)).sum()
    assert np.isclose(df.loc[flag, "no_show"].sum() / pool_ns, rec["recall"])
    assert (REPORTS / "error_analysis.png").exists()
    assert (REPORTS / "reminder_policy.png").exists()


# ---------------------------------------------------------------- overbooking
def test_overbooking_invariants():
    sim = pd.read_csv(need(REPORTS / "overbooking_simulation.csv"))
    cd = pd.read_csv(need(REPORTS / "overbooking_clinician_days.csv"))
    assert cd["date"].nunique() == 76
    base = sim[sim["policy"] == "baseline_no_overbooking"].iloc[0]
    assert base["extra_slots_added"] == 0
    for _, r in sim.iterrows():
        cap = int(r["cap_per_clinician_day"])
        # Extra slots respect the per-clinician-day cap.
        assert r["extra_slots_added"] <= cap * r["clinician_days_eligible"]
        # Expected-show scenario never fills more idle slots than the worst case.
        assert r["expected_idle_slots_reduced"] <= r["worst_case_idle_slots_reduced"] + 1e-9
        # Idle slots reduced cannot exceed extra slots added.
        assert r["worst_case_idle_slots_reduced"] <= r["extra_slots_added"] + 1e-9
        # Utilization is between baseline and 1 + small tolerance for any overflow.
        assert r["expected_mean_utilization"] >= base["expected_mean_utilization"] - 1e-9
    # Higher cap at the same threshold adds at least as many extra slots.
    pol = sim[sim["cap_per_clinician_day"] > 0]
    for _, g in pol.groupby("utilization_threshold"):
        g = g.sort_values("cap_per_clinician_day")
        assert g["extra_slots_added"].is_monotonic_increasing
    assert (REPORTS / "overbooking_simulation.png").exists()


def test_overbooking_extra_never_exceeds_expected_gap():
    import overbooking_sim as ob

    cd = ob.build_clinician_days()
    for th in ob.THRESHOLDS:
        for cap in ob.CAPS:
            extra = ob.extra_slots(cd, th, cap)
            gap = np.floor(cd["slot_capacity"] - cd["expected_attended"]).clip(lower=0)
            assert (extra <= gap).all()
            assert (extra <= cap).all()
            assert (extra[cd["expected_utilization"] >= th] == 0).all()


def test_dashboard_syntax():
    import py_compile

    py_compile.compile(str(ROOT / "src" / "app.py"), doraise=True)
