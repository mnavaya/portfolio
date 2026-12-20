#!/usr/bin/env python3
"""Generate synthetic outpatient appointment data for a Harare clinic.

THIS DATASET IS ENTIRELY SYNTHETIC. It does not contain records from any
real patient, clinician, or clinic. It is a portfolio stand-in for the
planned Morut Medical Clinic concept in Harare, Zimbabwe, so that a
no-show model and utilization dashboard can be built without PHI.

Clinic operating assumptions
----------------------------
- Calendar year 2025, closed on Sundays and Zimbabwe public holidays.
- Open Monday–Friday 08:00–17:00 and Saturday 08:00–12:00 (local time).
- Four clinicians; all four work weekdays, two work Saturday mornings.
- 20-minute slots (27 weekday slots / clinician, 12 Saturday slots).
- Not every slot is booked (fill rate varies by weekday).

No-show data-generating process (intended overall rate ~20–25%)
---------------------------------------------------------------
Risk rises with longer lead time, prior no-shows, transport barriers,
rainy-season travel (the flag covers November through March;
Harare rains usually start around mid-November),
cash payment (vs medical aid), general / lab visits, holiday-adjacent
days, Mondays and Saturdays, and a small patient-level frailty term.
Risk falls when an SMS reminder is sent, for immunization and regular
chronic/HIV-NCD follow-up, and somewhat for older working-age adults.

Reminders are sent to most (not all) appointments booked at least one
day ahead. Same-day bookings do not receive an advance SMS.

The public_holiday column is 0 for every booked appointment because the
clinic is closed on holidays. holiday_adjacent marks the working day
before or after a public holiday, which is the useful operational flag.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

CALENDAR_START = pd.Timestamp("2025-01-01")
CALENDAR_END = pd.Timestamp("2025-12-31")

# Zimbabwe public holidays observed in 2025.
# Easter Sunday 2025 is 20 April, so Good Friday coincides with Independence Day.
ZIMBABWE_HOLIDAYS_2025 = {
    pd.Timestamp("2025-01-01"): "New Year's Day",
    pd.Timestamp("2025-02-21"): "Robert Gabriel Mugabe National Youth Day",
    pd.Timestamp("2025-04-18"): "Independence Day / Good Friday",
    pd.Timestamp("2025-04-21"): "Easter Monday",
    pd.Timestamp("2025-05-01"): "Workers' Day",
    pd.Timestamp("2025-05-26"): "Africa Day (observed)",  # 25 May is a Sunday
    pd.Timestamp("2025-08-11"): "Heroes' Day",
    pd.Timestamp("2025-08-12"): "Defence Forces Day",
    pd.Timestamp("2025-12-22"): "National Unity Day",
    pd.Timestamp("2025-12-25"): "Christmas Day",
    pd.Timestamp("2025-12-26"): "Boxing Day",
}

CLINICIANS = [
    {
        "clinician_id": "C1",
        "role": "medical_officer",
        "works_saturday": False,
        "services": [("general_consult", 0.55), ("chronic_hiv_ncd", 0.45)],
    },
    {
        "clinician_id": "C2",
        "role": "medical_officer",
        "works_saturday": True,
        "services": [("general_consult", 0.40), ("antenatal", 0.60)],
    },
    {
        "clinician_id": "C3",
        "role": "nurse",
        "works_saturday": True,
        "services": [
            ("child_immunization", 0.45),
            ("antenatal", 0.25),
            ("general_consult", 0.30),
        ],
    },
    {
        "clinician_id": "C4",
        "role": "clinical_officer",
        "works_saturday": False,
        "services": [
            ("lab", 0.45),
            ("chronic_hiv_ncd", 0.35),
            ("general_consult", 0.20),
        ],
    },
]

AGE_GROUPS = ["0-5", "6-17", "18-35", "36-50", "51-65", "65+"]
DISTANCE_BANDS = ["nearby_under_5km", "moderate_5_15km", "far_over_15km"]
SERVICE_TYPES = [
    "general_consult",
    "antenatal",
    "chronic_hiv_ncd",
    "child_immunization",
    "lab",
]

# Weekday fill rates: Monday demand is highest; Saturday walk-in/booked mix is lower.
FILL_RATE = {0: 0.90, 1: 0.86, 2: 0.85, 3: 0.84, 4: 0.80, 5: 0.74}

TARGET_NO_SHOW_RATE = 0.22
N_PATIENTS = 5200


def sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -20, 20)
    return 1.0 / (1.0 + np.exp(-x))


def is_rainy_season(month: int) -> bool:
    """Rainy-season flag: November through March (Harare rains usually start around mid-November)."""
    return month in {11, 12, 1, 2, 3}


def holiday_adjacent_dates(holidays: set[pd.Timestamp]) -> set[pd.Timestamp]:
    """Working days immediately before or after a closed public holiday."""
    adjacent: set[pd.Timestamp] = set()
    for h in holidays:
        for delta in (-1, 1):
            d = h + pd.Timedelta(days=delta)
            if d.day_of_week <= 5 and d not in holidays:
                adjacent.add(d.normalize())
    return adjacent


def weekday_slots(works_saturday: bool) -> list[int]:
    """Return hour:minute starting times as minutes from midnight."""
    # 20-minute slots, 08:00-17:00 weekdays (27 slots) or 08:00-12:00 Saturday (12).
    weekday = list(range(8 * 60, 17 * 60, 20))
    saturday = list(range(8 * 60, 12 * 60, 20))
    return saturday if works_saturday else weekday


def build_capacity_calendar() -> pd.DataFrame:
    holidays = set(ZIMBABWE_HOLIDAYS_2025)
    rows = []
    for day in pd.date_range(CALENDAR_START, CALENDAR_END, freq="D"):
        dow = int(day.day_of_week)
        if dow == 6 or day.normalize() in holidays:
            continue
        for clin in CLINICIANS:
            if dow == 5 and not clin["works_saturday"]:
                continue
            n_slots = 12 if dow == 5 else 27
            rows.append(
                {
                    "date": day.normalize(),
                    "clinician_id": clin["clinician_id"],
                    "clinician_role": clin["role"],
                    "day_of_week": day.day_name(),
                    "slot_capacity": n_slots,
                }
            )
    return pd.DataFrame(rows)


def sample_lead_time_days(rng: np.random.Generator, size: int) -> np.ndarray:
    """Mixture: many short bookings, a thinner tail of 2–8 week bookings."""
    bucket = rng.choice([0, 1, 2, 3], size=size, p=[0.38, 0.36, 0.20, 0.06])
    lead = np.empty(size, dtype=int)
    mask = bucket == 0
    lead[mask] = rng.integers(0, 3, size=mask.sum())
    mask = bucket == 1
    lead[mask] = rng.integers(3, 15, size=mask.sum())
    mask = bucket == 2
    lead[mask] = rng.integers(15, 31, size=mask.sum())
    mask = bucket == 3
    lead[mask] = rng.integers(31, 61, size=mask.sum())
    return lead


def generate_patients(rng: np.random.Generator, n: int = N_PATIENTS) -> pd.DataFrame:
    """Static patient attributes plus a latent frailty used only in the DGP."""
    # Age mix of a small Harare outpatient clinic: plenty of working-age adults,
    # a sizable under-5 / immunization panel, and a chronic-care tail.
    age_group = rng.choice(
        AGE_GROUPS,
        size=n,
        p=[0.14, 0.10, 0.32, 0.22, 0.14, 0.08],
    )
    # Slight female majority, typical of primary / outpatient mix.
    sex = rng.choice(["F", "M"], size=n, p=[0.58, 0.42])
    # Force children 0-5 and antenatal-eligible women later via service rules.
    distance_band = rng.choice(
        DISTANCE_BANDS,
        size=n,
        p=[0.42, 0.38, 0.20],
    )
    # Medical aid coverage is limited; cash is still common.
    payment_type = rng.choice(
        ["cash", "medical_aid"],
        size=n,
        p=[0.68, 0.32],
    )
    # Preferred service family, used as a sampling bias (not a hard constraint).
    preferred = []
    for ag, sx in zip(age_group, sex):
        if ag == "0-5":
            preferred.append("child_immunization")
        elif ag == "6-17":
            preferred.append(rng.choice(["general_consult", "lab"], p=[0.7, 0.3]))
        elif sx == "F" and ag == "18-35":
            preferred.append(
                rng.choice(
                    ["antenatal", "general_consult", "lab", "chronic_hiv_ncd"],
                    p=[0.40, 0.35, 0.10, 0.15],
                )
            )
        elif ag in {"36-50", "51-65", "65+"}:
            preferred.append(
                rng.choice(
                    ["chronic_hiv_ncd", "general_consult", "lab"],
                    p=[0.50, 0.35, 0.15],
                )
            )
        else:
            preferred.append(
                rng.choice(
                    ["general_consult", "lab", "chronic_hiv_ncd"],
                    p=[0.60, 0.20, 0.20],
                )
            )
    frailty = rng.normal(0.0, 0.28, size=n)
    return pd.DataFrame(
        {
            "patient_id": [f"P{i:05d}" for i in range(1, n + 1)],
            "age_group": age_group,
            "sex": sex,
            "distance_band": distance_band,
            "payment_type": payment_type,
            "preferred_service": preferred,
            "frailty": frailty,
        }
    )


def compatible_service(age_group: str, sex: str, service: str) -> bool:
    if service == "antenatal" and not (sex == "F" and age_group in {"18-35", "36-50"}):
        return False
    if service == "child_immunization" and age_group not in {"0-5", "6-17"}:
        return False
    return True


def draw_service(
    rng: np.random.Generator,
    clinician: dict,
    patient: pd.Series,
) -> str:
    labels, probs = zip(*clinician["services"])
    labels = list(labels)
    probs = np.array(probs, dtype=float)
    # Boost the patient's preferred service when the clinician offers it.
    if patient["preferred_service"] in labels:
        idx = labels.index(patient["preferred_service"])
        probs[idx] *= 2.5
        probs /= probs.sum()
    for _ in range(8):
        service = rng.choice(labels, p=probs)
        if compatible_service(patient["age_group"], patient["sex"], service):
            return service
    # Fallback: first compatible service this clinician offers, else general.
    for s in labels:
        if compatible_service(patient["age_group"], patient["sex"], s):
            return s
    return "general_consult"


def generate_appointments(
    rng: np.random.Generator,
    patients: pd.DataFrame,
    capacity: pd.DataFrame,
) -> pd.DataFrame:
    holidays = set(ZIMBABWE_HOLIDAYS_2025)
    adjacent = holiday_adjacent_dates(holidays)
    patient_index = patients.set_index("patient_id")
    ids = patients["patient_id"].to_numpy()
    # Chronic / preferred patients are more likely to be booked.
    weights = np.where(
        patients["preferred_service"].eq("chronic_hiv_ncd")
        | patients["preferred_service"].eq("antenatal"),
        2.2,
        1.0,
    ).astype(float)
    weights = weights / weights.sum()

    clin_lookup = {c["clinician_id"]: c for c in CLINICIANS}
    records: list[dict] = []
    booked_on: dict[tuple[str, pd.Timestamp], int] = {}

    for _, cap in capacity.iterrows():
        day = cap["date"]
        dow = int(pd.Timestamp(day).day_of_week)
        fill = FILL_RATE[dow]
        # Slightly lighter books around Christmas / mid-December and New Year.
        if day.month == 12 and day.day >= 15:
            fill *= 0.72
        if day.month == 1 and day.day <= 3:
            fill *= 0.80
        n_book = int(rng.binomial(int(cap["slot_capacity"]), fill))
        if n_book == 0:
            continue
        starts = list(range(8 * 60, (12 if dow == 5 else 17) * 60, 20))
        chosen = rng.choice(starts, size=n_book, replace=False)
        chosen.sort()
        clinician = clin_lookup[cap["clinician_id"]]
        for start_min in chosen:
            # Sample a patient who is not already booked that day.
            patient_id = None
            for _ in range(12):
                cand = rng.choice(ids, p=weights)
                if booked_on.get((cand, day), 0) == 0:
                    patient_id = cand
                    break
            if patient_id is None:
                continue
            booked_on[(patient_id, day)] = 1
            patient = patient_index.loc[patient_id]
            service = draw_service(rng, clinician, patient)
            appt_dt = pd.Timestamp(day) + pd.Timedelta(minutes=int(start_min))
            records.append(
                {
                    "patient_id": patient_id,
                    "clinician_id": cap["clinician_id"],
                    "appointment_datetime": appt_dt,
                    "service_type": service,
                    "age_group": patient["age_group"],
                    "sex": patient["sex"],
                    "distance_band": patient["distance_band"],
                    "payment_type": patient["payment_type"],
                    "frailty": float(patient["frailty"]),
                }
            )

    appts = pd.DataFrame(records)
    n = len(appts)
    lead = sample_lead_time_days(rng, n)
    appts["lead_time_days"] = lead
    # Schedule during clinic-ish hours on the booking day (or earlier the same day).
    sched = []
    for appt_dt, lt in zip(appts["appointment_datetime"], lead):
        book_day = appt_dt.normalize() - pd.Timedelta(days=int(lt))
        if lt == 0:
            latest = appt_dt - pd.Timedelta(minutes=20)
            hour = int(rng.integers(7, max(8, latest.hour + 1)))
            minute = int(rng.integers(0, 60))
            sched_dt = appt_dt.normalize() + pd.Timedelta(hours=hour, minutes=minute)
            if sched_dt >= appt_dt:
                sched_dt = latest
        else:
            hour = int(rng.integers(7, 17))
            minute = int(rng.choice([0, 10, 15, 20, 30, 40, 45, 50]))
            sched_dt = book_day + pd.Timedelta(hours=hour, minutes=minute)
        sched.append(sched_dt)
    appts["scheduled_datetime"] = sched

    # SMS reminder: ~75% of appointments booked at least one day ahead.
    reminder = np.zeros(n, dtype=int)
    eligible = appts["lead_time_days"].to_numpy() >= 1
    reminder[eligible] = rng.random(eligible.sum()) < 0.75
    # Immunization / antenatal slightly more likely to be reminded (programme habit).
    boost = eligible & appts["service_type"].isin(
        ["child_immunization", "antenatal"]
    ).to_numpy()
    still_off = boost & (reminder == 0)
    reminder[still_off] = rng.random(still_off.sum()) < 0.40
    appts["reminder_sent"] = reminder

    appts = appts.sort_values("appointment_datetime").reset_index(drop=True)
    prior_visits = {}
    prior_no_shows = {}
    prev_v = []
    prev_ns = []
    for pid in appts["patient_id"]:
        prev_v.append(prior_visits.get(pid, 0))
        prev_ns.append(prior_no_shows.get(pid, 0))
        prior_visits[pid] = prior_visits.get(pid, 0) + 1
    appts["prior_visits"] = prev_v
    appts["prior_no_shows"] = prev_ns  # filled after outcome; placeholder

    # Linear predictor without intercept; intercept is calibrated to target rate.
    lead_capped = np.minimum(appts["lead_time_days"].to_numpy(), 45)
    # prior_no_shows is still zeros here; we must simulate sequentially.
    # Re-walk in time so history reflects earlier *outcomes*.
    lp_base = (
        0.032 * lead_capped
        + np.where(appts["reminder_sent"].to_numpy() == 1, -0.58, 0.0)
        + appts["distance_band"].map(
            {
                "nearby_under_5km": 0.0,
                "moderate_5_15km": 0.22,
                "far_over_15km": 0.50,
            }
        ).to_numpy()
        + np.where(
            appts["appointment_datetime"].dt.month.map(is_rainy_season).to_numpy(),
            0.32,
            0.0,
        )
        + np.where(
            appts["appointment_datetime"].dt.normalize().isin(adjacent).to_numpy(),
            0.26,
            0.0,
        )
        + np.where(appts["payment_type"].to_numpy() == "cash", 0.24, 0.0)
        + appts["service_type"].map(
            {
                "general_consult": 0.16,
                "antenatal": 0.04,
                "chronic_hiv_ncd": -0.18,
                "child_immunization": -0.28,
                "lab": 0.12,
            }
        ).to_numpy()
        + appts["age_group"].map(
            {
                "0-5": -0.08,
                "6-17": 0.04,
                "18-35": 0.22,
                "36-50": -0.04,
                "51-65": -0.08,
                "65+": 0.12,
            }
        ).to_numpy()
        + appts["appointment_datetime"].dt.day_of_week.map(
            {0: 0.14, 1: 0.0, 2: -0.04, 3: 0.0, 4: 0.08, 5: 0.16}
        ).to_numpy()
        + np.where(appts["appointment_datetime"].dt.hour.isin([8, 13]).to_numpy(), 0.08, 0.0)
        + appts["frailty"].to_numpy()
    )

    # Calibrate intercept so mean risk is slightly under the target when
    # prior no-shows are still zero. Sequential history then lifts the rate.
    intercept_target = TARGET_NO_SHOW_RATE - 0.015
    lo, hi = -4.0, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        rate = float(sigmoid(mid + lp_base).mean())
        if rate < intercept_target:
            lo = mid
        else:
            hi = mid
    intercept = (lo + hi) / 2

    prior_visits_count: dict[str, int] = {}
    prior_ns_count: dict[str, int] = {}
    prior_visits_col = []
    prior_ns_col = []
    no_show_col = []
    p_col = []
    for i, row in enumerate(appts.itertuples(index=False)):
        pid = row.patient_id
        pv = prior_visits_count.get(pid, 0)
        pns = prior_ns_count.get(pid, 0)
        lp = (
            lp_base[i]
            + 0.30 * min(pns, 6)
            + (-0.06 * (1 if pv >= 4 and pns == 0 else 0))
        )
        p = float(sigmoid(intercept + lp))
        y = int(rng.random() < p)
        prior_visits_col.append(pv)
        prior_ns_col.append(pns)
        no_show_col.append(y)
        p_col.append(p)
        prior_visits_count[pid] = pv + 1
        prior_ns_count[pid] = pns + y

    appts["prior_visits"] = prior_visits_col
    appts["prior_no_shows"] = prior_ns_col
    appts["no_show"] = no_show_col
    # p_true is the DGP probability — useful for sanity checks, not a model feature.
    appts["p_true"] = p_col

    appts.insert(0, "appointment_id", [f"A{i:06d}" for i in range(1, len(appts) + 1)])
    appts["day_of_week"] = appts["appointment_datetime"].dt.day_name()
    appts["hour"] = appts["appointment_datetime"].dt.hour
    appts["month"] = appts["appointment_datetime"].dt.month
    appts["rainy_season"] = appts["month"].map(is_rainy_season).astype(int)
    appts["public_holiday"] = 0  # clinic closed; no booked visits fall on holidays
    appts["holiday_adjacent"] = (
        appts["appointment_datetime"].dt.normalize().isin(adjacent).astype(int)
    )
    appts["lead_time_days"] = (
        (appts["appointment_datetime"].dt.normalize()
         - appts["scheduled_datetime"].dt.normalize())
        .dt.days
        .clip(lower=0)
    )
    return appts


def write_outputs(appts: pd.DataFrame, capacity: pd.DataFrame) -> dict:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    # Drop latent DGP columns from the "raw" file a clinic would actually have.
    # Keep p_true in a side file for evaluation diagnostics only.
    visible = [
        "appointment_id",
        "patient_id",
        "clinician_id",
        "scheduled_datetime",
        "appointment_datetime",
        "lead_time_days",
        "day_of_week",
        "hour",
        "month",
        "service_type",
        "age_group",
        "sex",
        "distance_band",
        "prior_no_shows",
        "prior_visits",
        "reminder_sent",
        "payment_type",
        "rainy_season",
        "public_holiday",
        "holiday_adjacent",
        "no_show",
    ]
    raw_path = RAW_DIR / "synthetic_appointments.csv"
    appts[visible].to_csv(raw_path, index=False)

    truth_path = RAW_DIR / "synthetic_dgp_truth.csv"
    appts[["appointment_id", "p_true", "frailty"]].to_csv(truth_path, index=False)

    cap_path = RAW_DIR / "daily_capacity.csv"
    capacity.to_csv(cap_path, index=False)

    daily_cap = (
        capacity.groupby("date", as_index=False)["slot_capacity"]
        .sum()
        .rename(columns={"slot_capacity": "slot_capacity"})
    )
    daily_cap_path = RAW_DIR / "daily_capacity_totals.csv"
    daily_cap.to_csv(daily_cap_path, index=False)

    holiday_doc = {
        "note": "Clinic is closed on these 2025 Zimbabwe public holidays.",
        "holidays": {
            d.strftime("%Y-%m-%d"): name
            for d, name in sorted(ZIMBABWE_HOLIDAYS_2025.items())
        },
    }
    (RAW_DIR / "zimbabwe_holidays_2025.json").write_text(
        json.dumps(holiday_doc, indent=2)
    )

    summary = {
        "n_appointments": int(len(appts)),
        "n_patients": int(appts["patient_id"].nunique()),
        "n_clinicians": int(appts["clinician_id"].nunique()),
        "date_start": str(appts["appointment_datetime"].min().date()),
        "date_end": str(appts["appointment_datetime"].max().date()),
        "no_show_rate": float(appts["no_show"].mean()),
        "mean_p_true": float(appts["p_true"].mean()),
        "sms_reminder_rate": float(appts["reminder_sent"].mean()),
        "paths": {
            "appointments": raw_path.relative_to(ROOT).as_posix(),
            "capacity": cap_path.relative_to(ROOT).as_posix(),
            "dgp_truth": truth_path.relative_to(ROOT).as_posix(),
        },
    }
    (RAW_DIR / "generation_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def main() -> None:
    rng = np.random.default_rng(SEED)
    print("Generating synthetic Harare outpatient data (seed=42)...")
    patients = generate_patients(rng)
    capacity = build_capacity_calendar()
    appts = generate_appointments(rng, patients, capacity)
    summary = write_outputs(appts, capacity)
    print(json.dumps(summary, indent=2))
    print("\nNo-show rate by service_type:")
    print(appts.groupby("service_type")["no_show"].mean().round(3).to_string())
    print("\nNo-show rate by reminder_sent:")
    print(appts.groupby("reminder_sent")["no_show"].mean().round(3).to_string())
    print("\nNo-show rate by rainy_season:")
    print(appts.groupby("rainy_season")["no_show"].mean().round(3).to_string())


if __name__ == "__main__":
    main()
