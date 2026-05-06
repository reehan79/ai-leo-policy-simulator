"""Smoke tests for conjunction-screening candidate logic."""

from __future__ import annotations

import pandas as pd

from conjunction_screen import (
    REQUIRED_EVENT_COLUMNS,
    screen_conjunction_candidates,
    screen_step_pairwise,
)


def _screening_cfg(**overrides):
    base = {
        "method": "pairwise",
        "distance_threshold_km": 100.0,
        "same_operator_events": True,
        "min_relative_velocity_km_s": 0.0,
        "risk_distance_scale_km": 100.0,
        "max_events_per_step": 10000,
    }
    base.update(overrides)
    return base


def test_pairwise_finds_close_pair_and_columns():
    # Two satellites 50 km apart; threshold 100 km
    states = pd.DataFrame(
        {
            "scenario_name": ["conj_smoke", "conj_smoke"],
            "satellite_id": ["SAT_A", "SAT_B"],
            "satellite_name": ["Syn-A", "Syn-B"],
            "operator": ["OP_A", "OP_B"],
            "timestamp_utc": ["2026-05-02T00:00:00Z"] * 2,
            "step_index": [0, 0],
            "x_km": [7000.0, 7050.0],
            "y_km": [0.0, 0.0],
            "z_km": [0.0, 0.0],
            "vx_km_s": [0.0, 0.0],
            "vy_km_s": [7.5, 7.5],
            "vz_km_s": [0.0, 0.0],
            "altitude_km": [600.0, 600.0],
            "sgp4_error": [0, 0],
        }
    )
    cfg = {
        "scenario_name": "conj_smoke",
        "screening": _screening_cfg(),
    }
    raw = screen_step_pairwise(states, cfg["screening"])
    assert len(raw) == 1
    ev = raw[0]
    assert abs(ev["miss_distance_km"] - 50.0) < 1e-6
    assert 0.0 <= ev["risk_proxy"] <= 1.0

    out = screen_conjunction_candidates(states, None, cfg)
    assert len(out) == 1
    for c in REQUIRED_EVENT_COLUMNS:
        assert c in out.columns
    assert abs(float(out.iloc[0]["miss_distance_km"]) - 50.0) < 1e-6
    assert 0.0 <= float(out.iloc[0]["risk_proxy"]) <= 1.0


def test_same_operator_excluded_when_disabled():
    states = pd.DataFrame(
        {
            "scenario_name": ["conj_smoke", "conj_smoke"],
            "satellite_id": ["SAT_A", "SAT_B"],
            "satellite_name": ["Syn-A", "Syn-B"],
            "operator": ["OP_A", "OP_A"],
            "timestamp_utc": ["2026-05-02T00:00:00Z"] * 2,
            "step_index": [0, 0],
            "x_km": [7000.0, 7050.0],
            "y_km": [0.0, 0.0],
            "z_km": [0.0, 0.0],
            "vx_km_s": [0.0, 0.0],
            "vy_km_s": [7.5, 7.5],
            "vz_km_s": [0.0, 0.0],
            "altitude_km": [600.0, 600.0],
            "sgp4_error": [0, 0],
        }
    )
    cfg = {
        "scenario_name": "conj_smoke",
        "screening": _screening_cfg(same_operator_events=False),
    }
    out = screen_conjunction_candidates(states, None, cfg)
    assert len(out) == 0
