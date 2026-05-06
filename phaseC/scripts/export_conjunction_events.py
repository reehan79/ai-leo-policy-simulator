#!/usr/bin/env python3
"""Phase C2: propagate synthetic population and export conjunction-screening candidates (non-operational)."""

from __future__ import annotations

import argparse
import importlib.util
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

_spec = importlib.util.spec_from_file_location("phasec_io_impl", SRC / "io.py")
_io = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_io)

from conjunction_screen import screen_conjunction_candidates  # noqa: E402
from metrics import NON_OPERATIONAL_NOTICE, summarize_conjunction_events  # noqa: E402
from population import generate_synthetic_population  # noqa: E402
from sgp4_propagator import propagate_population  # noqa: E402
from time_utils import make_time_grid, parse_utc  # noqa: E402

PROPAGATION_NOTICE = (
    "This SGP4 propagation layer is intended for research-grade policy simulation "
    "and visualization only. It is not operational SSA, certified conjunction "
    "assessment, or flight-safety decision support."
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Phase C2 conjunction-screening candidate export"
    )
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to YAML config (e.g. phaseC/configs/conjunction_demo_100sat.yaml)",
    )
    args = parser.parse_args()
    cfg_path = args.config.resolve()
    repo_root = Path.cwd()

    t0 = time.perf_counter()
    config = _io.load_yaml_config(cfg_path)

    scenario_name = config["scenario_name"]
    out_dir = Path(config["output"]["output_dir"])
    if not out_dir.is_absolute():
        out_dir = repo_root / out_dir
    _io.ensure_dir(out_dir)

    pop_path = out_dir / config["output"]["population_csv"]
    states_path = out_dir / config["output"]["states_csv"]
    events_path = out_dir / config["output"]["events_csv"]
    summary_path = out_dir / config["output"]["summary_json"]

    pop_df = generate_synthetic_population(config)
    _io.write_dataframe_csv(pop_df, pop_path)

    prop = config["propagation"]
    start = parse_utc(prop["start_time_utc"])
    grid = make_time_grid(
        start, float(prop["duration_hours"]), int(prop["step_seconds"])
    )
    states_df = propagate_population(pop_df, scenario_name, grid, config)
    _io.write_dataframe_csv(states_df, states_path)

    events_df = screen_conjunction_candidates(states_df, pop_df, config)
    _io.write_dataframe_csv(events_df, events_path)

    n_err = int((states_df["sgp4_error"] != 0).sum())
    elapsed = time.perf_counter() - t0

    root_resolved = repo_root.resolve()

    def rel_to_repo(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(root_resolved))
        except ValueError:
            return str(p)

    summary_cfg = dict(config)
    summary_cfg["_runtime_seconds"] = round(elapsed, 3)
    conj_summary = summarize_conjunction_events(
        events_df, states_df, pop_df, summary_cfg
    )

    summary = {
        "scenario_name": scenario_name,
        "n_satellites": int(len(pop_df)),
        "n_time_steps": int(len(grid)),
        "n_state_rows": int(len(states_df)),
        "n_sgp4_error_rows": n_err,
        "duration_hours": float(prop["duration_hours"]),
        "step_seconds": int(prop["step_seconds"]),
        "n_candidate_events": conj_summary["n_candidate_events"],
        "distance_threshold_km": conj_summary["distance_threshold_km"],
        "screening_method_requested": conj_summary["screening_method_requested"],
        "screening_methods_used": conj_summary["screening_methods_used"],
        "same_operator_events": conj_summary["same_operator_events"],
        "min_miss_distance_km": conj_summary["min_miss_distance_km"],
        "mean_miss_distance_km": conj_summary["mean_miss_distance_km"],
        "mean_relative_velocity_km_s": conj_summary["mean_relative_velocity_km_s"],
        "max_risk_proxy": conj_summary["max_risk_proxy"],
        "mean_risk_proxy": conj_summary["mean_risk_proxy"],
        "operator_pair_counts": conj_summary["operator_pair_counts"],
        "events_by_step_summary": conj_summary["events_by_step_summary"],
        "output_files": {
            "population_csv": rel_to_repo(pop_path),
            "states_csv": rel_to_repo(states_path),
            "events_csv": rel_to_repo(events_path),
            "summary_json": rel_to_repo(summary_path),
        },
        "runtime_seconds": round(elapsed, 3),
        "non_operational_notice": NON_OPERATIONAL_NOTICE,
        "propagation_non_operational_notice": PROPAGATION_NOTICE,
        "conjunction_metrics": conj_summary,
    }
    _io.write_json(summary, summary_path)

    print(f"scenario: {scenario_name}")
    print(f"satellites: {len(pop_df)}")
    print(f"time steps: {len(grid)}")
    print(f"candidate events: {len(events_df)}")
    print(f"screening methods used: {conj_summary['screening_methods_used']}")
    if conj_summary["min_miss_distance_km"] is not None:
        print(f"minimum miss distance (km): {conj_summary['min_miss_distance_km']:.6f}")
    else:
        print("minimum miss distance (km): n/a")
    if conj_summary["max_risk_proxy"] is not None:
        print(f"maximum risk proxy: {conj_summary['max_risk_proxy']:.6f}")
    else:
        print("maximum risk proxy: n/a")
    print(f"population CSV: {pop_path}")
    print(f"states CSV: {states_path}")
    print(f"events CSV: {events_path}")
    print(f"summary JSON: {summary_path}")
    print(f"runtime_s: {elapsed:.3f}")
    print(NON_OPERATIONAL_NOTICE)


if __name__ == "__main__":
    main()
