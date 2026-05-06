"""Repository paths and allowed visual-analytics scenario definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

_DEFAULT_SCENARIO_ID = "visual_analytics_demo_100sat"

_SCENARIOS: Dict[str, Dict[str, str]] = {
    "visual_analytics_demo_100sat": {
        "config_path": "phaseC/configs/visual_analytics_demo_100sat.yaml",
        "description": "Small 100-satellite visual analytics demo",
        "recommended_for": "quick backend and frontend smoke tests",
    },
    "visual_analytics_demo_1000sat": {
        "config_path": "phaseC/configs/visual_analytics_demo_1000sat.yaml",
        "description": "Larger 1000-satellite visual analytics demo",
        "recommended_for": "more meaningful AI and dashboard demonstration",
    },
}


def get_repo_root() -> Path:
    """Return the repository root (directory containing ``sot/STATE.yaml``)."""
    here = Path(__file__).resolve()
    for d in [here.parent, *here.parents]:
        if (d / "sot" / "STATE.yaml").is_file():
            return d
    # phaseC/backend/services/config_service.py -> parents[3] == repo
    return here.parent.parent.parent.parent


def get_phasec_root() -> Path:
    return get_repo_root() / "phaseC"


def list_available_scenarios() -> List[Dict[str, str]]:
    """Return metadata for each allowed scenario (stable order)."""
    return [
        {"scenario_id": sid, **_SCENARIOS[sid]}
        for sid in (
            "visual_analytics_demo_100sat",
            "visual_analytics_demo_1000sat",
        )
    ]


def resolve_scenario_config(scenario_id: str) -> Path:
    if scenario_id not in _SCENARIOS:
        raise ValueError(f"Unknown scenario_id: {scenario_id!r}")
    rel = _SCENARIOS[scenario_id]["config_path"]
    path = get_repo_root() / rel
    if not path.is_file():
        raise ValueError(f"Config file not found for scenario {scenario_id!r}: {path}")
    return path.resolve()


def scenario_prefix_from_id(scenario_id: str) -> str:
    if scenario_id == "visual_analytics_demo_100sat":
        return "C6_100sat"
    if scenario_id == "visual_analytics_demo_1000sat":
        return "C6_1000sat"
    raise ValueError(f"Unknown scenario_id: {scenario_id!r}")


def default_scenario_id() -> str:
    return _DEFAULT_SCENARIO_ID


def is_allowed_scenario(scenario_id: str) -> bool:
    return scenario_id in _SCENARIOS
