"""Controlled pipeline execution."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from phaseC.backend.schemas.api_models import RunRequest, RunResponse
from phaseC.backend.services import config_service, pipeline_service

router = APIRouter(tags=["runs"])


@router.post("/run/visual-demo", response_model=RunResponse)
def run_visual_demo(body: RunRequest) -> RunResponse:
    if not config_service.is_allowed_scenario(body.scenario_id):
        raise HTTPException(
            status_code=400,
            detail=f"Unknown or disallowed scenario_id: {body.scenario_id!r}. "
            "Use GET /scenarios for allowed values.",
        )
    try:
        payload = pipeline_service.run_visual_pipeline(body.scenario_id, body.force)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    except SystemExit as e:
        code = getattr(e, "code", None)
        raise HTTPException(
            status_code=500,
            detail=f"Visual pipeline exited early (code={code!r}). "
            "Install optional dependencies (e.g. xgboost) or check config.",
        ) from None
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e) or "Visual pipeline failed.",
        ) from None

    return RunResponse(
        status=payload["status"],
        scenario_id=payload["scenario_id"],
        message=payload["message"],
        runtime_seconds=payload.get("runtime_seconds"),
        generated_files=payload.get("generated_files") or {},
    )
