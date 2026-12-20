#!/usr/bin/env python3
"""Train baseline no-show models and compute test-period utilization.

Time-based split: appointments before 2025-10-01 are training data;
October–December 2025 is the held-out test window. That respects
calendar order and is closer to how a clinic would deploy a model.

Models
------
- Logistic regression (interpretable linear baseline)
- HistGradientBoosting (non-linear tree ensemble)

Metrics: ROC-AUC, PR-AUC (average precision), Brier score, plus a
reliability (calibration) diagram. The better-calibrated model (lower
Brier) is used to score the test set and to estimate expected attendance.

Utilization
-----------
For each day and week in the test window:
    expected_attended = sum(1 - no_show_probability)
compared with booked volume, slot capacity, and observed attendance.
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]


def rel(path: Path) -> str:
    """Path relative to the project root, so saved files carry no machine-specific paths."""
    return path.relative_to(ROOT).as_posix()
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"

SPLIT_DATE = pd.Timestamp("2025-10-01")
SEED = 42

CATEGORICAL = [
    "day_of_week",
    "service_type",
    "age_group",
    "sex",
    "distance_band",
    "payment_type",
    "clinician_id",
]
NUMERIC = [
    "lead_time_days",
    "hour",
    "month",
    "prior_no_shows",
    "prior_visits",
    "reminder_sent",
    "rainy_season",
    "public_holiday",
    "holiday_adjacent",
]
FEATURES = CATEGORICAL + NUMERIC
TARGET = "no_show"

NAVY = "#1B3A4B"
TEAL = "#2A6F7F"
CORAL = "#C45C4A"
GOLD = "#C9A227"
SLATE = "#5C6B73"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    appts = pd.read_csv(
        RAW / "synthetic_appointments.csv",
        parse_dates=["scheduled_datetime", "appointment_datetime"],
    )
    capacity = pd.read_csv(RAW / "daily_capacity_totals.csv", parse_dates=["date"])
    return appts, capacity


def time_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = df[df["appointment_datetime"] < SPLIT_DATE].copy()
    test = df[df["appointment_datetime"] >= SPLIT_DATE].copy()
    return train, test


def build_logistic() -> Pipeline:
    pre = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
            ("num", StandardScaler(), NUMERIC),
        ]
    )
    clf = LogisticRegression(max_iter=1000, solver="lbfgs", C=1.0, random_state=SEED)
    return Pipeline([("pre", pre), ("clf", clf)])


def build_hgb() -> Pipeline:
    # One-hot keeps the two models on a comparable feature space.
    pre = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
            ("num", "passthrough", NUMERIC),
        ]
    )
    clf = HistGradientBoostingClassifier(
        max_depth=5,
        learning_rate=0.08,
        max_iter=250,
        l2_regularization=0.1,
        min_samples_leaf=40,
        early_stopping=True,
        validation_fraction=0.15,
        random_state=SEED,
    )
    return Pipeline([("pre", pre), ("clf", clf)])


def evaluate(name: str, y_true: np.ndarray, p: np.ndarray) -> dict:
    return {
        "model": name,
        "roc_auc": float(roc_auc_score(y_true, p)),
        "pr_auc": float(average_precision_score(y_true, p)),
        "brier": float(brier_score_loss(y_true, p)),
        "prevalence": float(np.mean(y_true)),
        "mean_predicted": float(np.mean(p)),
        "n": int(len(y_true)),
    }


def style_axes(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", color=NAVY, fontsize=13, pad=10, fontweight="bold")
    ax.set_xlabel(xlabel, color=SLATE)
    ax.set_ylabel(ylabel, color=SLATE)
    ax.tick_params(colors=SLATE)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#D0D5D8")
    ax.grid(True, color="#EEF1F2", linewidth=0.8)
    ax.set_axisbelow(True)


def plot_roc_pr(results_curves: dict, path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), layout="constrained")
    colors = {"logistic_regression": TEAL, "hist_gradient_boosting": CORAL}
    labels = {
        "logistic_regression": "Logistic regression",
        "hist_gradient_boosting": "Hist. gradient boosting",
    }
    for name, curves in results_curves.items():
        axes[0].plot(
            curves["fpr"],
            curves["tpr"],
            color=colors[name],
            lw=2,
            label=f"{labels[name]}  (AUC {curves['roc_auc']:.3f})",
        )
        axes[1].plot(
            curves["recall"],
            curves["precision"],
            color=colors[name],
            lw=2,
            label=f"{labels[name]}  (AP {curves['pr_auc']:.3f})",
        )
    axes[0].plot([0, 1], [0, 1], color="#B8C0C4", ls="--", lw=1, label="Chance")
    style_axes(axes[0], "ROC curve — test set", "False positive rate", "True positive rate")
    axes[0].legend(frameon=False, fontsize=8.5, loc="lower right")
    axes[0].set_xlim(0, 1)
    axes[0].set_ylim(0, 1)

    prevalence = results_curves["logistic_regression"]["prevalence"]
    axes[1].axhline(prevalence, color="#B8C0C4", ls="--", lw=1, label=f"Prevalence ({prevalence:.2f})")
    style_axes(axes[1], "Precision–recall — test set", "Recall", "Precision")
    axes[1].legend(frameon=False, fontsize=8.5, loc="lower left")
    axes[1].set_xlim(0, 1)
    axes[1].set_ylim(0, 1)

    fig.suptitle(
        "Morut Medical Clinic — no-show model (synthetic Harare data)",
        color=NAVY,
        fontsize=11,
        x=0,
        ha="left",
    )
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def plot_calibration(y_true: np.ndarray, probs: dict, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 5.2), layout="constrained")
    colors = {"logistic_regression": TEAL, "hist_gradient_boosting": CORAL}
    labels = {
        "logistic_regression": "Logistic regression",
        "hist_gradient_boosting": "Hist. gradient boosting",
    }
    ax.plot([0, 1], [0, 1], color="#B8C0C4", ls="--", lw=1, label="Perfect calibration")
    for name, p in probs.items():
        frac_pos, mean_pred = calibration_curve(y_true, p, n_bins=10, strategy="quantile")
        ax.plot(
            mean_pred,
            frac_pos,
            marker="o",
            color=colors[name],
            lw=2,
            label=labels[name],
        )
    style_axes(
        ax,
        "Calibration (reliability) — test set",
        "Mean predicted no-show probability",
        "Observed no-show rate",
    )
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_xlim(0, 0.6)
    ax.set_ylim(0, 0.6)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def plot_importance(imp_df: pd.DataFrame, path: Path) -> None:
    top = imp_df.head(12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.4, 5.2), layout="constrained")
    ax.barh(top["feature"], top["importance_mean"], color=TEAL, zorder=3)
    ax.errorbar(
        top["importance_mean"],
        top["feature"],
        xerr=top["importance_std"],
        fmt="none",
        ecolor=NAVY,
        elinewidth=1,
        capsize=2,
        zorder=4,
    )
    style_axes(
        ax,
        "Permutation importance — primary model (test set)",
        "Drop in ROC-AUC when the feature is shuffled",
        "",
    )
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def plot_utilization(daily: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.8, 4.8), layout="constrained")
    x = daily["date"]
    ax.bar(x, daily["slot_capacity"], color="#E6EBED", width=0.85, label="Slot capacity", zorder=1)
    ax.plot(x, daily["n_booked"], color=NAVY, lw=1.6, label="Booked", zorder=3)
    ax.plot(
        x,
        daily["expected_attended"],
        color=CORAL,
        lw=1.8,
        label="Expected attended  Σ(1 − p)",
        zorder=4,
    )
    ax.plot(
        x,
        daily["observed_attended"],
        color=TEAL,
        lw=1.2,
        ls="--",
        alpha=0.85,
        label="Observed attended",
        zorder=3,
    )
    style_axes(
        ax,
        "Daily utilization — test period (Oct–Dec 2025)",
        "",
        "Appointments",
    )
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper right")
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def group_original_features(feature_names: list[str]) -> list[str]:
    """Map one-hot output names back to the original column."""
    mapped = []
    for name in feature_names:
        if name.startswith("cat__"):
            rest = name[len("cat__"):]
            matched = None
            for col in CATEGORICAL:
                prefix = f"{col}_"
                if rest.startswith(prefix):
                    matched = col
                    break
            mapped.append(matched or rest)
        elif name.startswith("num__"):
            mapped.append(name[len("num__"):])
        else:
            mapped.append(name)
    return mapped


def permutation_by_original_feature(model: Pipeline, X: pd.DataFrame, y: np.ndarray) -> pd.DataFrame:
    # Shuffle original input columns so one-hot groups stay together.
    result = permutation_importance(
        model,
        X,
        y,
        n_repeats=8,
        random_state=SEED,
        scoring="roc_auc",
        n_jobs=1,
    )
    return (
        pd.DataFrame(
            {
                "feature": X.columns,
                "importance_mean": result.importances_mean,
                "importance_std": result.importances_std,
            }
        )
        .sort_values("importance_mean", ascending=False)
        .reset_index(drop=True)
    )


def compute_utilization(
    scored: pd.DataFrame, capacity: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    scored = scored.copy()
    scored["date"] = scored["appointment_datetime"].dt.normalize()
    scored["expected_attend"] = 1.0 - scored["no_show_probability"]
    scored["attended"] = 1 - scored["no_show"]

    daily = (
        scored.groupby("date", as_index=False)
        .agg(
            n_booked=("appointment_id", "count"),
            expected_attended=("expected_attend", "sum"),
            observed_attended=("attended", "sum"),
            expected_no_shows=("no_show_probability", "sum"),
            observed_no_shows=("no_show", "sum"),
            mean_no_show_probability=("no_show_probability", "mean"),
        )
    )
    cap = capacity.copy()
    cap["date"] = pd.to_datetime(cap["date"]).dt.normalize()
    daily = daily.merge(cap, on="date", how="left")
    daily["expected_utilization"] = daily["expected_attended"] / daily["slot_capacity"]
    daily["booked_utilization"] = daily["n_booked"] / daily["slot_capacity"]
    daily["observed_utilization"] = daily["observed_attended"] / daily["slot_capacity"]
    daily["iso_week"] = daily["date"].dt.isocalendar().week.astype(int)
    daily["year"] = daily["date"].dt.isocalendar().year.astype(int)

    weekly = (
        daily.groupby(["year", "iso_week"], as_index=False)
        .agg(
            week_start=("date", "min"),
            n_booked=("n_booked", "sum"),
            slot_capacity=("slot_capacity", "sum"),
            expected_attended=("expected_attended", "sum"),
            observed_attended=("observed_attended", "sum"),
            expected_no_shows=("expected_no_shows", "sum"),
            observed_no_shows=("observed_no_shows", "sum"),
        )
    )
    weekly["expected_utilization"] = weekly["expected_attended"] / weekly["slot_capacity"]
    weekly["booked_utilization"] = weekly["n_booked"] / weekly["slot_capacity"]
    weekly["observed_utilization"] = weekly["observed_attended"] / weekly["slot_capacity"]
    return daily, weekly


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    appts, capacity = load_data()
    train, test = time_split(appts)
    print(
        f"Train {len(train):,} rows "
        f"({train['appointment_datetime'].min().date()} to "
        f"{train['appointment_datetime'].max().date()}), "
        f"no-show rate {train[TARGET].mean():.3f}"
    )
    print(
        f"Test  {len(test):,} rows "
        f"({test['appointment_datetime'].min().date()} to "
        f"{test['appointment_datetime'].max().date()}), "
        f"no-show rate {test[TARGET].mean():.3f}"
    )

    X_train, y_train = train[FEATURES], train[TARGET].to_numpy()
    X_test, y_test = test[FEATURES], test[TARGET].to_numpy()

    models = {
        "logistic_regression": build_logistic(),
        "hist_gradient_boosting": build_hgb(),
    }
    probs: dict[str, np.ndarray] = {}
    metrics = []
    curves = {}
    for name, model in models.items():
        print(f"Fitting {name}...")
        model.fit(X_train, y_train)
        p = model.predict_proba(X_test)[:, 1]
        probs[name] = p
        m = evaluate(name, y_test, p)
        metrics.append(m)
        fpr, tpr, _ = roc_curve(y_test, p)
        prec, rec, _ = precision_recall_curve(y_test, p)
        curves[name] = {
            "fpr": fpr,
            "tpr": tpr,
            "precision": prec,
            "recall": rec,
            "roc_auc": m["roc_auc"],
            "pr_auc": m["pr_auc"],
            "prevalence": m["prevalence"],
        }
        joblib.dump(model, MODELS / f"{name}.joblib")
        print(
            f"  ROC-AUC={m['roc_auc']:.3f}  PR-AUC={m['pr_auc']:.3f}  "
            f"Brier={m['brier']:.3f}"
        )

    metrics_df = pd.DataFrame(metrics)
    # Prefer the better-calibrated model for utilization (Brier), ties broken by ROC-AUC.
    ranked = metrics_df.sort_values(["brier", "roc_auc"], ascending=[True, False])
    primary = ranked.iloc[0]["model"]
    print(f"Primary model for scoring / utilization: {primary}")

    scored = test.copy()
    scored["no_show_probability"] = probs[primary]
    scored["model_used"] = primary
    for name, p in probs.items():
        scored[f"p_{name}"] = p

    daily, weekly = compute_utilization(scored, capacity)
    train.to_csv(PROCESSED / "train.csv", index=False)
    # Keep the scored test file reasonably narrow for the dashboard.
    score_cols = [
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
        "no_show_probability",
        "model_used",
    ]
    scored[score_cols].to_csv(PROCESSED / "test_scored.csv", index=False)
    daily.to_csv(PROCESSED / "daily_utilization.csv", index=False)
    weekly.to_csv(PROCESSED / "weekly_utilization.csv", index=False)

    print("Computing permutation importance (primary model)...")
    # A 2,500-row sample keeps this short enough for a laptop run.
    rng = np.random.default_rng(SEED)
    sample_n = min(2500, len(X_test))
    idx = rng.choice(len(X_test), size=sample_n, replace=False)
    imp = permutation_by_original_feature(
        models[primary],
        X_test.iloc[idx],
        y_test[idx],
    )
    imp.to_csv(REPORTS / "feature_importance.csv", index=False)

    plot_roc_pr(curves, REPORTS / "roc_pr_curves.png")
    plot_calibration(y_test, probs, REPORTS / "calibration.png")
    plot_importance(imp, REPORTS / "feature_importance.png")
    plot_utilization(daily, REPORTS / "utilization_daily.png")

    summary = {
        "split_date": str(SPLIT_DATE.date()),
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "train_no_show_rate": float(train[TARGET].mean()),
        "test_no_show_rate": float(test[TARGET].mean()),
        "primary_model": primary,
        "metrics": metrics,
        "top_features": imp.head(8).to_dict(orient="records"),
        "test_utilization": {
            "n_days": int(len(daily)),
            "mean_booked_utilization": float(daily["booked_utilization"].mean()),
            "mean_expected_utilization": float(daily["expected_utilization"].mean()),
            "mean_observed_utilization": float(daily["observed_utilization"].mean()),
            "total_booked": int(daily["n_booked"].sum()),
            "total_expected_attended": float(daily["expected_attended"].sum()),
            "total_observed_attended": int(daily["observed_attended"].sum()),
            "total_slot_capacity": int(daily["slot_capacity"].sum()),
        },
        "artifacts": {
            "models": [rel(MODELS / f"{name}.joblib") for name in models],
            "test_scored": rel(PROCESSED / "test_scored.csv"),
            "daily_utilization": rel(PROCESSED / "daily_utilization.csv"),
            "weekly_utilization": rel(PROCESSED / "weekly_utilization.csv"),
            "charts": [
                rel(REPORTS / "roc_pr_curves.png"),
                rel(REPORTS / "calibration.png"),
                rel(REPORTS / "feature_importance.png"),
                rel(REPORTS / "utilization_daily.png"),
            ],
        },
    }
    (REPORTS / "metrics.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2, default=str))
    print("Done. Artifacts written to data/processed, models/, and reports/.")


if __name__ == "__main__":
    main()
