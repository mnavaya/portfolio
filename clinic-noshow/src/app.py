#!/usr/bin/env python3
"""Streamlit dashboard for predicted no-show risk, utilization, reminder policy,
and the overbooking simulation.

Run from the project root:

    streamlit run src/app.py

This reads the already-scored test set and the report tables produced by
`train_baseline.py`, `reminder_policy.py`, and `overbooking_sim.py`. It does
not retrain a model.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"


@st.cache_data
def load_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    scored = pd.read_csv(
        PROCESSED / "test_scored.csv",
        parse_dates=["scheduled_datetime", "appointment_datetime"],
    )
    daily = pd.read_csv(PROCESSED / "daily_utilization.csv", parse_dates=["date"])
    weekly = pd.read_csv(PROCESSED / "weekly_utilization.csv", parse_dates=["week_start"])
    return scored, daily, weekly


def load_csv(path: Path) -> pd.DataFrame | None:
    return pd.read_csv(path) if path.exists() else None


def missing_note(script: str) -> None:
    st.info(f"Not generated yet. From the project root run `python src/{script}`.")


def show_image(name: str) -> None:
    p = REPORTS / name
    if p.exists():
        st.image(str(p), use_container_width=True)


def tab_overview(scored: pd.DataFrame, daily: pd.DataFrame, weekly: pd.DataFrame) -> None:
    scored = scored.copy()
    scored["date"] = scored["appointment_datetime"].dt.normalize()

    min_day, max_day = daily["date"].min(), daily["date"].max()
    selected = st.sidebar.date_input(
        "Appointment date",
        value=(min_day.date(), max_day.date()),
        min_value=min_day.date(),
        max_value=max_day.date(),
    )
    risk_cut = st.sidebar.slider(
        "High-risk threshold (predicted no-show probability)",
        min_value=0.10,
        max_value=0.60,
        value=0.30,
        step=0.01,
    )

    if isinstance(selected, tuple) and len(selected) == 2:
        start, end = pd.Timestamp(selected[0]), pd.Timestamp(selected[1])
    else:
        start = end = pd.Timestamp(selected)

    vis = scored.loc[(scored["date"] >= start) & (scored["date"] <= end)].copy()
    vis_daily = daily.loc[(daily["date"] >= start) & (daily["date"] <= end)].copy()

    high = vis["no_show_probability"] >= risk_cut
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Booked appointments", f"{len(vis):,}")
    c2.metric(
        "Expected attended",
        f"{(1 - vis['no_show_probability']).sum():,.1f}",
        help="Sum of 1 − predicted no-show probability.",
    )
    c3.metric("High-risk appointments", f"{int(high.sum()):,}")
    if len(vis_daily):
        c4.metric("Mean expected utilization", f"{vis_daily['expected_utilization'].mean():.0%}")

    st.subheader("Daily utilization")
    chart_df = vis_daily.set_index("date")[
        ["slot_capacity", "n_booked", "expected_attended", "observed_attended"]
    ].rename(
        columns={
            "slot_capacity": "Slot capacity",
            "n_booked": "Booked",
            "expected_attended": "Expected attended",
            "observed_attended": "Observed attended",
        }
    )
    st.line_chart(chart_df)

    st.subheader("Weekly utilization")
    week_mask = (weekly["week_start"] >= start) & (weekly["week_start"] <= end + pd.Timedelta(days=6))
    st.dataframe(
        weekly.loc[week_mask][
            [
                "year",
                "iso_week",
                "week_start",
                "n_booked",
                "slot_capacity",
                "expected_attended",
                "observed_attended",
                "expected_utilization",
                "booked_utilization",
            ]
        ].style.format(
            {
                "expected_attended": "{:.1f}",
                "expected_utilization": "{:.1%}",
                "booked_utilization": "{:.1%}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Appointment risk table")
    st.caption("Sorted by predicted no-show probability. Use this list to target reminders.")
    show_cols = [
        "appointment_datetime",
        "clinician_id",
        "service_type",
        "age_group",
        "lead_time_days",
        "distance_band",
        "reminder_sent",
        "prior_no_shows",
        "no_show_probability",
        "no_show",
    ]
    table = vis.sort_values("no_show_probability", ascending=False)[show_cols]
    st.dataframe(
        table.head(200).style.format({"no_show_probability": "{:.2f}"}),
        use_container_width=True,
        hide_index=True,
        height=420,
    )

    if (REPORTS / "roc_pr_curves.png").exists():
        st.subheader("Model diagnostics")
        cols = st.columns(2)
        cols[0].image(str(REPORTS / "roc_pr_curves.png"))
        cols[1].image(str(REPORTS / "calibration.png"))


def tab_reminders() -> None:
    err = load_csv(REPORTS / "error_analysis.csv")
    pol = load_csv(REPORTS / "reminder_policy.csv")
    if err is None or pol is None:
        missing_note("reminder_policy.py")
        return

    st.subheader("Where the model is right and wrong")
    st.caption(
        "Calibration error = mean predicted probability − observed no-show rate. "
        "Negative means the model under-predicts no-shows in that group."
    )
    st.dataframe(
        err.style.format(
            {
                "share_of_test": "{:.1%}",
                "no_show_rate": "{:.1%}",
                "mean_predicted": "{:.3f}",
                "calibration_error": "{:+.3f}",
                "brier": "{:.3f}",
                "roc_auc": "{:.3f}",
                "sms_rate": "{:.1%}",
            },
            na_rep="—",
        ),
        use_container_width=True,
        hide_index=True,
    )
    show_image("error_analysis.png")

    st.subheader("SMS reminder policy sweep")
    st.caption(
        "Rule A: send a targeted SMS if predicted risk ≥ τ and no SMS has been sent yet. "
        "Rule B: target everyone at or above τ regardless of prior SMS. "
        "Targeting only — this does not estimate how many no-shows a reminder prevents."
    )
    rule_names = {
        "A_unreminded_only": "Rule A: p̂ ≥ τ and no SMS yet",
        "B_any_reminder_status": "Rule B: p̂ ≥ τ, any SMS status",
    }
    view = pol.copy()
    view["rule"] = view["rule"].map(rule_names).fillna(view["rule"])
    st.dataframe(
        view[
            [
                "rule",
                "threshold",
                "reminders_sent",
                "reminders_per_week",
                "pct_of_appointments_flagged",
                "precision",
                "recall",
                "lift_vs_pool_rate",
                "recommended",
            ]
        ].style.format(
            {
                "threshold": "{:.2f}",
                "reminders_per_week": "{:.1f}",
                "pct_of_appointments_flagged": "{:.1%}",
                "precision": "{:.1%}",
                "recall": "{:.1%}",
                "lift_vs_pool_rate": "{:.2f}×",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
    rec = pol[pol["recommended"].astype(bool)]
    if len(rec):
        r = rec.iloc[0]
        st.success(
            f"Recommended operating rule: Rule A at τ = {r['threshold']:.2f} — "
            f"{int(r['reminders_sent']):,} messages over the test period "
            f"(≈ {r['reminders_per_week']:.0f} per week), precision {r['precision']:.1%}, "
            f"recall {r['recall']:.1%} of no-shows among appointments with no SMS yet."
        )
    show_image("reminder_policy.png")


def tab_overbooking() -> None:
    sim = load_csv(REPORTS / "overbooking_simulation.csv")
    if sim is None:
        missing_note("overbooking_sim.py")
        return
    st.subheader("Cautious overbooking simulation")
    st.caption(
        "Extra slots are added per clinician per day only when that clinician-day's expected "
        "utilization is below the threshold, capped at 1 or 2 extra slots and never more than the "
        "expected gap to capacity. Evaluated against observed attendance. "
        "Worst case = every extra booking shows; expected = extra bookings show at the predicted rate."
    )
    cols = [
        "policy",
        "clinician_days_eligible",
        "extra_slots_added",
        "worst_case_idle_slots_reduced",
        "expected_idle_slots_reduced",
        "worst_case_overflow_days",
        "worst_case_overflow_visits",
        "expected_overflow_days",
        "expected_overflow_visits",
        "worst_case_mean_utilization",
        "expected_mean_utilization",
        "recommended",
    ]
    st.dataframe(
        sim[cols].style.format(
            {
                "expected_idle_slots_reduced": "{:.1f}",
                "worst_case_idle_slots_reduced": "{:.0f}",
                "worst_case_overflow_visits": "{:.0f}",
                "expected_overflow_visits": "{:.1f}",
                "worst_case_mean_utilization": "{:.1%}",
                "expected_mean_utilization": "{:.1%}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
    show_image("overbooking_simulation.png")


def main() -> None:
    st.set_page_config(page_title="Clinic no-show & utilization", layout="wide")
    st.title("Clinic no-show risk and utilization")
    st.caption(
        "Synthetic Harare outpatient data for a portfolio model — not real patient records. "
        "Figures are the October–December 2025 test window."
    )

    if not (PROCESSED / "test_scored.csv").exists():
        st.error(
            "No scored test set found. From the project root run "
            "`python src/generate_synthetic.py` and then `python src/train_baseline.py`."
        )
        return

    scored, daily, weekly = load_tables()
    t1, t2, t3 = st.tabs(["Risk & utilization", "Reminder policy", "Overbooking simulation"])
    with t1:
        tab_overview(scored, daily, weekly)
    with t2:
        tab_reminders()
    with t3:
        tab_overbooking()


if __name__ == "__main__":
    main()
