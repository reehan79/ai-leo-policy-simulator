#!/usr/bin/env python3
"""Phase C3: SGP4 propagation, conjunction screening, and policy regimes R0–R2 (non-operational)."""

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
from metrics import NON_OPERATIONAL_NOTICE as CONJUNCTION_NOTICE  # noqa: E402
from policy_engine import apply_policy_regimes  # noqa: E402
from policy_metrics import (  # noqa: E402
    NON_OPERATIONAL_POLICY_NOTICE,
    regime_summary_records,
    summarize_operator_burden,
    summarize_policy_pipeline,
    summarize_policy_regimes,
)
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
        description="Phase C3 policy demo: population, SGP4, screening, R0–R2"
    )
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to YAML config (e.g. phaseC/configs/policy_demo_100sat.yaml)",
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

    out = config["output"]
    pop_path = out_dir / out["population_csv"]
    states_path = out_dir / out["states_csv"]
    events_path = out_dir / out["events_csv"]
    decisions_path = out_dir / out["decisions_csv"]
    regime_csv_path = out_dir / out["regime_summary_csv"]
    operator_csv_path = out_dir / out["operator_summary_csv"]
    summary_path = out_dir / out["summary_json"]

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

    decisions_df = apply_policy_regimes(events_df, pop_df, config)
    _io.write_dataframe_csv(decisions_df, decisions_path)

    regime_df = summarize_policy_regimes(decisions_df, pop_df, config)
    _io.write_dataframe_csv(regime_df, regime_csv_path)

    operator_df = summarize_operator_burden(decisions_df)
    _io.write_dataframe_csv(operator_df, operator_csv_path)

    n_err = int((states_df["sgp4_error"] != 0).sum())
    elapsed = time.perf_counter() - t0

    root_resolved = repo_root.resolve()

    def rel_to_repo(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(root_resolved))
        except ValueError:
            return str(p)

    regimes = list(config["policy"]["regimes"])
    regime_recs = regime_summary_records(regime_df)
    summary = summarize_policy_pipeline(
        scenario_name=scenario_name,
        n_satellites=len(pop_df),
        n_candidate_events=len(events_df),
        regimes=regimes,
        output_files={
            "population_csv": rel_to_repo(pop_path),
            "states_csv": rel_to_repo(states_path),
            "events_csv": rel_to_repo(events_path),
            "decisions_csv": rel_to_repo(decisions_path),
            "regime_summary_csv": rel_to_repo(regime_csv_path),
            "operator_summary_csv": rel_to_repo(operator_csv_path),
            "summary_json": rel_to_repo(summary_path),
        },
        runtime_seconds=round(elapsed, 3),
        regime_summary=regime_recs,
    )
    summary["n_time_steps"] = int(len(grid))
    summary["n_state_rows"] = int(len(states_df))
    summary["n_sgp4_error_rows"] = n_err
    summary["conjunction_non_operational_notice"] = CONJUNCTION_NOTICE
    summary["propagation_non_operational_notice"] = PROPAGATION_NOTICE

    _io.write_json(summary, summary_path)

    print(f"scenario: {scenario_name}")
    print(f"satellites: {len(pop_df)}")
    print(f"candidate events: {len(events_df)}")
    print(f"regimes: {regimes}")
    for _, row in regime_df.iterrows():
        print(
            f"  {row['regime']}: required={row['n_required_actions']} "
            f"unresolved={row['n_unresolved_actions']} "
            f"mean_residual_risk={row['mean_residual_risk_proxy']:.6f} "
            f"burden_top1={row['burden_share_top1']:.6f}"
        )
    print(f"population CSV: {pop_path}")
    print(f"states CSV: {states_path}")
    print(f"events CSV: {events_path}")
    print(f"decisions CSV: {decisions_path}")
    print(f"regime summary CSV: {regime_csv_path}")
    print(f"operator summary CSV: {operator_csv_path}")
    print(f"summary JSON: {summary_path}")
    print(f"runtime_s: {elapsed:.3f}")
    print(NON_OPERATIONAL_POLICY_NOTICE)


if __name__ == "__main__":
    main()
