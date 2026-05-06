"""Summary metrics for conjunction-screening candidate events (non-operational)."""

from __future__ import annotations

from collections import Counter
from typing import Any, Mapping, Optional

import pandas as pd

from conjunction_screen import choose_screening_method

NON_OPERATIONAL_NOTICE = (
    "These are research-grade conjunction-screening candidates derived from SGP4 "
    "propagation for policy simulation and visualization. They are not operational "
    "collision warnings, certified conjunction assessments, or flight-safety "
    "recommendations."
)


def summarize_conjunction_events(
    events_df: pd.DataFrame,
    states_df: Optional[pd.DataFrame] = None,
    population_df: Optional[pd.DataFrame] = None,
    config: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    """Aggregate statistics for a conjunction-screening candidate table."""
    screening = dict(config.get("screening", {})) if config else {}
    scenario_name = str(config.get("scenario_name", "")) if config else ""

    if population_df is not None and len(population_df) > 0:
        n_satellites = int(len(population_df))
    elif states_df is not None and len(states_df) > 0:
        n_satellites = int(states_df["satellite_id"].nunique())
    else:
        n_satellites = 0

    n_time_steps = 0
    n_state_rows = 0
    if states_df is not None:
        n_state_rows = int(len(states_df))
        if "step_index" in states_df.columns and len(states_df) > 0:
            n_time_steps = int(states_df["step_index"].nunique())

    n_candidate_events = int(len(events_df))
    distance_threshold_km = float(screening.get("distance_threshold_km", float("nan")))
    screening_method_requested = str(screening.get("method", "auto"))

    if n_candidate_events > 0 and "screening_method" in events_df.columns:
        screening_methods_used = sorted(
            events_df["screening_method"].dropna().unique().tolist()
        )
    elif config is not None:
        screening_methods_used = [
            choose_screening_method(n_satellites, screening_method_requested)
        ]
    else:
        screening_methods_used = []

    same_operator_events = bool(screening.get("same_operator_events", True))

    mean_miss = None
    min_miss = None
    mean_vrel = None
    max_risk = None
    mean_risk = None
    if n_candidate_events > 0:
        mean_miss = float(events_df["miss_distance_km"].mean())
        min_miss = float(events_df["miss_distance_km"].min())
        mean_vrel = float(events_df["relative_velocity_km_s"].mean())
        max_risk = float(events_df["risk_proxy"].max())
        mean_risk = float(events_df["risk_proxy"].mean())

    operator_pair_counts: dict[str, int] = {}
    if n_candidate_events > 0:
        pairs = [
            tuple(sorted((str(a), str(b))))
            for a, b in zip(events_df["operator_1"], events_df["operator_2"])
        ]
        for key, cnt in Counter(pairs).items():
            operator_pair_counts[f"{key[0]}|{key[1]}"] = int(cnt)

    events_by_step_summary: list[dict[str, Any]] = []
    if n_candidate_events > 0 and "step_index" in events_df.columns:
        grp = events_df.groupby("step_index", sort=True).size().reset_index(name="n_events")
        events_by_step_summary = grp.astype({"step_index": int, "n_events": int}).to_dict(
            orient="records"
        )

    runtime_seconds = None
    if config is not None and "_runtime_seconds" in config:
        rs = config["_runtime_seconds"]
        if rs is not None:
            runtime_seconds = float(rs)

    out: dict[str, Any] = {
        "scenario_name": scenario_name,
        "n_satellites": n_satellites,
        "n_time_steps": n_time_steps,
        "n_state_rows": n_state_rows,
        "n_candidate_events": n_candidate_events,
        "distance_threshold_km": distance_threshold_km,
        "screening_method_requested": screening_method_requested,
        "screening_methods_used": screening_methods_used,
        "same_operator_events": same_operator_events,
        "mean_miss_distance_km": mean_miss,
        "min_miss_distance_km": min_miss,
        "mean_relative_velocity_km_s": mean_vrel,
        "max_risk_proxy": max_risk,
        "mean_risk_proxy": mean_risk,
        "operator_pair_counts": operator_pair_counts,
        "events_by_step_summary": events_by_step_summary,
        "runtime_seconds": runtime_seconds,
        "non_operational_notice": NON_OPERATIONAL_NOTICE,
    }
    return out
