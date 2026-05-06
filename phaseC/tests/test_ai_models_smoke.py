"""Smoke tests for Phase C5 ai_models / ai_model_metrics (no XGBoost required)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ai_model_metrics import compute_binary_metrics, select_best_model
from ai_models import (
    EXCLUDED_FROM_ALL_EXPERIMENTS,
    STRICT_ONLY_EXCLUDED,
    build_model_pipeline,
    get_experiment_feature_sets,
    prepare_xy_groups,
    train_and_evaluate_models,
)


def _tiny_ai_frame() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    n = 24
    rows = []
    for i in range(n):
        gid = f"g{i // 4}"
        rows.append(
            {
                "event_group_id": gid,
                "scenario_name": "smoke",
                "regime": "R0" if i % 2 == 0 else "R1",
                "operator_1": "OP_A",
                "operator_2": "OP_B",
                "screening_method": "pairwise",
                "miss_distance_km": float(rng.uniform(10, 90)),
                "relative_velocity_km_s": float(rng.uniform(1, 15)),
                "altitude_mean_km": 550.0,
                "risk_proxy": float(rng.uniform(0.1, 0.9)),
                "distance_threshold_km": 100.0,
                "sat1_altitude_km": 500.0,
                "sat2_altitude_km": 600.0,
                "sat1_size_proxy": 1.0,
                "sat2_size_proxy": 1.0,
                "sat1_maneuverability": 0.5,
                "sat2_maneuverability": 0.5,
                "sat1_compliance": 0.7,
                "sat2_compliance": 0.7,
                "sat1_transparency": 0.6,
                "sat2_transparency": 0.6,
                "sat1_fuel_budget_proxy": 0.5,
                "sat2_fuel_budget_proxy": 0.5,
                "sat1_mission_priority": 0.5,
                "sat2_mission_priority": 0.5,
                "selected_action_score": float(rng.uniform(0, 1)),
                "success_probability": float(rng.uniform(0.2, 0.9)),
                "coordination_load_proxy": 0.3,
                "burden_before_operator": 0.2,
                "burden_after_operator": 0.25,
                "responsible_operator": "OP_A",
                "responsibility_reason": "test",
                "row_id": f"r{i}",
                "event_id": f"e{i // 3}",
                "timestamp_utc": "2026-05-02T00:00:00Z",
                "sat_1": "S1",
                "sat_2": "S2",
                "responsible_satellite": "S1",
                "unresolved_required_action": 1 if i % 3 == 0 else 0,
            }
        )
    return pd.DataFrame(rows)


def test_feature_sets_no_leakage():
    fs = get_experiment_feature_sets()
    for exp_name, spec in fs.items():
        feats = list(spec["numeric_features"]) + list(spec["categorical_features"])
        for c in feats:
            assert c not in EXCLUDED_FROM_ALL_EXPERIMENTS, (exp_name, c)
        if exp_name == "strict_pre_event":
            for c in feats:
                assert c not in STRICT_ONLY_EXCLUDED, c


def test_prepare_xy_and_fit_dummy_lr():
    df = _tiny_ai_frame()
    for exp in ("strict_pre_event", "policy_aware"):
        X, y, _g, num, cat, missing = prepare_xy_groups(
            df, exp, "unresolved_required_action", "event_group_id"
        )
        assert len(missing) == 0
        assert set(np.unique(y)) == {0, 1}
        pipe_d = build_model_pipeline("DummyMostFrequent", num, cat, 42, y_train=y)
        pipe_d.fit(X, y)
        pipe_lr = build_model_pipeline("LogisticRegression", num, cat, 42, y_train=y)
        pipe_lr.fit(X, y)
        proba = pipe_lr.predict_proba(X)[:, 1]
        m = compute_binary_metrics(y, proba, (proba >= 0.5).astype(int), 0.5)
        assert "f1" in m
        assert "auroc" in m


def test_compute_metrics_edge():
    y = np.array([0, 0, 0])
    pr = np.array([0.1, 0.2, 0.3])
    m = compute_binary_metrics(y, pr, (pr >= 0.5).astype(int), 0.5)
    assert np.isnan(m["auroc"])


def test_train_and_evaluate_scores_columns():
    df = _tiny_ai_frame()
    cfg = {
        "scenario_name": "smoke_ai",
        "ai_dataset": {"dataset_version": "C4_v1"},
        "output": {},
        "ai_training": {
            "target_column": "unresolved_required_action",
            "random_seed": 7,
            "test_size": 0.25,
            "validation_size": 0.25,
            "split_group_column": "event_group_id",
            "threshold_search": {"enabled": False},
            "experiments": ["strict_pre_event"],
            "models": ["DummyMostFrequent", "LogisticRegression"],
            "primary_metric": "f1",
            "metrics": ["f1"],
            "prediction_sample_n": 16,
            "non_operational_notice": "non-op",
        },
    }
    scores_df, pred_df, best, _summ = train_and_evaluate_models(df, cfg)
    required = {
        "experiment",
        "model",
        "f1",
        "auroc",
        "fit_ok",
        "threshold",
        "n_train",
        "n_val",
        "n_test",
    }
    assert required.issubset(set(scores_df.columns))
    assert len(scores_df) == 2
    assert not pred_df.empty
    sel = select_best_model(scores_df, primary_metric="f1")
    assert sel.get("best_overall") is not None

