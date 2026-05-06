#!/usr/bin/env python3
"""Run Phase C1 SGP4 demo from a YAML config (non-operational)."""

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

from population import generate_synthetic_population  # noqa: E402
from sgp4_propagator import propagate_population  # noqa: E402
from time_utils import make_time_grid, parse_utc  # noqa: E402

NON_OPERATIONAL_NOTICE = (
    "This SGP4 propagation layer is intended for research-grade policy simulation "
    "and visualization only. It is not operational SSA, certified conjunction "
    "assessment, or flight-safety decision support."
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase C1 SGP4 synthetic LEO demo")
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to YAML config (e.g. phaseC/configs/sgp4_demo_100sat.yaml)",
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

    n_err = int((states_df["sgp4_error"] != 0).sum())
    elapsed = time.perf_counter() - t0

    root_resolved = repo_root.resolve()

    def rel_to_repo(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(root_resolved))
        except ValueError:
            return str(p)

    summary = {
        "scenario_name": scenario_name,
        "n_satellites": int(len(pop_df)),
        "n_time_steps": int(len(grid)),
        "n_state_rows": int(len(states_df)),
        "n_sgp4_error_rows": n_err,
        "duration_hours": float(prop["duration_hours"]),
        "step_seconds": int(prop["step_seconds"]),
        "output_files": {
            "population_csv": rel_to_repo(pop_path),
            "states_csv": rel_to_repo(states_path),
            "summary_json": rel_to_repo(summary_path),
        },
        "runtime_seconds": round(elapsed, 3),
        "non_operational_notice": NON_OPERATIONAL_NOTICE,
    }
    _io.write_json(summary, summary_path)

    print(f"scenario: {scenario_name}")
    print(f"satellites: {len(pop_df)}")
    print(f"time steps: {len(grid)}")
    print(f"state rows: {len(states_df)}")
    print(f"SGP4 error rows: {n_err}")
    print(f"population CSV: {pop_path}")
    print(f"states CSV: {states_path}")
    print(f"summary JSON: {summary_path}")
    print(f"runtime_s: {elapsed:.3f}")


if __name__ == "__main__":
    main()
