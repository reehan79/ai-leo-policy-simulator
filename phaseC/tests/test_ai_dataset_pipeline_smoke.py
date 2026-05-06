"""Mini end-to-end: C1–C3 pipeline slice + C4 AI dataset build."""

from __future__ import annotations

import pandas as pd

from ai_dataset import (
    build_ai_dataset,
    define_feature_sets,
    summarize_ai_dataset,
    validate_ai_dataset,
)
from conjunction_screen import screen_conjunction_candidates
from policy_engine import apply_policy_regimes
from population import generate_synthetic_population
from sgp4_propagator import propagate_population
from time_utils import make_time_grid, parse_utc


def test_ai_dataset_pipeline_mini():
    config = {
        "scenario_name": "ai_dataset_pipe_smoke",
        "random_seed": 202,
        "population": {
            "mode": "synthetic",
            "n_satellites": 20,
            "n_operators": 2,
            "operator_names": ["OP_A", "OP_B"],
            "altitude_shells_km": [550],
            "inclination_choices_deg": [87.0],
            "eccentricity_range": [0.001, 0.005],
            "size_proxy_range": [0.5, 1.0],
            "maneuverability_range": [0.2, 1.0],
            "compliance_range": [0.4, 0.95],
            "transparency_range": [0.3, 0.95],
            "fuel_budget_proxy_range": [0.2, 1.0],
            "mission_priority_range": [0.2, 1.0],
        },
        "propagation": {
            "start_time_utc": "2026-05-02T00:00:00Z",
            # Three grid points: 0, 300, 600 s (inclusive grid)
            "duration_hours": 600.0 / 3600.0,
            "step_seconds": 300,
        },
        "screening": {
            "method": "pairwise",
            # Wide threshold so tiny populations reliably yield candidates
            "distance_threshold_km": 5000.0,
            "same_operator_events": False,
            "min_relative_velocity_km_s": 0.0,
            "risk_distance_scale_km": 100.0,
            "max_events_per_step": 10000,
        },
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
            "non_operational_notice": "Smoke test only.",
        },
        "output": {},
    }
    pop = generate_synthetic_population(config)
    start = parse_utc(config["propagation"]["start_time_utc"])
    grid = make_time_grid(
        start,
        float(config["propagation"]["duration_hours"]),
        int(config["propagation"]["step_seconds"]),
    )
    assert len(grid) == 3

    states = propagate_population(pop, config["scenario_name"], grid, config)
    events = screen_conjunction_candidates(states, pop, config)
    assert len(events) > 0, "expected screening candidates with wide distance threshold"
    decisions = apply_policy_regimes(events, pop, config)

    ai_df, _, _ = build_ai_dataset(decisions, events, pop, config)
    fs = define_feature_sets()
    validate_ai_dataset(ai_df, fs, fs["target_column"])

    assert len(ai_df) == len(decisions)
    summ = summarize_ai_dataset(ai_df, fs, config)
    for key in (
        "scenario_name",
        "dataset_version",
        "n_rows",
        "target_column",
        "target_positive_count",
        "target_positive_rate",
        "regimes_present",
        "n_events",
        "n_satellites",
        "n_operators",
        "allowed_numeric_feature_count",
        "allowed_categorical_feature_count",
        "leakage_columns_excluded",
        "grouping_columns",
        "non_operational_notice",
    ):
        assert key in summ

    assert isinstance(summ["target_positive_rate"], float)
    assert summ["n_rows"] == len(ai_df)
