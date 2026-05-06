"""Health check endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from phaseC.backend.schemas.api_models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="ai-leo-policy-simulator-api",
        version="2.0-C7",
    )
