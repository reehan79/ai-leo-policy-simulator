"""Phase C6: lightweight JSON exports for a future dashboard/API (non-operational)."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

from ai_model_metrics import select_best_model


def _pick_triage_predictions(
    predictions_sample_df: pd.DataFrame,
    scores_df: pd.DataFrame | None,
    best_model_summary: Mapping[str, Any] | None,
    primary_metric: str,
) -> pd.DataFrame:
    if predictions_sample_df is None or predictions_sample_df.empty:
        return pd.DataFrame()

    bo = None
    if best_model_summary:
        bo = best_model_summary.get("best_overall")
    if bo and "experiment" in bo and "model" in bo:
        sub = predictions_sample_df[
            (predictions_sample_df["experiment"].astype(str) == str(bo["experiment"]))
            & (predictions_sample_df["model"].astype(str) == str(bo["model"]))
        ]
        if not sub.empty:
            return sub

    if scores_df is not None and not scores_df.empty and "fit_ok" in scores_df.columns:
        valid = scores_df[scores_df["fit_ok"] == True].copy()  # noqa: E712
        if not valid.empty and primary_metric in valid.columns:
            sel = select_best_model(valid, primary_metric=primary_metric)
            bo2 = sel.get("best_overall")
            if bo2:
                sub = predictions_sample_df[
                    (predictions_sample_df["experiment"].astype(str) == str(bo2["experiment"]))
                    & (predictions_sample_df["model"].astype(str) == str(bo2["model"]))
                ]
                if not sub.empty:
                    return sub

    non_dummy = predictions_sample_df[
        ~predictions_sample_df["model"].astype(str).str.contains("Dummy", case=False, na=False)
    ]
    if not non_dummy.empty:
        return non_dummy

    return predictions_sample_df


def _native(v: Any) -> Any:
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        x = float(v)
        if math.isnan(x) or math.isinf(x):
            return None
        return x
    if isinstance(v, (np.bool_,)):
        return bool(v)
    if isinstance(v, bytes):
        return v.decode("utf-8", errors="replace")
    if hasattr(pd, "Timestamp") and isinstance(v, pd.Timestamp):
        if pd.isna(v):
            return None
        return v.isoformat()
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return None
        return v
    return v


def json_safe_records(df: pd.DataFrame | None, max_rows: int | None = None) -> list[dict[str, Any]]:
    if df is None or df.empty:
        return []
    out_df = df.copy()
    if max_rows is not None and len(out_df) > max_rows:
        out_df = out_df.head(int(max_rows))
    records: list[dict[str, Any]] = []
    for _, row in out_df.iterrows():
        rec: dict[str, Any] = {}
        for c in out_df.columns:
            val = row[c]
            if isinstance(val, pd.Series):
                val = val.iloc[0]
            if pd.isna(val):
                rec[str(c)] = None
                continue
            if hasattr(val, "isoformat") and not isinstance(val, (str, bytes)):
                try:
                    rec[str(c)] = val.isoformat()  # type: ignore[union-attr]
                except (AttributeError, ValueError):
                    rec[str(c)] = str(val)
                continue
            rec[str(c)] = _native(val)
        records.append(rec)
    return records


def _json_safe_value(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _json_safe_value(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_safe_value(x) for x in obj]
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return _json_safe_value(float(obj))
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    return obj


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(_json_safe_value(obj), f, indent=2, ensure_ascii=False)
        f.write("\n")


def build_scenario_summary(
    *,
    scenario_name: str,
    config: Mapping[str, Any],
    n_satellites: int,
    n_candidate_events: int,
    n_policy_decisions: int,
    n_ai_dataset_rows: int,
    target_positive_rate: float | None,
    best_model_summary: Mapping[str, Any] | None,
    scores_df: pd.DataFrame | None,
    non_operational_notice: str,
) -> dict[str, Any]:
    policy = config.get("policy") or {}
    at = config.get("ai_training") or {}
    regimes = list(policy.get("regimes", []))
    models = list(at.get("models", []))

    best_strict = None
    best_overall = None
    if best_model_summary:
        bs = best_model_summary.get("best_strict")
        bo = best_model_summary.get("best_overall")
        if bs:
            best_strict = {"experiment": bs.get("experiment"), "model": bs.get("model")}
        if bo:
            best_overall = {"experiment": bo.get("experiment"), "model": bo.get("model")}
    if best_overall is None and scores_df is not None and not scores_df.empty:
        valid = scores_df[scores_df["fit_ok"] == True].copy() if "fit_ok" in scores_df.columns else scores_df  # noqa: E712
        if not valid.empty:
            sel = select_best_model(valid, primary_metric=str(at.get("primary_metric", "f1")))
            bo2 = sel.get("best_overall")
            bs2 = sel.get("best_strict")
            if bo2:
                best_overall = {"experiment": bo2.get("experiment"), "model": bo2.get("model")}
            if bs2:
                best_strict = {"experiment": bs2.get("experiment"), "model": bs2.get("model")}

    tpr = None
    if target_positive_rate is not None:
        tpr = float(target_positive_rate)
        if math.isnan(tpr):
            tpr = None

    return {
        "scenario_name": scenario_name,
        "n_satellites": int(n_satellites),
        "n_candidate_events": int(n_candidate_events),
        "n_policy_decisions": int(n_policy_decisions),
        "n_ai_dataset_rows": int(n_ai_dataset_rows),
        "target_positive_rate": tpr,
        "regimes": regimes,
        "models": models,
        "best_strict_model": best_strict,
        "best_overall_model": best_overall,
        "non_operational_notice": non_operational_notice,
    }


def build_dashboard_manifest(
    *,
    scenario_name: str,
    repo_root: Path,
    figure_paths: Mapping[str, Path],
    data_export_paths: Mapping[str, Path],
    manifest_path: Path,
    non_operational_notice: str,
) -> dict[str, Any]:
    root = repo_root.resolve()

    def rel(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(root))
        except ValueError:
            return str(p)

    figures = {str(k): rel(Path(p)) for k, p in figure_paths.items()}
    data_exports = {str(k): rel(Path(p)) for k, p in data_export_paths.items()}
    files = {"manifest_json": rel(manifest_path)}

    return {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scenario_name": scenario_name,
        "files": files,
        "figures": figures,
        "data_exports": data_exports,
        "non_operational_notice": non_operational_notice,
        "recommended_frontend_pages": [
            "Dashboard",
            "Orbit Viewer",
            "Conjunction Candidates",
            "Policy Comparison",
            "AI Triage",
            "Evidence Pack",
        ],
    }


def export_dashboard_jsons(
    *,
    repo_root: Path,
    config: Mapping[str, Any],
    output_cfg: Mapping[str, Any],
    visual_cfg: Mapping[str, Any],
    population_df: pd.DataFrame,
    states_df: pd.DataFrame,
    events_df: pd.DataFrame,
    decisions_df: pd.DataFrame,
    regime_df: pd.DataFrame,
    operator_df: pd.DataFrame,
    scores_df: pd.DataFrame,
    predictions_df: pd.DataFrame,
    ai_summary: Mapping[str, Any],
    best_model_summary: Mapping[str, Any] | None,
    figure_paths: Mapping[str, Path],
) -> dict[str, Path]:
    """Write dashboard JSON artifacts and manifest; returns paths keyed by logical name."""
    limits = visual_cfg.get("dashboard_sample_limit") or {}
    notice = str(visual_cfg.get("non_operational_notice", ""))

    dash_dir = Path(output_cfg["dashboard_export_dir"])
    if not dash_dir.is_absolute():
        dash_dir = repo_root / dash_dir
    dash_dir.mkdir(parents=True, exist_ok=True)

    scenario_name = str(config["scenario_name"])
    at = config.get("ai_training") or {}
    primary_metric = str(at.get("primary_metric", "f1"))

    # Orbit sample: merge operator from population
    orbit_cols = ["satellite_id", "timestamp_utc", "x_km", "y_km", "z_km", "altitude_km"]
    odf = states_df.copy() if states_df is not None else pd.DataFrame()
    if not odf.empty and "operator" not in odf.columns and population_df is not None:
        if "satellite_id" in odf.columns and "satellite_id" in population_df.columns:
            pop_op = population_df[["satellite_id", "operator"]].drop_duplicates(subset=["satellite_id"])
            odf = odf.merge(pop_op, on="satellite_id", how="left")
    orbit_use = odf[[c for c in orbit_cols + ["operator"] if c in odf.columns]]
    orbit_path = dash_dir / str(output_cfg["orbit_sample_json"])
    _write_json(
        orbit_path,
        {"records": json_safe_records(orbit_use, max_rows=limits.get("orbit_points"))},
    )

    conj_path = dash_dir / str(output_cfg["conjunction_events_json"])
    _write_json(
        conj_path,
        {"records": json_safe_records(events_df, max_rows=limits.get("conjunction_events"))},
    )

    policy_path = dash_dir / str(output_cfg["policy_summary_json"])
    _write_json(
        policy_path,
        {"records": json_safe_records(regime_df)},
    )

    burden_path = dash_dir / str(output_cfg["operator_burden_json"])
    _write_json(
        burden_path,
        {"records": json_safe_records(operator_df)},
    )

    tri_sub = _pick_triage_predictions(predictions_df, scores_df, best_model_summary, primary_metric)
    tri_sorted = tri_sub.copy() if not tri_sub.empty else tri_sub
    if not tri_sorted.empty and "y_proba" in tri_sorted.columns:
        tri_sorted["_p"] = pd.to_numeric(tri_sorted["y_proba"], errors="coerce")
        tri_sorted = tri_sorted.dropna(subset=["_p"]).sort_values("_p", ascending=False)
        tri_sorted = tri_sorted.drop(columns=["_p"], errors="ignore")
    tri_path = dash_dir / str(output_cfg["ai_triage_json"])
    _write_json(
        tri_path,
        {
            "records": json_safe_records(
                tri_sorted,
                max_rows=limits.get("ai_predictions"),
            )
        },
    )

    n_ai_rows = int(ai_summary.get("n_rows", 0)) if isinstance(ai_summary, dict) else 0
    tpr = ai_summary.get("target_positive_rate") if isinstance(ai_summary, dict) else None

    summary = build_scenario_summary(
        scenario_name=scenario_name,
        config=config,
        n_satellites=len(population_df) if population_df is not None else 0,
        n_candidate_events=len(events_df) if events_df is not None else 0,
        n_policy_decisions=len(decisions_df) if decisions_df is not None else 0,
        n_ai_dataset_rows=n_ai_rows,
        target_positive_rate=float(tpr) if tpr is not None else None,
        best_model_summary=best_model_summary,
        scores_df=scores_df,
        non_operational_notice=notice,
    )
    scen_path = dash_dir / str(output_cfg["scenario_summary_json"])
    _write_json(scen_path, summary)

    data_export_paths: dict[str, Path] = {
        "scenario_summary_json": scen_path,
        "orbit_sample_json": orbit_path,
        "conjunction_events_json": conj_path,
        "policy_summary_json": policy_path,
        "operator_burden_json": burden_path,
        "ai_triage_json": tri_path,
    }
    manifest_path = dash_dir / str(output_cfg["manifest_json"])
    manifest = build_dashboard_manifest(
        scenario_name=scenario_name,
        repo_root=repo_root,
        figure_paths=figure_paths,
        data_export_paths=data_export_paths,
        manifest_path=manifest_path,
        non_operational_notice=notice,
    )
    _write_json(manifest_path, manifest)

    paths_written: dict[str, Path] = {**data_export_paths, "manifest_json": manifest_path}
    return paths_written
