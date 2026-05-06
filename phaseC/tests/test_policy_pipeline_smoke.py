"""End-to-end smoke: small SGP4 run, screening, policy regimes, summaries."""

from __future__ import annotations

import pandas as pd

from conjunction_screen import screen_conjunction_candidates
from policy_engine import apply_policy_regimes
from policy_metrics import (
    NON_OPERATIONAL_POLICY_NOTICE,
    summarize_operator_burden,
    summarize_policy_pipeline,
    summarize_policy_regimes,
)
from population import generate_synthetic_population
from sgp4_propagator import propagate_population
from time_utils import make_time_grid, parse_utc


def test_policy_pipeline_mini():
    config = {
        "scenario_name": "policy_pipe_smoke",
        "random_seed": 101,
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
            "duration_hours": 600.0 / 3600.0,
            "step_seconds": 300,
        },
        "screening": {
            "method": "pairwise",
            "distance_threshold_km": 500.0,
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
        "output": {},
    }
    pop = generate_synthetic_population(config)
    start = parse_utc(config["propagation"]["start_time_utc"])
    grid = make_time_grid(
        start,
        float(config["propagation"]["duration_hours"]),
        int(config["propagation"]["step_seconds"]),
    )
    states = propagate_population(pop, config["scenario_name"], grid, config)
    events = screen_conjunction_candidates(states, pop, config)
    decisions = apply_policy_regimes(events, pop, config)
    regime_df = summarize_policy_regimes(decisions, pop, config)
    op_df = summarize_operator_burden(decisions)

    assert isinstance(decisions, pd.DataFrame)
    assert set(regime_df["regime"].unique()) == {"R0", "R1", "R2"}
    assert len(regime_df) == 3
    assert not op_df.empty or len(events) == 0

    pipe = summarize_policy_pipeline(
        scenario_name=config["scenario_name"],
        n_satellites=len(pop),
        n_candidate_events=len(events),
        regimes=list(config["policy"]["regimes"]),
        output_files={"test": "inline"},
        runtime_seconds=0.001,
    )
    assert pipe["non_operational_notice"] == NON_OPERATIONAL_POLICY_NOTICE
    assert pipe["regimes"] == ["R0", "R1", "R2"]
