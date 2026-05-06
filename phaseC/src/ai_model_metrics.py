"""
Phase C5: metrics and best-model selection for binary triage (non-operational research).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_binary_metrics(
    y_true: np.ndarray,
    y_proba: np.ndarray | None,
    y_pred: np.ndarray,
    threshold: float,
) -> dict[str, Any]:
    """
    Return AUROC, AUPRC, F1, precision, recall, Brier, class rates, and threshold.

    y_proba may be None if unavailable; AUROC/AUPRC/Brier become NaN where undefined.
    """
    yt = np.asarray(y_true).astype(float).ravel()
    yp = np.asarray(y_pred).astype(int).ravel()

    out: dict[str, Any] = {
        "auroc": float("nan"),
        "auprc": float("nan"),
        "f1": float("nan"),
        "precision": float("nan"),
        "recall": float("nan"),
        "brier": float("nan"),
        "positive_rate": float("nan"),
        "predicted_positive_rate": float("nan"),
        "threshold": float(threshold),
    }

    if yt.size == 0 or yp.size == 0 or yt.size != yp.size:
        return out

    out["positive_rate"] = float(np.mean(yt == 1))
    out["predicted_positive_rate"] = float(np.mean(yp == 1))

    uniq = np.unique(yt[~np.isnan(yt)])
    if uniq.size == 0:
        return out

    out["f1"] = float(f1_score(yt, yp, zero_division=0))
    out["precision"] = float(precision_score(yt, yp, zero_division=0))
    out["recall"] = float(recall_score(yt, yp, zero_division=0))

    if y_proba is None or len(np.asarray(y_proba).shape) == 0:
        return out

    pr = np.asarray(y_proba, dtype=float).ravel()
    if pr.size != yt.size:
        return out

    pr = np.clip(pr, 1e-7, 1.0 - 1e-7)

    if uniq.size < 2:
        out["auprc"] = float(
            average_precision_score(yt, pr) if np.any(yt == 1) else float("nan")
        )
        return out

    try:
        out["auroc"] = float(roc_auc_score(yt, pr))
    except ValueError:
        out["auroc"] = float("nan")

    try:
        out["auprc"] = float(average_precision_score(yt, pr))
    except ValueError:
        out["auprc"] = float("nan")

    try:
        out["brier"] = float(brier_score_loss(yt, pr))
    except ValueError:
        out["brier"] = float("nan")

    return out


def select_best_model(
    scores_df: pd.DataFrame,
    primary_metric: str = "f1",
    strict_experiment: str = "strict_pre_event",
    comparable_epsilon: float = 0.02,
) -> dict[str, Any]:
    """
    Pick best overall (max primary_metric), best strict-only, and a reporting preference:
    prefer strict_pre_event when its score is within comparable_epsilon of the global best.
    """
    empty: dict[str, Any] = {
        "best_overall": None,
        "best_strict": None,
        "preferred_reporting": None,
        "preference_rationale": "no scores",
    }

    if scores_df is None or scores_df.empty or primary_metric not in scores_df.columns:
        return empty

    df = scores_df.copy()
    df["_score"] = pd.to_numeric(df[primary_metric], errors="coerce")

    def _row_to_dict(row: pd.Series) -> dict[str, Any]:
        return {
            "experiment": str(row.get("experiment", "")),
            "model": str(row.get("model", "")),
            primary_metric: float(row["_score"])
            if not np.isnan(row["_score"])
            else float("nan"),
        }

    valid = df[~df["_score"].isna()].copy()
    if valid.empty:
        return empty

    idx_overall = valid["_score"].idxmax()
    best_overall_row = valid.loc[idx_overall]
    best_overall = _row_to_dict(best_overall_row)
    best_score = float(best_overall_row["_score"])

    strict_df = valid[valid["experiment"] == strict_experiment]
    if strict_df.empty:
        best_strict = None
        strict_best_score = float("nan")
    else:
        idx_s = strict_df["_score"].idxmax()
        best_strict_row = strict_df.loc[idx_s]
        best_strict = _row_to_dict(best_strict_row)
        strict_best_score = float(best_strict_row["_score"])

    if best_strict is not None and not np.isnan(strict_best_score):
        if strict_best_score + comparable_epsilon >= best_score:
            preferred = best_strict
            rationale = (
                f"{strict_experiment} within {comparable_epsilon} of best "
                f"{primary_metric}; prefer cleaner predictive experiment for reporting."
            )
        else:
            preferred = best_overall
            rationale = (
                f"{strict_experiment} {primary_metric} not within {comparable_epsilon} "
                "of global best; report best overall."
            )
    else:
        preferred = best_overall
        rationale = "no strict_pre_event scores; report best overall."

    return {
        "best_overall": best_overall,
        "best_strict": best_strict,
        "preferred_reporting": preferred,
        "preference_rationale": rationale,
    }
