#!/usr/bin/env python3
"""Error analysis and an SMS reminder policy on the held-out test set.

Run from the project root, after the baseline training:

    python src/reminder_policy.py

Inputs
------
data/processed/test_scored.csv   October–December 2025 appointments scored by
                                the primary model (lowest Brier score).

Outputs
-------
reports/error_analysis.csv      Test-set performance sliced by service type,
                                lead-time band, month, season, distance /
                                transport band, prior no-shows, and reminder.
reports/error_analysis.png
reports/reminder_policy.csv     Threshold sweep for two targeting rules.
reports/reminder_policy.png
reports/reminder_policy_summary.json

Reminder policy
---------------
Rule A (recommended family): send an extra / targeted SMS if
    predicted no-show probability >= tau AND no SMS has been sent yet.
Rule B (comparison): send a targeted SMS to every appointment with
    predicted no-show probability >= tau, whether or not an SMS was sent.

For each threshold the script reports how many messages the rule sends,
precision (observed no-show rate among flagged appointments), and recall.

Recall denominator: for Rule A it is the no-shows among appointments that
had NOT received an SMS (the pool the rule can reach). For Rule B it is
all no-shows in the test window.

IMPORTANT: this is a targeting analysis, not a causal estimate. It says
who would be messaged and how concentrated the no-shows are in that group.
It does NOT say how many no-shows a reminder would prevent, because in the
synthetic data (as in most clinic records) reminders were not randomly
assigned. Estimating prevented no-shows needs a pilot or trial.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

THRESHOLDS = [0.20, 0.25, 0.30, 0.35, 0.40, 0.45]
RECOMMENDED_RULE = "A_unreminded_only"
RECOMMENDED_TAU = 0.30
MIN_N_FOR_AUC = 30
CLINIC_DAYS_PER_WEEK = 6  # Monday–Saturday

NAVY = "#1B3A4B"
TEAL = "#2A6F7F"
CORAL = "#C45C4A"
GOLD = "#C9A227"
SLATE = "#5C6B73"

SERVICE_LABELS = {
    "general_consult": "General consult",
    "antenatal": "Antenatal",
    "chronic_hiv_ncd": "Chronic / HIV-NCD",
    "child_immunization": "Child immunization",
    "lab": "Lab",
}
DISTANCE_LABELS = {
    "nearby_under_5km": "Nearby (<5 km)",
    "moderate_5_15km": "Moderate (5–15 km)",
    "far_over_15km": "Far (>15 km)",
}
MONTH_LABELS = {10: "October", 11: "November", 12: "December"}


def load_scored() -> pd.DataFrame:
    df = pd.read_csv(
        PROCESSED / "test_scored.csv",
        parse_dates=["scheduled_datetime", "appointment_datetime"],
    )
    df["date"] = df["appointment_datetime"].dt.normalize()
    return df


def add_bands(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["lead_time_band"] = pd.cut(
        df["lead_time_days"],
        bins=[-1, 0, 2, 7, 14, 30, np.inf],
        labels=["Same day (0)", "1–2 days", "3–7 days", "8–14 days", "15–30 days", "31+ days"],
    ).astype(str)
    df["season"] = np.where(df["rainy_season"] == 1, "Rainy (Nov–Dec in test)", "Dry (October in test)")
    df["prior_no_shows_band"] = np.where(
        df["prior_no_shows"] >= 3, "3+", df["prior_no_shows"].astype(int).astype(str)
    )
    df["reminder_status"] = np.where(df["reminder_sent"] == 1, "SMS sent", "No SMS sent")
    df["service_label"] = df["service_type"].map(SERVICE_LABELS).fillna(df["service_type"])
    df["distance_label"] = df["distance_band"].map(DISTANCE_LABELS).fillna(df["distance_band"])
    df["month_label"] = df["month"].map(MONTH_LABELS).fillna(df["month"].astype(str))
    return df


def slice_metrics(g: pd.DataFrame) -> dict:
    y = g["no_show"].to_numpy()
    p = g["no_show_probability"].to_numpy()
    both_classes = len(np.unique(y)) == 2
    auc_ok = both_classes and len(g) >= MIN_N_FOR_AUC
    return {
        "n": int(len(g)),
        "share_of_test": float(len(g)),  # filled in later
        "no_shows": int(y.sum()),
        "no_show_rate": float(y.mean()),
        "mean_predicted": float(p.mean()),
        "calibration_error": float(p.mean() - y.mean()),  # negative = under-predicts risk
        "brier": float(brier_score_loss(y, p)),
        "roc_auc": float(roc_auc_score(y, p)) if auc_ok else np.nan,
        "sms_rate": float(g["reminder_sent"].mean()),
    }


def error_analysis(df: pd.DataFrame) -> pd.DataFrame:
    slices = [
        ("service_type", "service_label", None),
        ("lead_time_band", "lead_time_band", ["Same day (0)", "1–2 days", "3–7 days", "8–14 days", "15–30 days", "31+ days"]),
        ("month", "month_label", ["October", "November", "December"]),
        ("season", "season", ["Dry (October in test)", "Rainy (Nov–Dec in test)"]),
        ("distance_band", "distance_label", ["Nearby (<5 km)", "Moderate (5–15 km)", "Far (>15 km)"]),
        ("prior_no_shows", "prior_no_shows_band", ["0", "1", "2", "3+"]),
        ("reminder_status", "reminder_status", ["No SMS sent", "SMS sent"]),
    ]
    rows = []
    overall = slice_metrics(df)
    overall.update({"slice": "overall", "group": "All test appointments"})
    rows.append(overall)
    for slice_name, col, order in slices:
        groups = list(df.groupby(col, sort=True))
        if order:
            lookup = dict(groups)
            groups = [(k, lookup[k]) for k in order if k in lookup]
        for key, g in groups:
            m = slice_metrics(g)
            m.update({"slice": slice_name, "group": str(key)})
            rows.append(m)
    out = pd.DataFrame(rows)
    out["share_of_test"] = out["n"] / len(df)
    cols = [
        "slice",
        "group",
        "n",
        "share_of_test",
        "no_shows",
        "no_show_rate",
        "mean_predicted",
        "calibration_error",
        "brier",
        "roc_auc",
        "sms_rate",
    ]
    return out[cols]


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


def plot_error_analysis(err: pd.DataFrame, path: Path) -> None:
    panels = [
        ("service_type", "By service type"),
        ("lead_time_band", "By lead-time band"),
        ("distance_band", "By distance / transport band"),
        ("prior_no_shows", "By prior no-shows"),
        ("month", "By month"),
        ("reminder_status", "By SMS reminder status"),
    ]
    overall_rate = float(err.loc[err["slice"] == "overall", "no_show_rate"].iloc[0])
    fig, axes = plt.subplots(2, 3, figsize=(14, 8.2), layout="constrained")
    for ax, (slice_name, title) in zip(axes.ravel(), panels):
        sub = err[err["slice"] == slice_name]
        x = np.arange(len(sub))
        w = 0.38
        ax.bar(x - w / 2, sub["no_show_rate"], width=w, color=TEAL, label="Observed no-show rate", zorder=3)
        ax.bar(x + w / 2, sub["mean_predicted"], width=w, color=GOLD, label="Mean predicted $\\hat{p}$", zorder=3)
        ax.axhline(overall_rate, color=CORAL, ls="--", lw=1, label=f"Overall rate ({overall_rate:.1%})", zorder=4)
        for xi, (n, auc) in enumerate(zip(sub["n"], sub["roc_auc"])):
            top = max(sub["no_show_rate"].max(), sub["mean_predicted"].max())
            label = f"n={n:,}" + (f"\nAUC {auc:.2f}" if pd.notna(auc) else "")
            ax.text(xi, top * 1.03, label, ha="center", va="bottom", fontsize=7.5, color=SLATE)
        ax.set_xticks(x)
        ax.set_xticklabels(sub["group"], rotation=20 if len(sub) > 3 else 0, ha="right" if len(sub) > 3 else "center")
        ax.set_ylim(0, max(sub["no_show_rate"].max(), sub["mean_predicted"].max()) * 1.35)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
        style_axes(ax, title, ylabel="Rate")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.05))
    fig.suptitle(
        "Error analysis — held-out Oct–Dec 2025 test set (synthetic data)\n"
        "Negative calibration error (mean $\\hat{p}$ below observed rate) = model under-predicts no-shows",
        color=NAVY,
        fontsize=12,
        x=0.01,
        ha="left",
        fontweight="bold",
    )
    fig.savefig(path, dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def evaluate_rule(df: pd.DataFrame, rule: str, tau: float, weeks: float) -> dict:
    p = df["no_show_probability"]
    y = df["no_show"] == 1
    unreminded = df["reminder_sent"] == 0
    if rule == "A_unreminded_only":
        flag = (p >= tau) & unreminded
        pool = unreminded
    elif rule == "B_any_reminder_status":
        flag = p >= tau
        pool = pd.Series(True, index=df.index)
    else:
        raise ValueError(rule)
    n_flag = int(flag.sum())
    caught = int((flag & y).sum())
    pool_no_shows = int((pool & y).sum())
    return {
        "rule": rule,
        "threshold": tau,
        "eligible_pool": int(pool.sum()),
        "reminders_sent": n_flag,
        "reminders_per_week": n_flag / weeks,
        "reminders_per_clinic_day": n_flag / df["date"].nunique(),
        "pct_of_appointments_flagged": n_flag / len(df),
        "precision": caught / n_flag if n_flag else np.nan,
        "mean_predicted_flagged": float(p[flag].mean()) if n_flag else np.nan,
        "no_shows_caught": caught,
        "recall_denominator_no_shows": pool_no_shows,
        "recall": caught / pool_no_shows if pool_no_shows else np.nan,
        "lift_vs_pool_rate": (caught / n_flag) / (pool_no_shows / int(pool.sum())) if n_flag else np.nan,
    }


def reminder_sweep(df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    weeks = df["date"].nunique() / CLINIC_DAYS_PER_WEEK
    rows = [
        evaluate_rule(df, rule, tau, weeks)
        for rule in ["A_unreminded_only", "B_any_reminder_status"]
        for tau in THRESHOLDS
    ]
    out = pd.DataFrame(rows)
    out["recommended"] = (out["rule"] == RECOMMENDED_RULE) & np.isclose(out["threshold"], RECOMMENDED_TAU)
    return out, weeks


def plot_reminder_policy(pol: pd.DataFrame, df: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6), layout="constrained")
    styles = {
        "A_unreminded_only": (TEAL, "o", "Rule A: $\\hat{p} \\geq \\tau$ and no SMS yet"),
        "B_any_reminder_status": (CORAL, "s", "Rule B: $\\hat{p} \\geq \\tau$, any SMS status"),
    }
    for rule, (color, marker, label) in styles.items():
        sub = pol[pol["rule"] == rule]
        axes[0].plot(sub["threshold"], sub["reminders_per_week"], color=color, marker=marker, lw=2, label=label)
        axes[1].plot(sub["threshold"], sub["precision"], color=color, marker=marker, lw=2, label=label)
        axes[2].plot(sub["recall"], sub["precision"], color=color, marker=marker, lw=2, label=label)
        for _, r in sub.iterrows():
            axes[2].annotate(f"{r['threshold']:.2f}", (r["recall"], r["precision"]), textcoords="offset points",
                             xytext=(5, 4), fontsize=7.5, color=color)

    unrem_rate = float(df.loc[df["reminder_sent"] == 0, "no_show"].mean())
    all_rate = float(df["no_show"].mean())
    axes[1].axhline(unrem_rate, color=TEAL, ls=":", lw=1.2, label=f"No-SMS pool rate ({unrem_rate:.1%})")
    axes[1].axhline(all_rate, color=CORAL, ls=":", lw=1.2, label=f"All-appointment rate ({all_rate:.1%})")

    rec = pol[pol["recommended"]].iloc[0]
    for ax, ycol in [(axes[0], "reminders_per_week"), (axes[1], "precision")]:
        ax.scatter([rec["threshold"]], [rec[ycol]], s=180, facecolors="none", edgecolors=NAVY, lw=2, zorder=5)
    axes[2].scatter([rec["recall"]], [rec["precision"]], s=180, facecolors="none", edgecolors=NAVY, lw=2, zorder=5,
                    label=f"Recommended: Rule A, $\\tau$ = {RECOMMENDED_TAU:.2f}")

    style_axes(axes[0], "Messages per week", "Threshold $\\tau$", "Targeted SMS per week")
    style_axes(axes[1], "Precision: no-show rate among flagged", "Threshold $\\tau$", "Precision")
    style_axes(axes[2], "Precision vs recall trade-off", "Recall", "Precision")
    for ax in axes[1:]:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    axes[2].xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].legend(frameon=False, fontsize=7.5, loc="upper left")
    axes[2].legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.suptitle(
        "SMS reminder policy sweep — held-out Oct–Dec 2025 (synthetic data; targeting only, not causal effect)",
        color=NAVY, fontsize=12, x=0.01, ha="left", fontweight="bold",
    )
    fig.savefig(path, dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    df = add_bands(load_scored())
    model_used = ", ".join(sorted(df["model_used"].unique()))

    err = error_analysis(df)
    err.to_csv(REPORTS / "error_analysis.csv", index=False, float_format="%.6f")
    plot_error_analysis(err, REPORTS / "error_analysis.png")

    pol, weeks = reminder_sweep(df)
    pol.to_csv(REPORTS / "reminder_policy.csv", index=False, float_format="%.6f")
    plot_reminder_policy(pol, df, REPORTS / "reminder_policy.png")

    rec = pol[pol["recommended"]].iloc[0].to_dict()
    summary = {
        "model_used": model_used,
        "n_test": int(len(df)),
        "n_clinic_days": int(df["date"].nunique()),
        "clinic_weeks": weeks,
        "unreminded_appointments": int((df["reminder_sent"] == 0).sum()),
        "unreminded_no_shows": int(((df["reminder_sent"] == 0) & (df["no_show"] == 1)).sum()),
        "recommended_rule": "Send a targeted SMS if predicted no-show probability >= 0.30 and no SMS has been sent yet",
        "recommended": {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in rec.items()},
        "note": "Targeting analysis only; not a causal estimate of reminders prevented.",
    }
    (REPORTS / "reminder_policy_summary.json").write_text(json.dumps(summary, indent=2, default=str))

    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)
    print(f"Primary model: {model_used}; test rows: {len(df):,}; clinic weeks: {weeks:.2f}")
    print("\nError analysis:")
    print(err.round(3).to_string(index=False))
    print("\nReminder policy sweep:")
    print(pol.round(3).to_string(index=False))
    print("\nWrote reports/error_analysis.{csv,png}, reports/reminder_policy.{csv,png}, reports/reminder_policy_summary.json")


if __name__ == "__main__":
    main()
