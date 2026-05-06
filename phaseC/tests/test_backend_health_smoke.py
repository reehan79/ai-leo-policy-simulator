"""Smoke tests for Phase C7 FastAPI health and scenarios (no pipeline)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from phaseC.backend.main import app
from phaseC.backend.schemas.api_models import NON_OPERATIONAL_NOTICE

client = TestClient(app)


def test_health_returns_200_with_notice():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data.get("status") == "ok"
    assert data.get("non_operational_notice") == NON_OPERATIONAL_NOTICE


def test_scenarios_includes_default_100sat():
    r = client.get("/scenarios")
    assert r.status_code == 200
    data = r.json()
    ids = {s["scenario_id"] for s in data["scenarios"]}
    assert "visual_analytics_demo_100sat" in ids
    assert data.get("default_scenario") == "visual_analytics_demo_100sat"
