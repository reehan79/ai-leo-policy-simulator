"""
Phase C5: bounded sklearn pipelines for policy-event triage (non-operational research).

Group-based splits, leakage-safe feature experiments, threshold tuning on validation only.
"""

from __future__ import annotations

import time
import warnings
from typing import Any, Mapping

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ai_model_metrics import compute_binary_metrics, select_best_model

# Must never appear as model inputs in any experiment (audit, target, identifiers).
EXCLUDED_FROM_ALL_EXPERIMENTS = frozenset(
    {
        "action_required",
        "action_done",
        "realized_penalty",
        "residual_risk_proxy",
        "mitigation_effectiveness",
        "unresolved_required_action",
        "row_id",
        "event_id",
        "timestamp_utc",
        "responsible_satellite",
        "sat_1",
        "sat_2",
    }
)

# Policy-output fields allowed only in policy_aware (must be absent from strict_pre_event).
STRICT_ONLY_EXCLUDED = frozenset(
    {
        "success_probability",
        "selected_action_score",
        "coordination_load_proxy",
        "burden_before_operator",
        "burden_after_operator",
        "responsible_operator",
        "responsibility_reason",
    }
)


def get_experiment_feature_sets() -> dict[str, dict[str, list[str]]]:
    """strict_pre_event vs policy_aware feature allowlists (C4 schema)."""
    strict_numeric = [
        "miss_distance_km",
        "relative_velocity_km_s",
        "altitude_mean_km",
        "risk_proxy",
        "distance_threshold_km",
        "sat1_altitude_km",
        "sat2_altitude_km",
        "sat1_size_proxy",
        "sat2_size_proxy",
        "sat1_maneuverability",
        "sat2_maneuverability",
        "sat1_compliance",
        "sat2_compliance",
        "sat1_transparency",
        "sat2_transparency",
        "sat1_fuel_budget_proxy",
        "sat2_fuel_budget_proxy",
        "sat1_mission_priority",
        "sat2_mission_priority",
    ]
    strict_categorical = [
        "scenario_name",
        "regime",
        "operator_1",
        "operator_2",
        "screening_method",
    ]
    policy_extra_numeric = [
        "selected_action_score",
        "coordination_load_proxy",
        "burden_before_operator",
        "burden_after_operator",
        "success_probability",
    ]
    policy_extra_categorical = [
        "responsible_operator",
        "responsibility_reason",
    ]
    return {
        "strict_pre_event": {
            "numeric_features": list(strict_numeric),
            "categorical_features": list(strict_categorical),
        },
        "policy_aware": {
            "numeric_features": list(strict_numeric) + list(policy_extra_numeric),
            "categorical_features": list(strict_categorical)
            + list(policy_extra_categorical),
        },
    }


def prepare_xy_groups(
    ai_df: pd.DataFrame,
    experiment_name: str,
    target_column: str,
    split_group_column: str,
) -> tuple[pd.DataFrame, np.ndarray, np.ndarray, list[str], list[str], list[str]]:
    """
    Return X, y, groups, numeric_features, categorical_features, missing_feature_warnings.
    """
    fs_all = get_experiment_feature_sets()
    if experiment_name not in fs_all:
        raise ValueError(f"Unknown experiment {experiment_name!r}")
    spec = fs_all[experiment_name]
    num = list(spec["numeric_features"])
    cat = list(spec["categorical_features"])
    missing: list[str] = []
    num_use = [c for c in num if c in ai_df.columns]
    for c in num:
        if c not in ai_df.columns:
            missing.append(c)
    cat_use = [c for c in cat if c in ai_df.columns]
    for c in cat:
        if c not in ai_df.columns:
            missing.append(c)

    if target_column not in ai_df.columns:
        raise ValueError(f"Missing target {target_column!r}")
    if split_group_column not in ai_df.columns:
        raise ValueError(f"Missing split_group_column {split_group_column!r}")

    feat_cols = num_use + cat_use
    X = ai_df[feat_cols].copy()
    y = ai_df[target_column].to_numpy()
    if y.dtype != np.int64 and y.dtype != np.int32:
        y = y.astype(int)
    groups = ai_df[split_group_column].astype(str).to_numpy()
    return X, y, groups, num_use, cat_use, missing


def make_grouped_splits(
    ai_df: pd.DataFrame,
    group_col: str,
    test_size: float,
    validation_size: float,
    random_seed: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Indices for train, validation, test. Same group never spans splits.
    """
    if group_col not in ai_df.columns:
        raise ValueError(f"Missing {group_col!r}")
    groups = ai_df[group_col].astype(str).to_numpy()
    n = len(ai_df)
    idx = np.arange(n)

    gss1 = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_seed)
    tr_val_idx, te_idx = next(gss1.split(idx, groups=groups))

    sub_groups = groups[tr_val_idx]
    gss2 = GroupShuffleSplit(
        n_splits=1, test_size=validation_size, random_state=random_seed + 1
    )
    rel_tr, rel_val = next(gss2.split(np.arange(len(tr_val_idx)), groups=sub_groups))
    tr_idx = tr_val_idx[rel_tr]
    val_idx = tr_val_idx[rel_val]

    g_train = set(np.unique(groups[tr_idx]))
    g_val = set(np.unique(groups[val_idx]))
    g_test = set(np.unique(groups[te_idx]))
    assert g_train.isdisjoint(g_val) and g_train.isdisjoint(g_test) and g_val.isdisjoint(g_test)

    return tr_idx, val_idx, te_idx


def _one_hot_encoder() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def build_preprocessor(
    numeric_features: list[str], categorical_features: list[str]
) -> ColumnTransformer:
    num_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    cat_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("ohe", _one_hot_encoder()),
        ]
    )
    transformers: list[tuple[str, Pipeline, list[str]]] = []
    if numeric_features:
        transformers.append(("num", num_pipe, numeric_features))
    if categorical_features:
        transformers.append(("cat", cat_pipe, categorical_features))
    if not transformers:
        raise ValueError("At least one numeric or categorical feature is required")
    return ColumnTransformer(transformers=transformers, remainder="drop")


def _require_xgboost() -> Any:
    try:
        from xgboost import XGBClassifier

        return XGBClassifier
    except ImportError as e:
        raise ImportError(
            "Install xgboost to run Phase C5 XGBoost model training: pip install xgboost"
        ) from e


def build_model_pipeline(
    model_name: str,
    numeric_features: list[str],
    categorical_features: list[str],
    random_seed: int,
    y_train: np.ndarray | None = None,
) -> Pipeline:
    pre = build_preprocessor(numeric_features, categorical_features)

    if model_name == "DummyMostFrequent":
        clf = DummyClassifier(strategy="most_frequent")
    elif model_name == "LogisticRegression":
        clf = LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            solver="lbfgs",
            random_state=random_seed,
        )
    elif model_name == "RandomForestClassifier":
        clf = RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            class_weight="balanced",
            random_state=random_seed,
            n_jobs=-1,
        )
    elif model_name == "XGBClassifier":
        XGB = _require_xgboost()
        pos = int(np.sum(y_train == 1)) if y_train is not None else 1
        neg = int(np.sum(y_train == 0)) if y_train is not None else 1
        scale_pos_weight = float(neg) / float(max(1, pos))
        clf = XGB(
            n_estimators=200,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=random_seed,
            n_jobs=1,
            scale_pos_weight=scale_pos_weight,
        )
    elif model_name == "MLPClassifier":
        clf = MLPClassifier(
            hidden_layer_sizes=(64, 32),
            max_iter=300,
            early_stopping=True,
            validation_fraction=0.1,
            random_state=random_seed,
        )
    else:
        raise ValueError(f"Unknown model_name {model_name!r}")

    return Pipeline([("prep", pre), ("clf", clf)])


def tune_threshold(
    y_val: np.ndarray,
    val_proba: np.ndarray | None,
    ai_training_cfg: Mapping[str, Any],
) -> tuple[float, float]:
    """Grid search thresholds on validation; optimize F1 by default."""
    ts = ai_training_cfg.get("threshold_search", {})
    if not ts.get("enabled", True) or val_proba is None or len(y_val) == 0:
        return 0.5, float("nan")

    uniq = np.unique(y_val)
    if uniq.size < 2:
        return 0.5, float("nan")

    metric = str(ts.get("metric", "f1")).lower()
    lo = float(ts.get("min_threshold", 0.05))
    hi = float(ts.get("max_threshold", 0.95))
    step = float(ts.get("step", 0.01))
    thresholds = np.arange(lo, hi + step * 0.5, step)
    pr = np.clip(np.asarray(val_proba, dtype=float).ravel(), 1e-9, 1.0 - 1e-9)

    best_t = 0.5
    best_score = float("-inf")
    for t in thresholds:
        pred = (pr >= t).astype(int)
        if metric == "f1":
            sc = f1_score(y_val, pred, zero_division=0)
        elif metric == "precision":
            sc = precision_score(y_val, pred, zero_division=0)
        elif metric == "recall":
            sc = recall_score(y_val, pred, zero_division=0)
        else:
            sc = f1_score(y_val, pred, zero_division=0)
        if sc > best_score:
            best_score = float(sc)
            best_t = float(t)

    if best_score == float("-inf"):
        return 0.5, float("nan")
    return best_t, best_score


def _positive_class_proba(model: Pipeline, X: pd.DataFrame) -> np.ndarray | None:
    if not hasattr(model, "predict_proba"):
        return None
    try:
        proba = model.predict_proba(X)
    except Exception:
        return None
    if proba is None or len(proba.shape) < 2 or proba.shape[1] < 2:
        if proba is not None and proba.shape[1] == 1:
            return proba[:, 0]
        return None
    return proba[:, 1]


def _sample_test_rows(
    te_idx: np.ndarray,
    y: np.ndarray,
    max_rows: int,
    random_seed: int,
) -> np.ndarray:
    if len(te_idx) <= max_rows:
        return te_idx
    rng = np.random.default_rng(random_seed)
    y_te = y[te_idx]
    pos_mask = te_idx[y_te == 1]
    neg_mask = te_idx[y_te == 0]
    if len(pos_mask) == 0 or len(neg_mask) == 0:
        return rng.choice(te_idx, size=max_rows, replace=False)
    half = max_rows // 2
    n_pos = min(len(pos_mask), half)
    n_neg = min(len(neg_mask), max_rows - n_pos)
    if n_neg < max_rows - n_pos:
        n_pos = min(len(pos_mask), max_rows - n_neg)
    take_p = rng.choice(pos_mask, size=n_pos, replace=False)
    take_n = rng.choice(neg_mask, size=n_neg, replace=False)
    out = np.concatenate([take_p, take_n])
    rng.shuffle(out)
    return out


def train_and_evaluate_models(
    ai_df: pd.DataFrame,
    config: Mapping[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, Any]]:
    """
    For each experiment and model: group split, train, tune threshold on val, test metrics.

    Returns scores_df, predictions_sample_df, best_model_summary, training_summary.
    """
    t0 = time.perf_counter()
    at = dict(config["ai_training"])
    out = dict(config["output"])
    scenario = str(config.get("scenario_name", ""))

    target_column = str(at["target_column"])
    split_group_column = str(at["split_group_column"])
    random_seed = int(at["random_seed"])
    test_size = float(at["test_size"])
    validation_size = float(at["validation_size"])
    experiments = list(at["experiments"])
    model_names = list(at["models"])
    primary_metric = str(at.get("primary_metric", "f1"))
    prediction_sample_n = int(at.get("prediction_sample_n", 5000))

    warn_msgs: list[str] = []
    all_missing: list[str] = []

    y_all = ai_df[target_column].to_numpy()
    pos_rate = float(np.mean(y_all == 1)) if len(y_all) else 0.0
    if pos_rate < 0.02 or (y_all == 1).sum() < 5:
        warn_msgs.append(
            "Very few positive labels in the full dataset; metrics may be unstable. "
            "Prefer ai_training_demo_1000sat.yaml for more meaningful Phase C5 evaluation."
        )

    tr_idx, val_idx, te_idx = make_grouped_splits(
        ai_df, split_group_column, test_size, validation_size, random_seed
    )

    for name, idx in ("train", tr_idx), ("validation", val_idx), ("test", te_idx):
        sub = y_all[idx]
        if len(sub) and np.sum(sub == 1) == 0:
            warn_msgs.append(
                f"{name} split has zero positive labels; some metrics will be NaN."
            )

    score_rows: list[dict[str, Any]] = []
    pred_samples: list[pd.DataFrame] = []

    per_combo_cap = max(1, prediction_sample_n // max(1, len(experiments) * len(model_names)))

    for experiment_name in experiments:
        X, y, groups, num_use, cat_use, missing = prepare_xy_groups(
            ai_df, experiment_name, target_column, split_group_column
        )
        all_missing.extend([f"{experiment_name}:{m}" for m in missing])

        X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
        X_val, y_val = X.iloc[val_idx], y[val_idx]
        X_te, y_te = X.iloc[te_idx], y[te_idx]

        for model_name in model_names:
            row_base: dict[str, Any] = {
                "experiment": experiment_name,
                "model": model_name,
                "n_train": int(len(tr_idx)),
                "n_val": int(len(val_idx)),
                "n_test": int(len(te_idx)),
                "train_positive_count": int(np.sum(y_tr == 1)),
                "val_positive_count": int(np.sum(y_val == 1)),
                "test_positive_count": int(np.sum(y_te == 1)),
            }

            try:
                pipe = build_model_pipeline(
                    model_name, num_use, cat_use, random_seed, y_train=y_tr
                )
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    pipe.fit(X_tr, y_tr)
            except Exception as ex:
                warn_msgs.append(f"{experiment_name}/{model_name} fit failed: {ex}")
                row = {
                    **row_base,
                    "fit_ok": False,
                    "error": str(ex),
                    primary_metric: float("nan"),
                }
                for m in ("auroc", "auprc", "f1", "precision", "recall", "brier"):
                    row[m] = float("nan")
                row["positive_rate"] = float("nan")
                row["predicted_positive_rate"] = float("nan")
                row["threshold"] = 0.5
                score_rows.append(row)
                continue

            val_proba = _positive_class_proba(pipe, X_val)
            best_thr, _ = tune_threshold(y_val, val_proba, at)

            test_proba = _positive_class_proba(pipe, X_te)
            if test_proba is not None:
                test_proba_arr: np.ndarray | None = test_proba
                y_pred_te = (test_proba >= best_thr).astype(int)
            else:
                test_proba_arr = None
                y_pred_te = pipe.predict(X_te).astype(int)

            metrics = compute_binary_metrics(y_te, test_proba_arr, y_pred_te, best_thr)
            row = {**row_base, "fit_ok": True, "error": ""}
            row.update(metrics)
            row[primary_metric] = metrics.get(primary_metric, float("nan"))
            score_rows.append(row)

            sample_row_idx = _sample_test_rows(
                te_idx, y, per_combo_cap, random_seed + hash(model_name) % 10000
            )
            y_samp = y[sample_row_idx]
            pr_samp = _positive_class_proba(pipe, X.iloc[sample_row_idx])
            if pr_samp is not None and not np.all(np.isnan(pr_samp)):
                pred_samp = (pr_samp >= best_thr).astype(int)
            else:
                pr_samp = np.full(len(sample_row_idx), np.nan, dtype=float)
                pred_samp = pipe.predict(X.iloc[sample_row_idx]).astype(int)

            ps = pd.DataFrame(
                {
                    "experiment": experiment_name,
                    "model": model_name,
                    "y_true": y_samp,
                    "y_proba": pr_samp,
                    "y_pred": pred_samp,
                    "threshold": best_thr,
                }
            )
            if "row_id" in ai_df.columns:
                ps["row_id"] = ai_df.iloc[sample_row_idx]["row_id"].to_numpy()
            if "event_id" in ai_df.columns:
                ps["event_id"] = ai_df.iloc[sample_row_idx]["event_id"].to_numpy()
            pred_samples.append(ps)

    scores_df = pd.DataFrame(score_rows)
    predictions_sample_df = (
        pd.concat(pred_samples, ignore_index=True) if pred_samples else pd.DataFrame()
    )

    valid_for_best = scores_df
    if "fit_ok" in scores_df.columns and scores_df["fit_ok"].any():
        valid_for_best = scores_df[scores_df["fit_ok"]].copy()
    best_model_summary = select_best_model(valid_for_best, primary_metric=primary_metric)

    training_summary: dict[str, Any] = {
        "scenario_name": scenario,
        "n_dataset_rows": int(len(ai_df)),
        "target_column": target_column,
        "target_positive_rate": pos_rate,
        "experiments": experiments,
        "models": model_names,
        "warnings": warn_msgs,
        "missing_features": sorted(set(all_missing)),
        "output_config_keys": sorted(out.keys()),
        "non_operational_notice": str(at.get("non_operational_notice", "")),
        "runtime_seconds": round(time.perf_counter() - t0, 4),
        "best_model_selection": {
            "best_overall": best_model_summary.get("best_overall"),
            "best_strict": best_model_summary.get("best_strict"),
            "preferred_reporting": best_model_summary.get("preferred_reporting"),
            "preference_rationale": best_model_summary.get("preference_rationale"),
        },
        "scores_metric_columns": [
            "auroc",
            "auprc",
            "f1",
            "precision",
            "recall",
            "brier",
            "threshold",
        ],
    }

    return scores_df, predictions_sample_df, best_model_summary, training_summary

