"""Smoke tests for SGP4 propagation."""

from __future__ import annotations

import numpy as np

from population import EARTH_RADIUS_KM, generate_synthetic_population
from sgp4_propagator import propagate_population
from time_utils import make_time_grid, parse_utc

REQUIRED_STATE_COLS = [
    "scenario_name",
    "satellite_id",
    "satellite_name",
    "operator",
    "timestamp_utc",
    "step_index",
    "x_km",
    "y_km",
    "z_km",
    "vx_km_s",
    "vy_km_s",
    "vz_km_s",
    "altitude_km",
    "sgp4_error",
]


def test_propagate_small_grid():
    config = {
        "scenario_name": "sgp4_smoke",
        "random_seed": 7,
        "population": {
            "mode": "synthetic",
            "n_satellites": 5,
            "n_operators": 2,
            "operator_names": ["OP_A", "OP_B"],
            "altitude_shells_km": [550],
            "inclination_choices_deg": [87.0],
            "eccentricity_range": [0.001, 0.005],
            "size_proxy_range": [0.0, 1.0],
            "maneuverability_range": [0.0, 1.0],
            "compliance_range": [0.0, 1.0],
            "transparency_range": [0.0, 1.0],
            "fuel_budget_proxy_range": [0.0, 1.0],
            "mission_priority_range": [0.0, 1.0],
        },
        "propagation": {
            "start_time_utc": "2026-06-15T12:00:00Z",
            # 600 s span @ 300 s step => floor(600/300)+1 == 3 epochs (t0, +300s, +600s)
            "duration_hours": 600.0 / 3600.0,
            "step_seconds": 300,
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

    states = propagate_population(pop, "sgp4_smoke", grid, config)
    assert len(states) == 15
    for c in REQUIRED_STATE_COLS:
        assert c in states.columns

    ok = states["sgp4_error"] == 0
    assert ok.sum() >= 12

    r_mag = np.sqrt(
        states["x_km"] ** 2 + states["y_km"] ** 2 + states["z_km"] ** 2
    )
    v_mag = np.sqrt(
        states["vx_km_s"] ** 2
        + states["vy_km_s"] ** 2
        + states["vz_km_s"] ** 2
    )
    for i in states.index:
        if states.loc[i, "sgp4_error"] != 0:
            continue
        assert EARTH_RADIUS_KM + 350.0 < r_mag[i] < EARTH_RADIUS_KM + 950.0
        assert 7.0 < v_mag[i] < 8.0
        assert 350.0 < states.loc[i, "altitude_km"] < 950.0
