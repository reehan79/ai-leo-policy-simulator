"""Synthetic LEO population generation (deterministic from seed)."""

from __future__ import annotations

import math
from typing import Any, Mapping, Optional

import numpy as np
import pandas as pd

from time_utils import parse_utc

MU_KM3_S2 = 398_600.4418
EARTH_RADIUS_KM = 6_378.137


def mean_motion_rev_per_day_from_altitude_km(altitude_km: np.ndarray) -> np.ndarray:
    """Circular-orbit mean motion (revolutions per day) from altitude above WGS-like sphere."""
    a = EARTH_RADIUS_KM + altitude_km
    n_rad_s = np.sqrt(MU_KM3_S2 / (a**3))
    return n_rad_s * 86400.0 / (2.0 * math.pi)


def _uniform_in_ranges(
    rng: np.random.Generator, n: int, low_high: tuple[float, float]
) -> np.ndarray:
    lo, hi = low_high
    return rng.uniform(lo, hi, size=n)


def generate_synthetic_population(
    config: Mapping[str, Any],
    rng: Optional[np.random.Generator] = None,
) -> pd.DataFrame:
    """
    Build a synthetic LEO population table from a loaded YAML config dict.

    Expects keys: random_seed, population{...}, propagation.start_time_utc.
    """
    pop_cfg = config["population"]
    seed = int(config["random_seed"])
    if rng is None:
        rng = np.random.default_rng(seed)

    n = int(pop_cfg["n_satellites"])
    shells = list(pop_cfg["altitude_shells_km"])
    inc_choices = list(pop_cfg["inclination_choices_deg"])
    operator_names = list(pop_cfg["operator_names"])
    n_ops = len(operator_names)

    ecc_lo, ecc_hi = tuple(pop_cfg["eccentricity_range"])
    idx_shell = rng.integers(0, len(shells), size=n)
    base_alt = np.array([shells[i] for i in idx_shell], dtype=float)
    altitude_km = base_alt + rng.uniform(-5.0, 5.0, size=n)

    idx_inc = rng.integers(0, len(inc_choices), size=n)
    base_inc = np.array([inc_choices[i] for i in idx_inc], dtype=float)
    inclination_deg = base_inc + rng.uniform(-0.5, 0.5, size=n)

    eccentricity = rng.uniform(ecc_lo, ecc_hi, size=n)
    raan_deg = rng.uniform(0.0, 360.0, size=n)
    argp_deg = rng.uniform(0.0, 360.0, size=n)
    mean_anomaly_deg = rng.uniform(0.0, 360.0, size=n)

    mean_motion = mean_motion_rev_per_day_from_altitude_km(altitude_km)

    start_iso = config["propagation"]["start_time_utc"]
    epoch_dt = parse_utc(start_iso)
    epoch_utc = np.full(n, epoch_dt.isoformat().replace("+00:00", "Z"))

    operator = np.array([operator_names[i % n_ops] for i in range(n)], dtype=object)
    operator_id = np.array([i % n_ops for i in range(n)], dtype=int)

    satellite_id = np.array([f"SAT_{i+1:05d}" for i in range(n)], dtype=object)
    satellite_name = np.array([f"Synthetic-{sid}" for sid in satellite_id], dtype=object)

    size_proxy = _uniform_in_ranges(rng, n, tuple(pop_cfg["size_proxy_range"]))
    maneuverability = _uniform_in_ranges(rng, n, tuple(pop_cfg["maneuverability_range"]))
    compliance = _uniform_in_ranges(rng, n, tuple(pop_cfg["compliance_range"]))
    transparency = _uniform_in_ranges(rng, n, tuple(pop_cfg["transparency_range"]))
    fuel_budget_proxy = _uniform_in_ranges(
        rng, n, tuple(pop_cfg["fuel_budget_proxy_range"])
    )
    mission_priority = _uniform_in_ranges(
        rng, n, tuple(pop_cfg["mission_priority_range"])
    )

    df = pd.DataFrame(
        {
            "satellite_id": satellite_id,
            "satellite_name": satellite_name,
            "operator": operator,
            "operator_id": operator_id,
            "altitude_km": altitude_km,
            "inclination_deg": inclination_deg,
            "eccentricity": eccentricity,
            "raan_deg": raan_deg,
            "argp_deg": argp_deg,
            "mean_anomaly_deg": mean_anomaly_deg,
            "mean_motion_rev_per_day": mean_motion,
            "epoch_utc": epoch_utc,
            "size_proxy": size_proxy,
            "maneuverability": maneuverability,
            "compliance": compliance,
            "transparency": transparency,
            "fuel_budget_proxy": fuel_budget_proxy,
            "mission_priority": mission_priority,
        }
    )
    return df
