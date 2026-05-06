"""On-demand Phase C6 visual pipeline execution (allowed configs only)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any, Dict

from phaseC.backend.services import config_service


def _load_make_visual_analytics():
    repo = config_service.get_repo_root()
    script_path = repo / "phaseC" / "scripts" / "make_visual_analytics.py"
    spec = importlib.util.spec_from_file_location(
        "phasec_make_visual_analytics", script_path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load make_visual_analytics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _manifest_path(scenario_id: str) -> Path:
    prefix = config_service.scenario_prefix_from_id(scenario_id)
    return (
        config_service.get_phasec_root()
        / "results"
        / "dashboard_exports"
        / f"{prefix}_dashboard_manifest.json"
    )


def run_visual_pipeline(scenario_id: str, force: bool = False) -> Dict[str, Any]:
    """Run or skip the C6 pipeline; return fields suitable for ``RunResponse``."""
    cfg_path = config_service.resolve_scenario_config(scenario_id)
    manifest = _manifest_path(scenario_id)
    repo_root = config_service.get_repo_root()

    if manifest.is_file() and not force:
        rel_manifest = str(manifest.resolve().relative_to(repo_root.resolve()))
        return {
            "status": "cached",
            "scenario_id": scenario_id,
            "message": "Dashboard manifest already present; skipped rerun (use force=true to regenerate).",
            "runtime_seconds": None,
            "generated_files": {"dashboard_manifest": rel_manifest},
        }

    mod = _load_make_visual_analytics()
    run_fn = getattr(mod, "run_visual_analytics_from_config", None)
    if run_fn is None:
        raise RuntimeError("make_visual_analytics.run_visual_analytics_from_config is missing")

    result = run_fn(cfg_path, repo_root, verbose=False)
    return {
        "status": "generated",
        "scenario_id": scenario_id,
        "message": "Visual analytics pipeline completed.",
        "runtime_seconds": result.get("runtime_seconds"),
        "generated_files": result.get("generated_files") or {},
    }
