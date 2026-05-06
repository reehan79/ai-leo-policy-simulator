"""Unit smoke tests for C4 `ai_dataset` (no file I/O)."""

from __future__ import annotations

import pandas as pd

from ai_dataset import (
    build_ai_dataset,
    define_feature_sets,
    validate_ai_dataset,
)

MIN_DECISION = {
    "scenario_name": "s",
    "regime": "R0",
    "event_id": "e1",
    "timestamp_utc": "2026-05-02T00:00:00Z",
    "step_index": 0,
    "sat_1": "SAT_01",
    "sat_2": "SAT_02",
    "operator_1": "OP_A",
    "operator_2": "OP_B",
    "miss_distance_km": 50.0,
    "relative_velocity_km_s": 10.0,
    "risk_proxy": 0.5,
    "action_required": True,
    "responsible_satellite": "SAT_01",
    "responsible_operator": "OP_A",
    "responsibility_reason": "test_reason",
    "selected_action_score": 0.6,
    "success_probability": 0.7,
    "action_done": False,
    "unresolved_required_action": True,
    "realized_penalty": 0.0,
    "residual_risk_proxy": 0.1,
    "mitigation_effectiveness": 0.0,
    "coordination_load_proxy": 0.5,
    "burden_before_operator": 0.0,
    "burden_after_operator": 0.5,
}


def _minimal_config() -> dict:
    return {
        "scenario_name": "ai_ds_smoke",
        "random_seed": 1,
        "ai_dataset": {
            "target_column": "unresolved_required_action",
            "include_regimes": ["R0", "R1", "R2"],
            "include_event_geometry": True,
            "include_policy_features": True,
            "include_operator_attributes": True,
            "include_burden_features": True,
            "exclude_leakage_columns": True,
            "add_split_group_columns": True,
            "dataset_version": "C4_v1",
            "non_operational_notice": "Non-operational test notice.",
        },
    }


def test_build_and_validate_tiny_dataset():
    row_b = dict(MIN_DECISION)
    row_b["regime"] = "R1"
    row_b["action_done"] = True
    row_b["unresolved_required_action"] = False

    decisions = pd.DataFrame([MIN_DECISION, row_b])

    events = pd.DataFrame(
        [
            {
                "event_id": "e1",
                "altitude_mean_km": 550.0,
                "distance_threshold_km": 100.0,
                "screening_method": "pairwise",
            }
        ]
    )

    population = pd.DataFrame(
        [
            {
                "satellite_id": "SAT_01",
                "altitude_km": 500.0,
                "size_proxy": 1.0,
                "maneuverability": 0.5,
                "compliance": 0.8,
                "transparency": 0.7,
                "fuel_budget_proxy": 0.6,
                "mission_priority": 0.5,
            },
            {
                "satellite_id": "SAT_02",
                "altitude_km": 520.0,
                "size_proxy": 1.2,
                "maneuverability": 0.6,
                "compliance": 0.7,
                "transparency": 0.6,
                "fuel_budget_proxy": 0.5,
                "mission_priority": 0.6,
            },
        ]
    )

    cfg = _minimal_config()
    ai_df, _, _ = build_ai_dataset(decisions, events, population, cfg)

    assert len(ai_df) == len(decisions)
    assert "unresolved_required_action" in ai_df.columns
    assert set(ai_df["unresolved_required_action"].unique()) <= {0, 1}

    fs = define_feature_sets()
    validate_ai_dataset(ai_df, fs, fs["target_column"])

    for col in (
        "row_id",
        "scenario_name",
        "dataset_version",
        "regime",
        "event_id",
        "timestamp_utc",
        "step_index",
        "sat_1",
        "sat_2",
        "operator_1",
        "operator_2",
        "responsible_satellite",
        "responsible_operator",
    ):
        assert col in ai_df.columns

    leak = set(fs["excluded_leakage_columns"])
    feats = set(fs["allowed_numeric_features"]) | set(fs["allowed_categorical_features"])
    assert not (feats & leak)

    assert not ai_df["row_id"].duplicated().any()


def test_feature_sets_structure():
    fs = define_feature_sets()
    for key in (
        "target_column",
        "allowed_numeric_features",
        "allowed_categorical_features",
        "excluded_leakage_columns",
        "identifier_columns",
        "grouping_columns",
        "audit_columns",
    ):
        assert key in fs
