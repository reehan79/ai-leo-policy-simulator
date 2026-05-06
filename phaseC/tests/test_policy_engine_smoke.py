"""Smoke tests for policy_engine R0–R2 on synthetic event tables."""

from __future__ import annotations

import pandas as pd

from policy_engine import DECISION_COLUMNS, apply_policy_regimes


def test_apply_policy_regimes_columns_and_invariants():
    population = pd.DataFrame(
        {
            "satellite_id": ["SAT_A", "SAT_B", "SAT_C"],
            "operator": ["OP_X", "OP_Y", "OP_X"],
            "maneuverability": [0.9, 0.5, 0.7],
            "fuel_budget_proxy": [0.8, 0.6, 0.75],
            "compliance": [0.9, 0.8, 0.85],
            "transparency": [0.7, 0.7, 0.6],
            "mission_priority": [0.3, 0.8, 0.5],
        }
    )
    events = pd.DataFrame(
        {
            "event_id": ["e1", "e2", "e3"],
            "timestamp_utc": ["2026-05-02T00:00:00Z"] * 3,
            "step_index": [0, 0, 1],
            "sat_1": ["SAT_A", "SAT_B", "SAT_A"],
            "sat_2": ["SAT_B", "SAT_C", "SAT_C"],
            "operator_1": ["OP_X", "OP_Y", "OP_X"],
            "operator_2": ["OP_Y", "OP_X", "OP_X"],
            "miss_distance_km": [50.0, 40.0, 30.0],
            "relative_velocity_km_s": [10.0, 11.0, 12.0],
            "risk_proxy": [0.15, 0.35, 0.55],
        }
    )
    config = {
        "scenario_name": "policy_engine_smoke",
        "random_seed": 42,
        "policy": {
            "regimes": ["R0", "R1", "R2"],
            "action_threshold_risk_proxy": 0.20,
            "high_risk_threshold_proxy": 0.50,
            "base_action_success_probability": 0.75,
            "coordination_success_bonus": 0.12,
            "enforcement_success_bonus": 0.08,
            "compliance_weight": 0.35,
            "maneuverability_weight": 0.25,
            "fuel_weight": 0.20,
            "transparency_weight": 0.10,
            "mission_priority_weight": 0.10,
            "fairness_weight": 0.30,
            "penalty_scale": 1.0,
            "unresolved_risk_multiplier": 1.0,
            "random_seed_offset": 1000,
        },
    }

    decisions = apply_policy_regimes(events, population, config)
    assert len(decisions) == len(events) * 3
    assert set(decisions["regime"].unique()) == {"R0", "R1", "R2"}
    for c in DECISION_COLUMNS:
        assert c in decisions.columns

    u = decisions["unresolved_required_action"].astype(bool)
    req = decisions["action_required"].astype(bool)
    done = decisions["action_done"].astype(bool)
    assert (u == (req & ~done)).all()

    sp = decisions["success_probability"].astype(float)
    assert (sp >= 0.0).all() and (sp <= 1.0).all()

    assert (decisions["residual_risk_proxy"].astype(float) >= 0.0).all()


def test_empty_events_returns_empty_decisions():
    population = pd.DataFrame(
        {
            "satellite_id": ["SAT_A"],
            "operator": ["OP_X"],
            "maneuverability": [0.5],
            "fuel_budget_proxy": [0.5],
            "compliance": [0.5],
            "transparency": [0.5],
            "mission_priority": [0.5],
        }
    )
    events = pd.DataFrame(
        columns=[
            "event_id",
            "timestamp_utc",
            "step_index",
            "sat_1",
            "sat_2",
            "operator_1",
            "operator_2",
            "miss_distance_km",
            "relative_velocity_km_s",
            "risk_proxy",
        ]
    )
    config = {
        "scenario_name": "empty",
        "random_seed": 1,
        "policy": {
            "regimes": ["R0", "R1", "R2"],
            "action_threshold_risk_proxy": 0.2,
            "high_risk_threshold_proxy": 0.5,
            "base_action_success_probability": 0.75,
            "coordination_success_bonus": 0.12,
            "enforcement_success_bonus": 0.08,
            "compliance_weight": 0.35,
            "maneuverability_weight": 0.25,
            "fuel_weight": 0.20,
            "transparency_weight": 0.10,
            "mission_priority_weight": 0.10,
            "fairness_weight": 0.30,
            "penalty_scale": 1.0,
            "unresolved_risk_multiplier": 1.0,
            "random_seed_offset": 0,
        },
    }
    out = apply_policy_regimes(events, population, config)
    assert len(out) == 0
    for c in DECISION_COLUMNS:
        assert c in out.columns
