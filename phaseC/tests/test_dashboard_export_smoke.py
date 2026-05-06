"""Smoke tests for Phase C6 dashboard_export (no full pipeline)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from dashboard_export import export_dashboard_jsons, json_safe_records


def test_json_safe_records_nan():
    df = pd.DataFrame({"a": [1.0, np.nan], "b": ["x", "y"]})
    recs = json_safe_records(df)
    assert recs[1]["a"] is None
    assert recs[0]["a"] == 1.0


def test_export_dashboard_jsons_smoke(tmp_path):
    repo = tmp_path
    out_cfg = {
        "output_dir": str(tmp_path / "results"),
        "dashboard_export_dir": str(tmp_path / "dash"),
        "orbit_sample_json": "orbit.json",
        "conjunction_events_json": "conj.json",
        "policy_summary_json": "policy.json",
        "operator_burden_json": "burden.json",
        "ai_triage_json": "triage.json",
        "scenario_summary_json": "scenario.json",
        "manifest_json": "manifest.json",
    }
    fig_dir = tmp_path / "figs"
    fig_dir.mkdir()
    fig_paths = {
        "orbit_projection_figure": fig_dir / "o.pdf",
        "conjunction_network_figure": fig_dir / "c.pdf",
        "policy_regime_comparison_figure": fig_dir / "p.pdf",
        "operator_burden_heatmap_figure": fig_dir / "h.pdf",
        "ai_model_performance_figure": fig_dir / "m.pdf",
        "ai_triage_priority_figure": fig_dir / "t.pdf",
    }
    for p in fig_paths.values():
        p.write_bytes(b"%PDF-1.4 fake")

    va = {
        "non_operational_notice": "Test notice: not operational.",
        "dashboard_sample_limit": {
            "orbit_points": 100,
            "conjunction_events": 50,
            "ai_predictions": 50,
        },
    }
    config = {
        "scenario_name": "smoke_va",
        "policy": {"regimes": ["R0", "R1"]},
        "ai_training": {
            "models": ["LogisticRegression"],
            "primary_metric": "f1",
        },
    }
    pop = pd.DataFrame({"satellite_id": ["S1"], "operator": ["OP_A"]})
    states = pd.DataFrame(
        {
            "satellite_id": ["S1"],
            "timestamp_utc": ["2026-01-01T00:00:00Z"],
            "x_km": [1.0],
            "y_km": [2.0],
            "z_km": [3.0],
            "altitude_km": [400.0],
        }
    )
    events = pd.DataFrame(
        {
            "event_id": ["e1"],
            "operator_1": ["OP_A"],
            "operator_2": ["OP_B"],
            "miss_distance_km": [10.0],
        }
    )
    decisions = pd.DataFrame({"row": [1]})
    regime = pd.DataFrame({"regime": ["R0"], "n_events": [1]})
    operator = pd.DataFrame(
        {
            "operator": ["OP_A"],
            "regime": ["R0"],
            "assigned_required_actions": [1],
        }
    )
    scores = pd.DataFrame(
        {
            "experiment": ["strict_pre_event"],
            "model": ["LogisticRegression"],
            "fit_ok": [True],
            "f1": [0.5],
            "auprc": [0.4],
        }
    )
    preds = pd.DataFrame(
        {
            "experiment": ["strict_pre_event"],
            "model": ["LogisticRegression"],
            "y_true": [0],
            "y_proba": [0.9],
            "y_pred": [1],
            "threshold": [0.5],
            "event_id": ["e1"],
        }
    )
    ai_summary = {"n_rows": 5, "target_positive_rate": 0.1}

    paths = export_dashboard_jsons(
        repo_root=repo,
        config=config,
        output_cfg=out_cfg,
        visual_cfg=va,
        population_df=pop,
        states_df=states,
        events_df=events,
        decisions_df=decisions,
        regime_df=regime,
        operator_df=operator,
        scores_df=scores,
        predictions_df=preds,
        ai_summary=ai_summary,
        best_model_summary={
            "best_overall": {"experiment": "strict_pre_event", "model": "LogisticRegression", "f1": 0.5},
            "best_strict": {"experiment": "strict_pre_event", "model": "LogisticRegression", "f1": 0.5},
        },
        figure_paths=fig_paths,
    )

    manifest_path = paths["manifest_json"]
    assert manifest_path.is_file()
    man = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert man["non_operational_notice"] == va["non_operational_notice"]
    assert "recommended_frontend_pages" in man

    scen_path = paths["scenario_summary_json"]
    scen = json.loads(scen_path.read_text(encoding="utf-8"))
    assert scen["non_operational_notice"] == va["non_operational_notice"]
    assert scen["scenario_name"] == "smoke_va"
