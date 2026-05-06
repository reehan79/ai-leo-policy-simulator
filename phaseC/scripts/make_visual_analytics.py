#!/usr/bin/env python3
"""Phase C6: C1–C5 pipeline plus visual analytics figures and dashboard JSON exports."""

from __future__ import annotations

import argparse
import importlib.util
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

_spec = importlib.util.spec_from_file_location("phasec_io_impl", SRC / "io.py")
_io = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_io)

from ai_dataset import (  # noqa: E402
    build_ai_dataset,
    define_feature_sets,
    json_safe_summary,
    summarize_ai_dataset,
    validate_ai_dataset,
    write_dataset_schema,
)
from ai_models import train_and_evaluate_models  # noqa: E402
from conjunction_screen import screen_conjunction_candidates  # noqa: E402
from dashboard_export import export_dashboard_jsons  # noqa: E402
from metrics import NON_OPERATIONAL_NOTICE as CONJUNCTION_NOTICE  # noqa: E402
from policy_engine import apply_policy_regimes  # noqa: E402
from policy_metrics import (  # noqa: E402
    regime_summary_records,
    summarize_operator_burden,
    summarize_policy_pipeline,
    summarize_policy_regimes,
)
from population import generate_synthetic_population  # noqa: E402
from sgp4_propagator import propagate_population  # noqa: E402
from time_utils import make_time_grid, parse_utc  # noqa: E402
from visual_analytics import (  # noqa: E402
    plot_ai_model_performance,
    plot_ai_triage_priority,
    plot_conjunction_network,
    plot_operator_burden_heatmap,
    plot_orbit_projection,
    plot_policy_regime_comparison,
)

PROPAGATION_NOTICE = (
    "This SGP4 propagation layer is intended for research-grade policy simulation "
    "and visualization only. It is not operational SSA, certified conjunction "
    "assessment, or flight-safety decision support."
)


def _xgboost_gate(models: list[str]) -> None:
    if "XGBClassifier" not in models:
        return
    try:
        import xgboost  # noqa: F401
    except ImportError:
        print(
            "Install xgboost to run Phase C5 XGBoost model training: pip install xgboost",
            file=sys.stderr,
        )
        raise SystemExit(2) from None


def _scores_df_to_markdown_table(scores_df, max_rows: int = 80) -> str:
    if scores_df is None or scores_df.empty:
        return "_No scores._"
    show = scores_df.head(max_rows).copy()
    cols = list(show.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = [header, sep]
    for _, r in show.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, int)) and not isinstance(v, bool):
                try:
                    vf = float(v)
                    cells.append(f"{vf:.6g}")
                except (TypeError, ValueError):
                    cells.append(str(v))
            else:
                cells.append(str(v))
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def _json_safe_for_file(obj):
    import math as math_mod

    if isinstance(obj, dict):
        return {str(k): _json_safe_for_file(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_safe_for_file(x) for x in obj]
    if isinstance(obj, float):
        if math_mod.isnan(obj) or math_mod.isinf(obj):
            return None
        return obj
    return obj


def _write_best_model_markdown(
    path: Path,
    scenario_name: str,
    dataset_version: str,
    best_summary: dict,
    scores_df,
    notice: str,
) -> None:
    lines = [
        "# Phase C5 AI model training summary",
        "",
        "## Scenario",
        "",
        scenario_name,
        "",
        "## Dataset version",
        "",
        dataset_version,
        "",
        "## Target",
        "",
        "`unresolved_required_action`: 1 when action_required is true and action_done "
        "is false; 0 otherwise (simulated policy outcomes).",
        "",
        "## Experiments",
        "",
        "- **strict_pre_event**: cleaner predictive triage using event geometry, "
        "operator/satellite attributes, and regime — excludes simulated policy outputs "
        "near the decision boundary (e.g. success_probability, selected_action_score, "
        "burden proxies).",
        "",
        "- **policy_aware**: simulated-policy-output-assisted triage; includes selected "
        "governance-style features. **Not** pure pre-event prediction.",
        "",
        "## Best models",
        "",
    ]
    bo = best_summary.get("best_overall") or {}
    bs = best_summary.get("best_strict") or {}
    pr = best_summary.get("preferred_reporting") or {}
    lines.extend(
        [
            f"- **Best overall** ({bo.get('experiment', '?')} / {bo.get('model', '?')}): "
            f"primary metric value in scores table below.",
            f"- **Best strict_pre_event**: {bs.get('experiment', 'n/a')} / {bs.get('model', 'n/a')}.",
            f"- **Preferred reporting**: {pr.get('experiment', '?')} / {pr.get('model', '?')} "
            f"— {best_summary.get('preference_rationale', '')}",
            "",
            "## Metric table (held-out test, all runs)",
            "",
        ]
    )
    lines.append(_scores_df_to_markdown_table(scores_df))
    lines.extend(
        [
            "",
            "## Non-operational notice",
            "",
            notice,
            "",
            "## Limitations",
            "",
            "- Synthetic population",
            "- Research-grade SGP4 screening only",
            "- Proxy policy outcomes",
            "- Class imbalance; small demos may have unstable metrics",
            "- No operational deployment; not SSA, collision prediction, maneuver "
            "recommendation, or flight-safety decision support",
            "",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _require_c6_keys(out: dict) -> None:
    keys = [
        "figures_dir",
        "dashboard_export_dir",
        "orbit_projection_figure",
        "conjunction_network_figure",
        "policy_regime_comparison_figure",
        "operator_burden_heatmap_figure",
        "ai_model_performance_figure",
        "ai_triage_priority_figure",
        "scenario_summary_json",
        "orbit_sample_json",
        "conjunction_events_json",
        "policy_summary_json",
        "operator_burden_json",
        "ai_triage_json",
        "manifest_json",
    ]
    missing = [k for k in keys if k not in out]
    if missing:
        raise ValueError(f"Config output block missing Phase C6 keys: {missing}")


def run_visual_analytics_from_config(
    cfg_path: Path,
    repo_root: Path | None = None,
    *,
    verbose: bool = True,
) -> dict:
    """Run the full Phase C6 pipeline (C1–C5 plus figures and dashboard JSON).

    Parameters
    ----------
    cfg_path
        Absolute or resolved path to the scenario YAML.
    repo_root
        Repository root for resolving relative paths in the config. When ``None``,
        uses :func:`Path.cwd()` (same as the CLI when launched from the repo root).
    verbose
        When true, print the same progress summary as the CLI script.

    Returns
    -------
    dict
        ``runtime_seconds`` (float), ``scenario_name`` (str), and ``generated_files``
        (str -> str paths relative to ``repo_root`` where possible).
    """
    cfg_path = cfg_path.resolve()
    if repo_root is None:
        repo_root = Path.cwd()
    repo_root = repo_root.resolve()

    config = _io.load_yaml_config(cfg_path)
    if "visual_analytics" not in config:
        raise ValueError("Config must include a 'visual_analytics' block")
    if "ai_dataset" not in config:
        raise ValueError("Config must include an 'ai_dataset' block")
    if "ai_training" not in config:
        raise ValueError("Config must include an 'ai_training' block")

    out = config["output"]
    _require_c6_keys(out)

    at = config["ai_training"]
    _xgboost_gate(list(at.get("models", [])))

    scenario_name = config["scenario_name"]
    out_dir = Path(out["output_dir"])
    if not out_dir.is_absolute():
        out_dir = repo_root / out_dir
    _io.ensure_dir(out_dir)

    figures_dir = Path(out["figures_dir"])
    if not figures_dir.is_absolute():
        figures_dir = repo_root / figures_dir
    _io.ensure_dir(figures_dir)

    dash_dir = Path(out["dashboard_export_dir"])
    if not dash_dir.is_absolute():
        dash_dir = repo_root / dash_dir
    _io.ensure_dir(dash_dir)

    pop_path = out_dir / out["population_csv"]
    states_path = out_dir / out["states_csv"]
    events_path = out_dir / out["events_csv"]
    decisions_path = out_dir / out["decisions_csv"]
    regime_csv_path = out_dir / out["regime_summary_csv"]
    operator_csv_path = out_dir / out["operator_summary_csv"]
    summary_path = out_dir / out["summary_json"]

    ai_csv_path = out_dir / out["ai_dataset_csv"]
    ai_schema_path = out_dir / out["ai_dataset_schema_md"]
    ai_summary_json_path = out_dir / out["ai_dataset_summary_json"]

    scores_csv_path = out_dir / out["ai_model_scores_csv"]
    pred_sample_path = out_dir / out["ai_predictions_sample_csv"]
    best_md_path = out_dir / out["ai_best_model_summary_md"]
    train_summary_json_path = out_dir / out["ai_training_summary_json"]

    fig_orbit = figures_dir / out["orbit_projection_figure"]
    fig_conj = figures_dir / out["conjunction_network_figure"]
    fig_policy = figures_dir / out["policy_regime_comparison_figure"]
    fig_burden = figures_dir / out["operator_burden_heatmap_figure"]
    fig_ai_perf = figures_dir / out["ai_model_performance_figure"]
    fig_ai_triage = figures_dir / out["ai_triage_priority_figure"]

    t0 = time.perf_counter()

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
    elapsed_pre_ai = time.perf_counter() - t0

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
        runtime_seconds=round(elapsed_pre_ai, 3),
        regime_summary=regime_recs,
    )
    summary["n_time_steps"] = int(len(grid))
    summary["n_state_rows"] = int(len(states_df))
    summary["n_sgp4_error_rows"] = n_err
    summary["conjunction_non_operational_notice"] = CONJUNCTION_NOTICE
    summary["propagation_non_operational_notice"] = PROPAGATION_NOTICE

    _io.write_json(summary, summary_path)

    ai_df, schema_info, _ = build_ai_dataset(
        decisions_df, events_df, pop_df, config
    )
    try:
        cfg_rel = str(cfg_path.resolve().relative_to(root_resolved))
    except ValueError:
        cfg_rel = str(cfg_path)
    schema_info["generation_command"] = (
        f"python phaseC/scripts/make_visual_analytics.py --config {cfg_rel}"
    )

    feature_sets = define_feature_sets()
    validate_ai_dataset(ai_df, feature_sets, feature_sets["target_column"])

    write_dataset_schema(schema_info, ai_schema_path)

    ai_summary = summarize_ai_dataset(ai_df, feature_sets, config)
    _io.write_json(json_safe_summary(ai_summary), ai_summary_json_path)

    _io.write_dataframe_csv(ai_df, ai_csv_path)

    scores_df, pred_df, best_model_summary, training_summary = train_and_evaluate_models(
        ai_df, config
    )

    training_summary["output_paths"] = {
        "ai_model_scores_csv": rel_to_repo(scores_csv_path),
        "ai_predictions_sample_csv": rel_to_repo(pred_sample_path),
        "ai_best_model_summary_md": rel_to_repo(best_md_path),
        "ai_training_summary_json": rel_to_repo(train_summary_json_path),
    }

    _io.write_dataframe_csv(scores_df, scores_csv_path)
    _io.write_dataframe_csv(pred_df, pred_sample_path)

    dataset_version = str(config.get("ai_dataset", {}).get("dataset_version", "C4_v1"))
    notice_c5 = str(at.get("non_operational_notice", ""))
    _write_best_model_markdown(
        best_md_path,
        scenario_name,
        dataset_version,
        best_model_summary,
        scores_df,
        notice_c5,
    )

    serial_summary = _json_safe_for_file(json_safe_summary(training_summary))
    _io.write_json(serial_summary, train_summary_json_path)

    va = config["visual_analytics"]
    notice_c6 = str(va.get("non_operational_notice", ""))

    plot_orbit_projection(states_df, pop_df, fig_orbit, config)
    plot_conjunction_network(events_df, fig_conj, config)
    plot_policy_regime_comparison(regime_df, fig_policy, config)
    plot_operator_burden_heatmap(operator_df, fig_burden, config)
    plot_ai_model_performance(scores_df, fig_ai_perf, config)
    plot_ai_triage_priority(
        pred_df, fig_ai_triage, config, scores_df=scores_df, best_model_summary=best_model_summary
    )

    figure_paths = {
        "orbit_projection_figure": fig_orbit,
        "conjunction_network_figure": fig_conj,
        "policy_regime_comparison_figure": fig_policy,
        "operator_burden_heatmap_figure": fig_burden,
        "ai_model_performance_figure": fig_ai_perf,
        "ai_triage_priority_figure": fig_ai_triage,
    }

    export_dashboard_jsons(
        repo_root=repo_root,
        config=config,
        output_cfg=out,
        visual_cfg=va,
        population_df=pop_df,
        states_df=states_df,
        events_df=events_df,
        decisions_df=decisions_df,
        regime_df=regime_df,
        operator_df=operator_df,
        scores_df=scores_df,
        predictions_df=pred_df,
        ai_summary=ai_summary,
        best_model_summary=best_model_summary,
        figure_paths=figure_paths,
    )

    elapsed = time.perf_counter() - t0

    generated_files: dict[str, str] = {}
    for key, p in figure_paths.items():
        generated_files[key] = rel_to_repo(p)
    dash_out = dash_dir
    for name in [
        out["scenario_summary_json"],
        out["orbit_sample_json"],
        out["conjunction_events_json"],
        out["policy_summary_json"],
        out["operator_burden_json"],
        out["ai_triage_json"],
        out["manifest_json"],
    ]:
        path = dash_out / name
        stem = Path(name).stem
        generated_files[stem] = rel_to_repo(path)

    if verbose:
        print(f"scenario: {scenario_name}")
        print(f"satellites: {len(pop_df)}")
        print(f"candidate events: {len(events_df)}")
        print(f"AI dataset rows: {len(ai_df)}")
        print(
            f"target positive: {ai_summary['target_positive_count']} "
            f"({100.0 * ai_summary['target_positive_rate']:.2f}%)"
        )
        print("figures:")
        for p in figure_paths.values():
            print(f"  {p}")
        print("dashboard JSON:")
        for name in [
            out["scenario_summary_json"],
            out["orbit_sample_json"],
            out["conjunction_events_json"],
            out["policy_summary_json"],
            out["operator_burden_json"],
            out["ai_triage_json"],
            out["manifest_json"],
        ]:
            print(f"  {dash_out / name}")
        print(f"runtime_s: {elapsed:.3f}")
        print(notice_c6)

    return {
        "runtime_seconds": round(elapsed, 3),
        "scenario_name": scenario_name,
        "generated_files": generated_files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Phase C6: C1–C5 pipeline plus visual analytics and dashboard JSON exports"
    )
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to YAML (e.g. phaseC/configs/visual_analytics_demo_100sat.yaml)",
    )
    args = parser.parse_args()
    run_visual_analytics_from_config(args.config.resolve(), Path.cwd(), verbose=True)


if __name__ == "__main__":
    main()
