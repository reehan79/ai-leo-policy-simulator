"""Smoke tests for synthetic population generation."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from population import generate_synthetic_population

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "phaseC" / "configs" / "sgp4_demo_100sat.yaml"

REQUIRED_COLS = [
    "satellite_id",
    "satellite_name",
    "operator",
    "operator_id",
    "altitude_km",
    "inclination_deg",
    "eccentricity",
    "raan_deg",
    "argp_deg",
    "mean_anomaly_deg",
    "mean_motion_rev_per_day",
    "epoch_utc",
    "size_proxy",
    "maneuverability",
    "compliance",
    "transparency",
    "fuel_budget_proxy",
    "mission_priority",
]


def test_population_100_rows_and_columns(io_helpers):
    cfg = io_helpers.load_yaml_config(CONFIG_PATH)
    df = generate_synthetic_population(cfg)
    assert len(df) == 100
    for c in REQUIRED_COLS:
        assert c in df.columns
    assert df["operator"].astype(str).str.len().gt(0).all()


def test_population_altitude_plausible(io_helpers):
    cfg = io_helpers.load_yaml_config(CONFIG_PATH)
    df = generate_synthetic_population(cfg)
    alts = df["altitude_km"].to_numpy()
    assert np.all(alts >= 450.0) and np.all(alts <= 750.0)
