"""
Close-approach / conjunction-screening candidates from propagated states (non-operational).

Research-grade screening only — not operational collision assessment.
"""

from __future__ import annotations

from typing import Any, List, Mapping, Optional

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

REQUIRED_EVENT_COLUMNS = [
    "event_id",
    "scenario_name",
    "timestamp_utc",
    "step_index",
    "sat_1",
    "sat_2",
    "satellite_name_1",
    "satellite_name_2",
    "operator_1",
    "operator_2",
    "miss_distance_km",
    "relative_velocity_km_s",
    "altitude_mean_km",
    "risk_proxy",
    "screening_method",
    "distance_threshold_km",
]

OPTIONAL_POSITION_COLUMNS = [
    "x1_km",
    "y1_km",
    "z1_km",
    "x2_km",
    "y2_km",
    "z2_km",
]

FULL_EVENT_COLUMNS = REQUIRED_EVENT_COLUMNS + OPTIONAL_POSITION_COLUMNS


def choose_screening_method(n_satellites: int, requested_method: str) -> str:
    """Return ``pairwise`` or ``kdtree``."""
    m = str(requested_method).lower()
    if m == "pairwise":
        return "pairwise"
    if m == "kdtree":
        return "kdtree"
    if m == "auto":
        return "pairwise" if n_satellites <= 300 else "kdtree"
    raise ValueError(
        f"Unknown screening method {requested_method!r}; "
        "expected 'auto', 'pairwise', or 'kdtree'."
    )


def compute_event_risk_proxy(
    miss_distance_km: float,
    relative_velocity_km_s: float,
    screening_config: Mapping[str, Any],
) -> float:
    """Bounded transparent proxy from miss distance and relative speed (not collision probability)."""
    scale = float(screening_config.get("risk_distance_scale_km", 100.0))
    if scale <= 0:
        distance_component = 0.0
    else:
        distance_component = max(0.0, 1.0 - float(miss_distance_km) / scale)
    velocity_component = min(1.0, max(0.0, float(relative_velocity_km_s) / 15.0))
    risk_proxy = distance_component * (0.5 + 0.5 * velocity_component)
    return float(max(0.0, min(1.0, risk_proxy)))


def make_event_id(
    scenario_name: str,
    step_index: int,
    sat_1: str,
    sat_2: str,
    local_index: int,
) -> str:
    """Deterministic readable event identifier."""
    return (
        f"{scenario_name}-step{step_index:05d}-{sat_1}-{sat_2}-e{local_index:05d}"
    )


def _sorted_pair_ids(sat_a: str, sat_b: str) -> tuple[str, str]:
    if sat_a <= sat_b:
        return sat_a, sat_b
    return sat_b, sat_a


def _row_pair_event_dict(
    scenario_name: str,
    step_index: int,
    timestamp_utc: str,
    row_i: pd.Series,
    row_j: pd.Series,
    screening_config: Mapping[str, Any],
    screening_method: str,
) -> dict[str, Any]:
    sid_i = str(row_i["satellite_id"])
    sid_j = str(row_j["satellite_id"])
    sat_1, sat_2 = _sorted_pair_ids(sid_i, sid_j)
    if sat_1 == sid_i:
        first, second = row_i, row_j
    else:
        first, second = row_j, row_i

    x1, y1, z1 = float(first["x_km"]), float(first["y_km"]), float(first["z_km"])
    x2, y2, z2 = float(second["x_km"]), float(second["y_km"]), float(second["z_km"])
    vx1, vy1, vz1 = (
        float(first["vx_km_s"]),
        float(first["vy_km_s"]),
        float(first["vz_km_s"]),
    )
    vx2, vy2, vz2 = (
        float(second["vx_km_s"]),
        float(second["vy_km_s"]),
        float(second["vz_km_s"]),
    )
    dr = np.array([x2 - x1, y2 - y1, z2 - z1], dtype=float)
    dv = np.array([vx2 - vx1, vy2 - vy1, vz2 - vz1], dtype=float)
    miss = float(np.linalg.norm(dr))
    vrel = float(np.linalg.norm(dv))
    alt_m = 0.5 * (float(first["altitude_km"]) + float(second["altitude_km"]))

    thresh = float(screening_config["distance_threshold_km"])
    risk = compute_event_risk_proxy(miss, vrel, screening_config)

    return {
        "scenario_name": scenario_name,
        "timestamp_utc": timestamp_utc,
        "step_index": int(step_index),
        "sat_1": sat_1,
        "sat_2": sat_2,
        "satellite_name_1": str(first["satellite_name"]),
        "satellite_name_2": str(second["satellite_name"]),
        "operator_1": str(first["operator"]),
        "operator_2": str(second["operator"]),
        "miss_distance_km": miss,
        "relative_velocity_km_s": vrel,
        "altitude_mean_km": alt_m,
        "risk_proxy": risk,
        "screening_method": screening_method,
        "distance_threshold_km": thresh,
        "x1_km": x1,
        "y1_km": y1,
        "z1_km": z1,
        "x2_km": x2,
        "y2_km": y2,
        "z2_km": z2,
    }


def _apply_pair_filters(
    row_i: pd.Series,
    row_j: pd.Series,
    screening_config: Mapping[str, Any],
    miss: float,
    vrel: float,
) -> bool:
    if not screening_config.get("same_operator_events", True):
        if str(row_i["operator"]) == str(row_j["operator"]):
            return False
    if miss > float(screening_config["distance_threshold_km"]) + 1e-9:
        return False
    min_v = float(screening_config.get("min_relative_velocity_km_s", 0.0))
    if min_v > 0.0 and vrel < min_v - 1e-12:
        return False
    return True


def _collect_pair_indices_pairwise(
    sorted_df: pd.DataFrame, screening_config: Mapping[str, Any]
) -> List[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    n = len(sorted_df)
    for i in range(n):
        row_i = sorted_df.iloc[i]
        for j in range(i + 1, n):
            row_j = sorted_df.iloc[j]
            if not screening_config.get("same_operator_events", True):
                if str(row_i["operator"]) == str(row_j["operator"]):
                    continue
            x1, y1, z1 = row_i["x_km"], row_i["y_km"], row_i["z_km"]
            x2, y2, z2 = row_j["x_km"], row_j["y_km"], row_j["z_km"]
            dr = np.array(
                [float(x2) - float(x1), float(y2) - float(y1), float(z2) - float(z1)]
            )
            dv = np.array(
                [
                    float(row_j["vx_km_s"]) - float(row_i["vx_km_s"]),
                    float(row_j["vy_km_s"]) - float(row_i["vy_km_s"]),
                    float(row_j["vz_km_s"]) - float(row_i["vz_km_s"]),
                ]
            )
            miss = float(np.linalg.norm(dr))
            vrel = float(np.linalg.norm(dv))
            if not _apply_pair_filters(row_i, row_j, screening_config, miss, vrel):
                continue
            pairs.append((i, j))
    return pairs


def _collect_pair_indices_kdtree(
    sorted_df: pd.DataFrame, screening_config: Mapping[str, Any]
) -> List[tuple[int, int]]:
    thresh = float(screening_config["distance_threshold_km"])
    pts = sorted_df[["x_km", "y_km", "z_km"]].to_numpy(dtype=float)
    tree = cKDTree(pts)
    raw = tree.query_pairs(thresh, output_type="ndarray")
    pairs: list[tuple[int, int]] = []
    for i, j in raw:
        if i > j:
            i, j = j, i
        row_i = sorted_df.iloc[int(i)]
        row_j = sorted_df.iloc[int(j)]
        dr = pts[j] - pts[i]
        dv = sorted_df.iloc[j][["vx_km_s", "vy_km_s", "vz_km_s"]].to_numpy(
            dtype=float
        ) - sorted_df.iloc[i][["vx_km_s", "vy_km_s", "vz_km_s"]].to_numpy(
            dtype=float
        )
        miss = float(np.linalg.norm(dr))
        vrel = float(np.linalg.norm(dv))
        if not _apply_pair_filters(row_i, row_j, screening_config, miss, vrel):
            continue
        pairs.append((int(i), int(j)))
    pairs.sort()
    return pairs


def _cap_events_per_step(
    events: List[dict[str, Any]], max_per_step: int
) -> List[dict[str, Any]]:
    if max_per_step <= 0 or len(events) <= max_per_step:
        return events
    events.sort(
        key=lambda e: (
            float(e["miss_distance_km"]),
            str(e["sat_1"]),
            str(e["sat_2"]),
        )
    )
    return events[:max_per_step]


def screen_step_pairwise(
    step_states: pd.DataFrame, screening_config: Mapping[str, Any]
) -> List[dict[str, Any]]:
    """Pairwise conjunction screening for one time step (small populations)."""
    if len(step_states) < 2:
        return []
    sorted_df = step_states.sort_values("satellite_id", kind="mergesort").reset_index(
        drop=True
    )
    scenario_name = str(sorted_df.iloc[0]["scenario_name"])
    timestamp_utc = str(sorted_df.iloc[0]["timestamp_utc"])
    step_index = int(sorted_df.iloc[0]["step_index"])
    pairs = _collect_pair_indices_pairwise(sorted_df, screening_config)
    out: list[dict[str, Any]] = []
    for i, j in pairs:
        d = _row_pair_event_dict(
            scenario_name,
            step_index,
            timestamp_utc,
            sorted_df.iloc[i],
            sorted_df.iloc[j],
            screening_config,
            "pairwise",
        )
        out.append(d)
    max_cap = int(screening_config.get("max_events_per_step", 10**9))
    return _cap_events_per_step(out, max_cap)


def screen_step_kdtree(
    step_states: pd.DataFrame, screening_config: Mapping[str, Any]
) -> List[dict[str, Any]]:
    """KD-tree conjunction screening for one time step (larger populations)."""
    if len(step_states) < 2:
        return []
    sorted_df = step_states.sort_values("satellite_id", kind="mergesort").reset_index(
        drop=True
    )
    scenario_name = str(sorted_df.iloc[0]["scenario_name"])
    timestamp_utc = str(sorted_df.iloc[0]["timestamp_utc"])
    step_index = int(sorted_df.iloc[0]["step_index"])
    pairs = _collect_pair_indices_kdtree(sorted_df, screening_config)
    out: list[dict[str, Any]] = []
    for i, j in pairs:
        d = _row_pair_event_dict(
            scenario_name,
            step_index,
            timestamp_utc,
            sorted_df.iloc[i],
            sorted_df.iloc[j],
            screening_config,
            "kdtree",
        )
        out.append(d)
    max_cap = int(screening_config.get("max_events_per_step", 10**9))
    return _cap_events_per_step(out, max_cap)


def _valid_state_mask(states_df: pd.DataFrame) -> pd.Series:
    ok_err = states_df["sgp4_error"] == 0
    for c in ("x_km", "y_km", "z_km", "vx_km_s", "vy_km_s", "vz_km_s"):
        col = pd.to_numeric(states_df[c], errors="coerce")
        ok_err = ok_err & col.notna() & np.isfinite(col.to_numpy())
    return ok_err


def screen_conjunction_candidates(
    states_df: pd.DataFrame,
    population_df: Optional[pd.DataFrame] = None,
    config: Optional[Mapping[str, Any]] = None,
) -> pd.DataFrame:
    """
    Screen propagated states for conjunction-screening candidate close approaches.

    ``population_df`` is optional; operator attributes are taken from ``states_df``
    when present.
    """
    _ = population_df
    if config is None:
        raise ValueError("config is required for screening")
    screening_config = dict(config["screening"])
    scenario_name = str(config["scenario_name"])

    base = states_df.loc[_valid_state_mask(states_df)].copy()
    if base.empty:
        return pd.DataFrame(columns=FULL_EVENT_COLUMNS)

    all_events: list[dict[str, Any]] = []

    for step_index in sorted(base["step_index"].unique()):
        step = base.loc[base["step_index"] == step_index]
        n_sats = len(step)
        if n_sats < 2:
            continue
        req = str(screening_config.get("method", "auto"))
        method = choose_screening_method(n_sats, req)
        if method == "pairwise":
            raw = screen_step_pairwise(step, screening_config)
        else:
            raw = screen_step_kdtree(step, screening_config)
        all_events.extend(raw)

    all_events.sort(
        key=lambda e: (
            int(e["step_index"]),
            float(e["miss_distance_km"]),
            str(e["sat_1"]),
            str(e["sat_2"]),
        )
    )

    per_step_counter: dict[int, int] = {}
    for e in all_events:
        si = int(e["step_index"])
        per_step_counter[si] = per_step_counter.get(si, 0) + 1
        e["event_id"] = make_event_id(
            scenario_name, si, e["sat_1"], e["sat_2"], per_step_counter[si] - 1
        )

    if not all_events:
        return pd.DataFrame(columns=FULL_EVENT_COLUMNS)

    out_df = pd.DataFrame(all_events)
    for c in FULL_EVENT_COLUMNS:
        if c not in out_df.columns:
            out_df[c] = np.nan
    return out_df[FULL_EVENT_COLUMNS]
