"""Pydantic models for the Phase C7 REST API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

NON_OPERATIONAL_NOTICE = (
    "AI-LEO Policy Simulator outputs are research-grade simulations for policy "
    "analysis and education only. They are not operational SSA, collision warnings, "
    "maneuver commands, or flight-safety recommendations."
)


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    non_operational_notice: str = Field(default=NON_OPERATIONAL_NOTICE)


class ScenarioInfo(BaseModel):
    scenario_id: str
    config_path: str
    description: str
    recommended_for: str


class ScenarioListResponse(BaseModel):
    scenarios: List[ScenarioInfo]
    default_scenario: str
    non_operational_notice: str = Field(default=NON_OPERATIONAL_NOTICE)


class RunRequest(BaseModel):
    scenario_id: str = "visual_analytics_demo_100sat"
    force: bool = False


class RunResponse(BaseModel):
    status: str
    scenario_id: str
    message: str
    runtime_seconds: Optional[float] = None
    generated_files: Dict[str, str] = Field(default_factory=dict)
    non_operational_notice: str = Field(default=NON_OPERATIONAL_NOTICE)


class ResultResponse(BaseModel):
    scenario_id: str
    result_type: str
    data: Any
    source_file: Optional[str] = None
    non_operational_notice: str = Field(default=NON_OPERATIONAL_NOTICE)


class FigureInfo(BaseModel):
    figure_id: str
    filename: str
    relative_path: str
    exists: bool


class FigureManifestResponse(BaseModel):
    scenario_id: str
    figures: List[FigureInfo]
    non_operational_notice: str = Field(default=NON_OPERATIONAL_NOTICE)
