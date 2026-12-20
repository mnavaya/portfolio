#!/usr/bin/env python3
"""A cautious overbooking simulation on the held-out test period.

Run from the project root, after the baseline training:

    python src/overbooking_sim.py

Inputs
------
data/processed/test_scored.csv      October–December 2025 appointments with
                                    predicted no-show probability.
data/raw/daily_capacity.csv         Per-clinician slot capacity per clinic day.

Outputs
-------
reports/overbooking_simulation.csv
reports/overbooking_simulation.png
reports/overbooking_clinician_days.csv   Clinician-day detail used by the simulation.

Unit of analysis
----------------
Overbooking is decided per clinician per day, because each clinician has their
own slot grid (27 slots on a weekday, 12 on a Saturday). There are 278
clinician-days across the 76 test clinic days. Results are then rolled up to
clinic days and to the whole test period.

Policy
------
For each clinician-day:
    expected_attended = sum(1 - p_hat) over that clinician's booked appointments
    expected_utilization = expected_attended / slot_capacity
    if expected_utilization < threshold:
        extra = min(cap, floor(slot_capacity - expected_attended))
    else:
        extra = 0
The floor on the gap means the extra bookings never exceed the number of slots
the model expects to be left empty.

Evaluation (against OBSERVED attendance, never booked volume)
-------------------------------------------------------------
Two attendance scenarios for the extra bookings:
  * worst_case  — every extra booking shows up (attended_extra = extra).
  * expected    — extra bookings show at the clinician-day's expected show
                  rate q = expected_attended / booked (attended_extra = extra * q).
                  If a clinician-day has no bookings, q is the overall test show rate.
A third, probabilistic column set treats extra attendees as Binomial(extra, q)
and reports the expected number of overflow clinician-days and visits.

Definitions
-----------
idle slots        = max(capacity - attended, 0), summed over clinician-days
overflow          = attended > capacity for a clinician-day
overflow day      = a clinic day on which at least one clinician overflowed
mean utilization  = mean over the 76 clinic days of (attended / capacity),
                    the same definition as reports/metrics.json
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binom

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

THRESHOLDS = [0.60, 0.65, 0.70, 0.80, 0.85]
CAPS = [1, 2]
RECOMMENDED = (0.85, 1)

NAVY = "#1B3A4B"
TEAL = "#2A6F7F"
CORAL = "#C45C4A"
GOLD = "#C9A227"
SLATE = "#5C6B73"


def build_clinician_days() -> pd.DataFrame:
    scored = pd.read_csv(PROCESSED / "test_scored.csv", parse_dates=["appointment_datetime"])
    scored["date"] = scored["appointment_datetime"].dt.normalize()
    cap = pd.read_csv(RAW / "daily_capacity.csv", parse_dates=["date"])
    cap = cap[cap["date"] >= scored["date"].min()].copy()

    g = (
        scored.assign(attended=1 - scored["no_show"], expected=1 - scored["no_show_probability"])
        .groupby(["date", "clinician_id"])
        .agg(booked=("no_show", "size"), observed_attended=("attended", "sum"), expected_attended=("expected", "sum"))
        .reset_index()
    )
    cd = cap.merge(g, on=["date", "clinician_id"], how="left")
    for col in ["booked", "observed_attended", "expected_attended"]:
        cd[col] = cd[col].fillna(0)
    overall_show = float(1 - scored["no_show_probability"].mean())
    cd["expected_show_rate"] = np.where(cd["booked"] > 0, cd["expected_attended"] / cd["booked"].where(cd["booked"] > 0, 1), overall_show)
    cd["expected_utilization"] = cd["expected_attended"] / cd["slot_capacity"]
    cd["observed_utilization"] = cd["observed_attended"] / cd["slot_capacity"]
    return cd.sort_values(["date", "clinician_id"]).reset_index(drop=True)


def extra_slots(cd: pd.DataFrame, threshold: float, cap: int) -> np.ndarray:
    gap = np.floor(cd["slot_capacity"] - cd["expected_attended"]).clip(lower=0)
    eligible = cd["expected_utilization"] < threshold
    return np.where(eligible, np.minimum(cap, gap), 0).astype(int)


def day_utilization(cd: pd.DataFrame, attended: np.ndarray) -> float:
    tmp = pd.DataFrame({"date": cd["date"], "att": attended, "cap": cd["slot_capacity"]})
    d = tmp.groupby("date").sum()
    return float((d["att"] / d["cap"]).mean())


def binomial_overflow(capacity: np.ndarray, observed: np.ndarray, extra: np.ndarray, q: np.ndarray) -> tuple[float, float]:
    exp_cd, exp_visits = 0.0, 0.0
    for c, o, e, qq in zip(capacity, observed, extra, q):
        if e <= 0:
            exp_cd += float(o > c)
            exp_visits += max(o - c, 0)
            continue
        headroom = c - o  # extra attendees allowed before overflow
        k = np.arange(e + 1)
        pmf = binom.pmf(k, e, qq)
        exp_cd += float(pmf[k > headroom].sum())
        exp_visits += float((np.maximum(k - headroom, 0) * pmf).sum())
    return exp_cd, exp_visits


def evaluate(cd: pd.DataFrame, policy: str, threshold: float | None, cap: int, base_idle: float) -> dict:
    extra = np.zeros(len(cd), dtype=int) if threshold is None else extra_slots(cd, threshold, cap)
    capacity = cd["slot_capacity"].to_numpy()
    observed = cd["observed_attended"].to_numpy()
    q = cd["expected_show_rate"].to_numpy()
    row = {
        "policy": policy,
        "utilization_threshold": threshold if threshold is not None else np.nan,
        "cap_per_clinician_day": cap,
        "clinician_days_eligible": int((extra > 0).sum()),
        "extra_slots_added": int(extra.sum()),
        "baseline_idle_slots": int(base_idle),
    }
    for scenario, attended_extra in [("worst_case", extra.astype(float)), ("expected", extra * q)]:
        attended = observed + attended_extra
        idle = np.maximum(capacity - attended, 0).sum()
        overflow = np.maximum(attended - capacity, 0)
        overflow_cd = attended > capacity + 1e-9
        overflow_days = cd.assign(_o=overflow_cd).groupby("date")["_o"].any().sum()
        row[f"{scenario}_idle_slots"] = float(idle)
        row[f"{scenario}_idle_slots_reduced"] = float(base_idle - idle)
        row[f"{scenario}_overflow_clinician_days"] = int(overflow_cd.sum())
        row[f"{scenario}_overflow_days"] = int(overflow_days)
        row[f"{scenario}_overflow_visits"] = float(overflow.sum())
        row[f"{scenario}_mean_utilization"] = day_utilization(cd, attended)
    e_cd, e_visits = binomial_overflow(capacity, observed, extra, q)
    row["binomial_expected_overflow_clinician_days"] = e_cd
    row["binomial_expected_overflow_visits"] = e_visits
    row["recommended"] = threshold is not None and np.isclose(threshold, RECOMMENDED[0]) and cap == RECOMMENDED[1]
    return row


def run_policies(cd: pd.DataFrame) -> pd.DataFrame:
    base_idle = float(np.maximum(cd["slot_capacity"] - cd["observed_attended"], 0).sum())
    rows = [evaluate(cd, "baseline_no_overbooking", None, 0, base_idle)]
    for th in THRESHOLDS:
        for cap in CAPS:
            rows.append(evaluate(cd, f"cap{cap}_if_expected_util_below_{int(round(th * 100))}pct", th, cap, base_idle))
    return pd.DataFrame(rows)


def plot_simulation(res: pd.DataFrame, cd: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")

    # Panel 1: headroom distribution
    headroom = cd["slot_capacity"] - cd["observed_attended"]
    bins = np.arange(headroom.min() - 0.5, headroom.max() + 1.5, 1)
    axes[0].hist(headroom, bins=bins, color=TEAL, alpha=0.85, zorder=3)
    axes[0].set_ylim(0, axes[0].get_ylim()[1] * 1.22)
    axes[0].axvline(2, color=CORAL, ls="--", lw=1.5, label="Largest cap tested: 2 extra per clinician-day")
    style_axes(axes[0], "Unfilled slots per clinician-day (observed)", "Slot capacity − observed attendance", "Clinician-days")
    axes[0].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.0))
    axes[0].text(0.98, 0.86, f"Smallest headroom observed: {int(headroom.min())}", transform=axes[0].transAxes, ha="right", fontsize=8, color=SLATE)

    # Panel 2: idle slots reduced
    pol = res[res["cap_per_clinician_day"] > 0].copy()
    pol["label"] = pol.apply(lambda r: f"<{r['utilization_threshold']:.0%}\ncap {int(r['cap_per_clinician_day'])}", axis=1)
    x = np.arange(len(pol))
    w = 0.38
    axes[1].bar(x - w / 2, pol["worst_case_idle_slots_reduced"], width=w, color=GOLD, label="Worst case: all extra bookings show", zorder=3)
    axes[1].bar(x + w / 2, pol["expected_idle_slots_reduced"], width=w, color=TEAL, label="Expected: extras show at predicted rate", zorder=3)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(pol["label"], fontsize=8)
    style_axes(axes[1], f"Idle slots reduced vs baseline ({int(res['baseline_idle_slots'].iloc[0]):,} idle)", "Expected-utilization threshold / cap", "Idle slots reduced")
    axes[1].legend(frameon=False, fontsize=8)

    # Panel 3: utilization
    labels = ["Baseline"] + pol["label"].tolist()
    xx = np.arange(len(labels))
    axes[2].plot(xx, [res["worst_case_mean_utilization"].iloc[0]] + pol["worst_case_mean_utilization"].tolist(), color=GOLD, marker="o", lw=2, label="Worst case")
    axes[2].plot(xx, [res["expected_mean_utilization"].iloc[0]] + pol["expected_mean_utilization"].tolist(), color=TEAL, marker="s", lw=2, label="Expected")
    axes[2].axhline(1.0, color="#B8C0C4", ls="--", lw=1)
    rec_idx = 1 + int(np.where(pol["recommended"].to_numpy())[0][0])
    axes[2].scatter([rec_idx], [res.loc[res["recommended"], "expected_mean_utilization"].iloc[0]], s=180, facecolors="none", edgecolors=NAVY, lw=2, zorder=5, label="Recommended: <85%, cap 1")
    axes[2].set_xticks(xx)
    axes[2].set_xticklabels(labels, fontsize=8)
    axes[2].set_ylim(0.5, 0.75)
    axes[2].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    style_axes(axes[2], "Mean observed utilization (76 clinic days)", "", "Attended / slot capacity")
    axes[2].legend(frameon=False, fontsize=8, loc="upper left")

    fig.suptitle(
        "Cautious overbooking simulation — Oct–Dec 2025 test period, evaluated against observed attendance (synthetic data)",
        color=NAVY, fontsize=12, x=0.01, ha="left", fontweight="bold",
    )
    fig.savefig(path, dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def style_axes(ax, title: str, xlabel: str = "", ylabel: str = "") -> None:
    ax.set_title(title, loc="left", color=NAVY, fontsize=12, pad=8, fontweight="bold")
    ax.set_xlabel(xlabel, color=SLATE)
    ax.set_ylabel(ylabel, color=SLATE)
    ax.tick_params(colors=SLATE, labelsize=9)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#D0D5D8")
    ax.grid(True, color="#EEF1F2", linewidth=0.8)
    ax.set_axisbelow(True)


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    cd = build_clinician_days()
    cd.to_csv(REPORTS / "overbooking_clinician_days.csv", index=False, float_format="%.6f")
    res = run_policies(cd)
    res.to_csv(REPORTS / "overbooking_simulation.csv", index=False, float_format="%.6f")
    plot_simulation(res, cd, REPORTS / "overbooking_simulation.png")

    headroom = cd["slot_capacity"] - cd["observed_attended"]
    summary = {
        "n_clinic_days": int(cd["date"].nunique()),
        "n_clinician_days": int(len(cd)),
        "min_observed_headroom_per_clinician_day": int(headroom.min()),
        "max_expected_utilization_clinician_day": float(cd["expected_utilization"].max()),
    }
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(json.dumps(summary, indent=2))
    cols = [
        "policy", "clinician_days_eligible", "extra_slots_added",
        "worst_case_idle_slots_reduced", "worst_case_overflow_days", "worst_case_overflow_visits", "worst_case_mean_utilization",
        "expected_idle_slots_reduced", "expected_overflow_days", "expected_overflow_visits", "expected_mean_utilization",
        "binomial_expected_overflow_visits",
    ]
    print(res[cols].round(4).to_string(index=False))
    print("\nWrote reports/overbooking_simulation.{csv,png} and reports/overbooking_clinician_days.csv")


if __name__ == "__main__":
    main()
