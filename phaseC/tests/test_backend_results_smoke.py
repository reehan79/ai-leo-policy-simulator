"""Smoke tests for Phase C7 results routes (no full visual pipeline)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from phaseC.backend.main import app
from phaseC.backend.services import results_service

client = TestClient(app)


def test_dashboard_manifest_200_or_404_with_guidance():
    scenario = "visual_analytics_demo_100sat"
    r = client.get(f"/results/{scenario}/dashboard-manifest")
    if results_service.result_exists(scenario, "dashboard-manifest"):
        assert r.status_code == 200
        body = r.json()
        assert body["scenario_id"] == scenario
        assert body["result_type"] == "dashboard-manifest"
        assert "data" in body
    else:
        assert r.status_code == 404
        detail = r.json().get("detail", "")
        assert "POST /run/visual-demo" in detail or "make_visual_analytics.py" in detail


def test_bad_scenario_dashboard_manifest_returns_400():
    r = client.get("/results/bad_scenario/dashboard-manifest")
    assert r.status_code == 400
    assert "bad_scenario" in r.json().get("detail", "").lower() or "unknown" in r.json().get(
        "detail", ""
    ).lower()


def test_figures_returns_200_with_six_metadata_rows():
    r = client.get("/results/visual_analytics_demo_100sat/figures")
    assert r.status_code == 200
    data = r.json()
    assert data["scenario_id"] == "visual_analytics_demo_100sat"
    figs = data["figures"]
    assert len(figs) == 6
    expected_ids = {
        "orbit_projection",
        "conjunction_network",
        "policy_regime_comparison",
        "operator_burden_heatmap",
        "ai_model_performance",
        "ai_triage_priority",
    }
    got = {f["figure_id"] for f in figs}
    assert got == expected_ids
    for f in figs:
        assert "exists" in f
        assert isinstance(f["exists"], bool)
        assert f["filename"].endswith(".pdf")
