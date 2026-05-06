"""Dashboard JSON and figure metadata (read-only)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from phaseC.backend.schemas.api_models import (
    FigureInfo,
    FigureManifestResponse,
    ResultResponse,
)
from phaseC.backend.services import config_service, results_service

router = APIRouter(tags=["results"])


def _require_scenario(scenario_id: str) -> None:
    if not config_service.is_allowed_scenario(scenario_id):
        raise HTTPException(
            status_code=400,
            detail=f"Unknown scenario_id: {scenario_id!r}. Use GET /scenarios.",
        )


def _json_endpoint(result_type: str):
    def handler(scenario_id: str) -> ResultResponse:
        _require_scenario(scenario_id)
        if not results_service.result_exists(scenario_id, result_type):
            cfg = next(
                (
                    s["config_path"]
                    for s in config_service.list_available_scenarios()
                    if s["scenario_id"] == scenario_id
                ),
                "phaseC/configs/<scenario>.yaml",
            )
            raise HTTPException(
                status_code=404,
                detail=results_service.build_missing_result_message(
                    scenario_id, result_type, config_rel=cfg
                ),
            )
        data, rel = results_service.read_json_result(scenario_id, result_type)
        return ResultResponse(
            scenario_id=scenario_id,
            result_type=result_type,
            data=data,
            source_file=rel,
        )

    return handler


@router.get(
    "/results/{scenario_id}/scenario-summary",
    response_model=ResultResponse,
)
def get_scenario_summary(scenario_id: str) -> ResultResponse:
    return _json_endpoint("scenario-summary")(scenario_id)


@router.get("/results/{scenario_id}/orbit-sample", response_model=ResultResponse)
def get_orbit_sample(scenario_id: str) -> ResultResponse:
    return _json_endpoint("orbit-sample")(scenario_id)


@router.get(
    "/results/{scenario_id}/conjunction-events",
    response_model=ResultResponse,
)
def get_conjunction_events(scenario_id: str) -> ResultResponse:
    return _json_endpoint("conjunction-events")(scenario_id)


@router.get(
    "/results/{scenario_id}/policy-summary",
    response_model=ResultResponse,
)
def get_policy_summary(scenario_id: str) -> ResultResponse:
    return _json_endpoint("policy-summary")(scenario_id)


@router.get(
    "/results/{scenario_id}/operator-burden",
    response_model=ResultResponse,
)
def get_operator_burden(scenario_id: str) -> ResultResponse:
    return _json_endpoint("operator-burden")(scenario_id)


@router.get("/results/{scenario_id}/ai-triage", response_model=ResultResponse)
def get_ai_triage(scenario_id: str) -> ResultResponse:
    return _json_endpoint("ai-triage")(scenario_id)


@router.get(
    "/results/{scenario_id}/dashboard-manifest",
    response_model=ResultResponse,
)
def get_dashboard_manifest(scenario_id: str) -> ResultResponse:
    return _json_endpoint("dashboard-manifest")(scenario_id)


@router.get("/results/{scenario_id}/figures", response_model=FigureManifestResponse)
def get_figures(scenario_id: str) -> FigureManifestResponse:
    _require_scenario(scenario_id)
    rows = results_service.list_figure_files(scenario_id)
    figures = [FigureInfo(**row) for row in rows]
    return FigureManifestResponse(scenario_id=scenario_id, figures=figures)
