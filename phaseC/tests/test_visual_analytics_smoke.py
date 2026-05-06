"""Smoke tests for Phase C6 visual_analytics (no full pipeline)."""

from __future__ import annotations

import pandas as pd

from visual_analytics import plot_orbit_projection, plot_policy_regime_comparison


def test_plot_orbit_and_policy_smoke(tmp_path):
    states = pd.DataFrame(
        {
            "satellite_id": ["SAT_1", "SAT_2"] * 3,
            "step_index": [0, 0, 1, 1, 2, 2],
            "timestamp_utc": ["2026-05-02T00:00:00Z"] * 6,
            "x_km": [100.0, -50.0, 200.0, 0.0, 300.0, 50.0],
            "y_km": [0.0, 100.0, 50.0, 150.0, -20.0, 80.0],
            "z_km": [0.0] * 6,
            "altitude_km": [500.0] * 6,
        }
    )
    pop = pd.DataFrame(
        {
            "satellite_id": ["SAT_1", "SAT_2"],
            "operator": ["OP_A", "OP_B"],
        }
    )
    regime = pd.DataFrame(
        {
            "regime": ["R0", "R1", "R2"],
            "n_unresolved_actions": [1, 0, 1],
            "total_residual_risk_proxy": [0.5, 0.3, 0.4],
            "total_coordination_load_proxy": [1.0, 2.0, 3.0],
            "mean_mitigation_effectiveness": [0.2, 0.35, 0.25],
        }
    )
    cfg = {
        "visual_analytics": {
            "figure_format": "pdf",
            "figure_dpi": 100,
            "max_orbit_points": 5000,
            "orbit_projection_step_index": "last",
        }
    }
    p1 = tmp_path / "orbit.pdf"
    p2 = tmp_path / "policy.pdf"
    plot_orbit_projection(states, pop, p1, cfg)
    plot_policy_regime_comparison(regime, p2, cfg)
    assert p1.is_file() and p1.stat().st_size > 0
    assert p2.is_file() and p2.stat().st_size > 0
