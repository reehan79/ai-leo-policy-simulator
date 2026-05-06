"""Read dashboard JSON exports and figure metadata (no large CSV serving)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from phaseC.backend.services import config_service

_RESULT_BASENAMES: Dict[str, str] = {
    "scenario-summary": "scenario_summary.json",
    "orbit-sample": "orbit_sample.json",
    "conjunction-events": "conjunction_events_sample.json",
    "policy-summary": "policy_summary.json",
    "operator-burden": "operator_burden.json",
    "ai-triage": "ai_triage_sample.json",
    "dashboard-manifest": "dashboard_manifest.json",
}

_FIGURE_SPECS: List[Tuple[str, str]] = [
    ("orbit_projection", "orbit_projection.pdf"),
    ("conjunction_network", "conjunction_network.pdf"),
    ("policy_regime_comparison", "policy_regime_comparison.pdf"),
    ("operator_burden_heatmap", "operator_burden_heatmap.pdf"),
    ("ai_model_performance", "ai_model_performance.pdf"),
    ("ai_triage_priority", "ai_triage_priority.pdf"),
]


def _dashboard_dir() -> Path:
    return config_service.get_phasec_root() / "results" / "dashboard_exports"


def _figures_dir() -> Path:
    return config_service.get_phasec_root() / "figures"


def _basename_for(scenario_id: str, result_type: str) -> str:
    if result_type not in _RESULT_BASENAMES:
        raise ValueError(f"Unsupported result_type: {result_type!r}")
    prefix = config_service.scenario_prefix_from_id(scenario_id)
    return f"{prefix}_{_RESULT_BASENAMES[result_type]}"


def result_path(scenario_id: str, result_type: str) -> Path:
    return _dashboard_dir() / _basename_for(scenario_id, result_type)


def result_exists(scenario_id: str, result_type: str) -> bool:
    return result_path(scenario_id, result_type).is_file()


def build_missing_result_message(
    scenario_id: str,
    result_type: str,
    *,
    config_rel: Optional[str] = None,
) -> str:
    cfg = config_rel or "phaseC/configs/<scenario>.yaml"
    return (
        f"Dashboard export not found for scenario {scenario_id!r} ({result_type}). "
        "Run POST /run/visual-demo with this scenario_id, or execute: "
        f"python phaseC/scripts/make_visual_analytics.py --config {cfg}"
    )


def read_json_result(scenario_id: str, result_type: str) -> Tuple[Any, str]:
    path = result_path(scenario_id, result_type)
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    try:
        rel = str(path.resolve().relative_to(config_service.get_repo_root().resolve()))
    except ValueError:
        rel = str(path)
    return data, rel


def list_figure_files(scenario_id: str) -> List[Dict[str, Any]]:
    prefix = config_service.scenario_prefix_from_id(scenario_id)
    root = config_service.get_repo_root().resolve()
    fig_dir = _figures_dir()
    out: List[Dict[str, Any]] = []
    for figure_id, suffix in _FIGURE_SPECS:
        filename = f"{prefix}_{suffix}"
        path = fig_dir / filename
        exists = path.is_file()
        try:
            rel = str(path.resolve().relative_to(root)) if exists else str(
                (fig_dir / filename).as_posix()
            )
            if not exists:
                rel = f"phaseC/figures/{filename}"
        except ValueError:
            rel = str(path)
        out.append(
            {
                "figure_id": figure_id,
                "filename": filename,
                "relative_path": rel,
                "exists": exists,
            }
        )
    return out
