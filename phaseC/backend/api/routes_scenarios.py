"""Scenario listing."""

from __future__ import annotations

from fastapi import APIRouter

from phaseC.backend.schemas.api_models import ScenarioInfo, ScenarioListResponse
from phaseC.backend.services import config_service

router = APIRouter(tags=["scenarios"])


@router.get("/scenarios", response_model=ScenarioListResponse)
def list_scenarios() -> ScenarioListResponse:
    rows = config_service.list_available_scenarios()
    scenarios = [ScenarioInfo(**row) for row in rows]
    return ScenarioListResponse(
        scenarios=scenarios,
        default_scenario=config_service.default_scenario_id(),
    )
