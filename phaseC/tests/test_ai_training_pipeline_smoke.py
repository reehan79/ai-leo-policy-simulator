"""End-to-end smoke for train_and_evaluate_models with reduced models (no XGBoost)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ai_models import train_and_evaluate_models


def _mk_df() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    rows = []
    for i in range(32):
        rows.append(
            {
                "event_group_id": f"g{i // 4}",
                "scenario_name": "pipe_smoke",
                "regime": "R0",
                "operator_1": "OP_A",
                "operator_2": "OP_B",
                "screening_method": "pairwise",
                "miss_distance_km": float(rng.uniform(20, 80)),
                "relative_velocity_km_s": 5.0,
                "altitude_mean_km": 550.0,
                "risk_proxy": 0.4,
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
                "selected_action_score": 0.5,
                "success_probability": 0.6,
                "coordination_load_proxy": 0.1,
                "burden_before_operator": 0.1,
                "burden_after_operator": 0.1,
                "responsible_operator": "OP_A",
                "responsibility_reason": "r",
                "row_id": f"x{i}",
                "event_id": f"ev{i // 2}",
                "timestamp_utc": "2026-05-02T00:00:00Z",
                "sat_1": "A",
                "sat_2": "B",
                "responsible_satellite": "A",
                "unresolved_required_action": int(i % 4 == 0),
            }
        )
    return pd.DataFrame(rows)


def test_train_and_evaluate_models_mini_config():
    df = _mk_df()
    cfg = {
        "scenario_name": "pipe_smoke",
        "ai_dataset": {"dataset_version": "C4_v1"},
        "output": {},
        "ai_training": {
            "target_column": "unresolved_required_action",
            "random_seed": 11,
            "test_size": 0.2,
            "validation_size": 0.2,
            "split_group_column": "event_group_id",
            "threshold_search": {"enabled": False},
            "experiments": ["strict_pre_event", "policy_aware"],
            "models": ["DummyMostFrequent", "LogisticRegression"],
            "primary_metric": "f1",
            "metrics": ["f1"],
            "prediction_sample_n": 12,
            "non_operational_notice": "test notice",
        },
    }
    scores_df, pred_df, best, summ = train_and_evaluate_models(df, cfg)
    assert len(scores_df) == 4
    assert scores_df["fit_ok"].all()
    assert not pred_df.empty
    assert "best_overall" in best
    assert summ["scenario_name"] == "pipe_smoke"
