"""End-to-end smoke: small population, short propagation, screening + metrics."""

from __future__ import annotations

import pandas as pd

from population import generate_synthetic_population
from sgp4_propagator import propagate_population
from time_utils import make_time_grid, parse_utc

from conjunction_screen import REQUIRED_EVENT_COLUMNS, screen_conjunction_candidates
from metrics import NON_OPERATIONAL_NOTICE, summarize_conjunction_events


def test_mini_pipeline_and_summary_keys():
    config = {
        "scenario_name": "conj_pipe_smoke",
        "random_seed": 99,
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
    assert isinstance(events, pd.DataFrame)
    for c in REQUIRED_EVENT_COLUMNS:
        assert c in events.columns

    summary_cfg = dict(config)
    summary_cfg["_runtime_seconds"] = 0.01
    summ = summarize_conjunction_events(events, states, pop, summary_cfg)
    required_keys = [
        "scenario_name",
        "n_satellites",
        "n_time_steps",
        "n_state_rows",
        "n_candidate_events",
        "distance_threshold_km",
        "screening_method_requested",
        "screening_methods_used",
        "same_operator_events",
        "mean_miss_distance_km",
        "min_miss_distance_km",
        "mean_relative_velocity_km_s",
        "max_risk_proxy",
        "mean_risk_proxy",
        "operator_pair_counts",
        "events_by_step_summary",
        "runtime_seconds",
        "non_operational_notice",
    ]
    for k in required_keys:
        assert k in summ
    assert summ["non_operational_notice"] == NON_OPERATIONAL_NOTICE
