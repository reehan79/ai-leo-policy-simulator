"""
Phase C4: AI-ready tabular export from policy decisions (non-operational research dataset).

One row per policy decision: conjunction candidate event × governance regime.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

# --- Feature schema (C4_v1) -------------------------------------------------

IDENTIFIER_COLUMNS = [
    "row_id",
    "scenario_name",
    "dataset_version",
    "regime",
    "event_id",
    "timestamp_utc",
    "step_index",
    "sat_1",
    "sat_2",
    "operator_1",
    "operator_2",
    "responsible_satellite",
    "responsible_operator",
]

TARGET_COLUMN = "unresolved_required_action"

EVENT_GEOMETRY_NUMERIC = [
    "miss_distance_km",
    "relative_velocity_km_s",
    "altitude_mean_km",
    "risk_proxy",
    "distance_threshold_km",
]

POLICY_NUMERIC_CORE = [
    "selected_action_score",
    "success_probability",
    "coordination_load_proxy",
]

BURDEN_NUMERIC = [
    "burden_before_operator",
    "burden_after_operator",
]

SAT_POP_NUMERIC = [
    "sat1_altitude_km",
    "sat2_altitude_km",
    "sat1_size_proxy",
    "sat2_size_proxy",
    "sat1_maneuverability",
    "sat2_maneuverability",
    "sat1_compliance",
    "sat2_compliance",
    "sat1_transparency",
    "sat2_transparency",
    "sat1_fuel_budget_proxy",
    "sat2_fuel_budget_proxy",
    "sat1_mission_priority",
    "sat2_mission_priority",
]

ALLOWED_CATEGORICAL_FEATURES = [
    "scenario_name",
    "regime",
    "operator_1",
    "operator_2",
    "responsible_operator",
    "responsibility_reason",
    "screening_method",
]

GROUPING_COLUMNS = [
    "scenario_name",
    "scenario_regime_group",
    "event_group_id",
    "sat_pair_group_id",
    "time_step_group",
]

AUDIT_COLUMNS = [
    "action_required",
    "action_done",
    "realized_penalty",
    "residual_risk_proxy",
    "mitigation_effectiveness",
]

EXCLUDED_LEAKAGE_COLUMNS = [
    "unresolved_required_action",
    "action_required",
    "action_done",
    "realized_penalty",
    "residual_risk_proxy",
    "mitigation_effectiveness",
    "row_id",
    "event_id",
    "timestamp_utc",
    "responsible_satellite",
    "sat_1",
    "sat_2",
]

POPULATION_ATTR_COLS = [
    "altitude_km",
    "size_proxy",
    "maneuverability",
    "compliance",
    "transparency",
    "fuel_budget_proxy",
    "mission_priority",
]

def define_feature_sets() -> dict[str, Any]:
    """Static schema for C4_v1: targets, features, leakage, grouping, audit."""
    allowed_numeric = (
        EVENT_GEOMETRY_NUMERIC
        + POLICY_NUMERIC_CORE
        + BURDEN_NUMERIC
        + SAT_POP_NUMERIC
    )
    return {
        "target_column": TARGET_COLUMN,
        "allowed_numeric_features": list(allowed_numeric),
        "allowed_categorical_features": list(ALLOWED_CATEGORICAL_FEATURES),
        "excluded_leakage_columns": list(EXCLUDED_LEAKAGE_COLUMNS),
        "identifier_columns": list(IDENTIFIER_COLUMNS),
        "grouping_columns": list(GROUPING_COLUMNS),
        "audit_columns": list(AUDIT_COLUMNS),
    }


def _to_bool_series(s: pd.Series) -> pd.Series:
    if s.dtype == bool:
        return s
    if s.dtype == object:
        return s.map(
            lambda x: bool(x)
            if not isinstance(x, str)
            else x.lower() in ("true", "1", "yes")
        )
    return s.astype(bool)


def enrich_decisions_with_event_and_population_features(
    decisions_df: pd.DataFrame,
    events_df: pd.DataFrame,
    population_df: pd.DataFrame,
    config: Mapping[str, Any],
) -> pd.DataFrame:
    """Merge event geometry extras and per-satellite population attributes."""
    ad = config.get("ai_dataset", {})
    include_geo = bool(ad.get("include_event_geometry", True))
    include_pop = bool(ad.get("include_operator_attributes", True))

    df = decisions_df.copy()

    if include_geo and not events_df.empty and "event_id" in df.columns:
        new_cols = [
            c
            for c in (
                "altitude_mean_km",
                "distance_threshold_km",
                "screening_method",
            )
            if c in events_df.columns and c not in df.columns
        ]
        if new_cols:
            ev_sub = events_df[["event_id"] + new_cols].drop_duplicates(
                subset=["event_id"]
            )
            df = df.merge(ev_sub, on="event_id", how="left")

    if include_pop and not population_df.empty:
        lookup = population_df.set_index("satellite_id")
        for side, prefix in (("sat_1", "sat1_"), ("sat_2", "sat2_")):
            sid = df[side].astype(str)
            for c in POPULATION_ATTR_COLS:
                df[prefix + c] = sid.map(lookup[c])

    return df


def _sat_pair_group(row: pd.Series) -> str:
    a, b = str(row["sat_1"]), str(row["sat_2"])
    if a <= b:
        return f"{a}|{b}"
    return f"{b}|{a}"


def build_ai_dataset(
    decisions_df: pd.DataFrame,
    events_df: pd.DataFrame,
    population_df: pd.DataFrame,
    config: Mapping[str, Any],
) -> tuple[pd.DataFrame, dict[str, Any], dict[str, Any]]:
    """
    Build the AI export frame: enrich, filter regimes, target, ids, grouping.

    Returns (ai_df, schema_info, summary_placeholder_dict).
    summary_placeholder_dict is filled by summarize_ai_dataset in the script.
    """
    ad = dict(config["ai_dataset"])
    scenario_name = str(config["scenario_name"])
    dataset_version = str(ad["dataset_version"])
    include_regimes = list(ad.get("include_regimes", ["R0", "R1", "R2"]))
    notice = str(ad.get("non_operational_notice", ""))

    df = decisions_df.copy()
    df = df[df["regime"].isin(include_regimes)].reset_index(drop=True)

    df = enrich_decisions_with_event_and_population_features(
        df, events_df, population_df, config
    )

    df["row_id"] = (
        df["scenario_name"].astype(str)
        + "|"
        + df["regime"].astype(str)
        + "|"
        + df["event_id"].astype(str)
    )
    df["dataset_version"] = dataset_version

    req = _to_bool_series(df["action_required"])
    done = _to_bool_series(df["action_done"])
    df[TARGET_COLUMN] = (req & ~done).astype(np.int8)

    df["scenario_regime_group"] = (
        df["scenario_name"].astype(str) + "|" + df["regime"].astype(str)
    )
    df["event_group_id"] = (
        df["scenario_name"].astype(str) + "|" + df["event_id"].astype(str)
    )
    df["sat_pair_group_id"] = df.apply(_sat_pair_group, axis=1)
    df["time_step_group"] = (
        df["scenario_name"].astype(str)
        + "|"
        + df["step_index"].astype(str)
    )

    if not ad.get("add_split_group_columns", True):
        df = df.drop(
            columns=[
                c
                for c in (
                    "scenario_regime_group",
                    "event_group_id",
                    "sat_pair_group_id",
                    "time_step_group",
                )
                if c in df.columns
            ],
            errors="ignore",
        )

    # Drop columns not selected by flags (optional feature groups)
    drop_cols: list[str] = []
    if not ad.get("include_event_geometry", True):
        for c in EVENT_GEOMETRY_NUMERIC:
            if c in df.columns:
                drop_cols.append(c)
        if "screening_method" in df.columns:
            drop_cols.append("screening_method")
    if not ad.get("include_policy_features", True):
        for c in POLICY_NUMERIC_CORE:
            if c in df.columns:
                drop_cols.append(c)
    if not ad.get("include_burden_features", True):
        for c in BURDEN_NUMERIC:
            if c in df.columns:
                drop_cols.append(c)
    if not ad.get("include_operator_attributes", True):
        for c in SAT_POP_NUMERIC:
            if c in df.columns:
                drop_cols.append(c)

    df = df.drop(columns=list(dict.fromkeys(drop_cols)), errors="ignore")

    feature_sets = define_feature_sets()
    ordered = _ordered_output_columns(df, feature_sets, ad)

    ai_df = df[[c for c in ordered if c in df.columns]]

    schema_info = {
        "dataset_name": "AI-LEO Policy Simulator Phase C4 AI Dataset",
        "dataset_version": dataset_version,
        "feature_sets": feature_sets,
        "non_operational_notice": notice,
        "scenario_name": scenario_name,
        "generation_command": (
            "python phaseC/scripts/export_ai_dataset.py "
            f"--config phaseC/configs/<your_config>.yaml"
        ),
        "target_definition": (
            "1 when action_required is true and action_done is false; 0 otherwise."
        ),
        "success_probability_note": (
            "success_probability is a simulated policy-output quantity from the "
            "governance model, not an observational or operational metric. "
            "Exclude it for stricter predictive experiments if desired."
        ),
    }
    return ai_df, schema_info, {}


def _ordered_output_columns(
    df: pd.DataFrame,
    feature_sets: Mapping[str, Any],
    ad: Mapping[str, Any],
) -> list[str]:
    """Deterministic column order: ids, grouping, numeric feats, categorical feats, target, audit."""
    ids = [c for c in IDENTIFIER_COLUMNS if c in df.columns]
    group = [c for c in GROUPING_COLUMNS if c in df.columns]

    num_feats = []
    for c in feature_sets["allowed_numeric_features"]:
        if c in df.columns:
            num_feats.append(c)

    cat_feats = []
    for c in feature_sets["allowed_categorical_features"]:
        if c in df.columns:
            cat_feats.append(c)

    rest = [TARGET_COLUMN] if TARGET_COLUMN in df.columns else []

    audit = [c for c in AUDIT_COLUMNS if c in df.columns]

    seen: set[str] = set()
    out: list[str] = []
    for block in (ids, group, num_feats, cat_feats, rest, audit):
        for c in block:
            if c not in seen:
                seen.add(c)
                out.append(c)
    # Any remaining columns not categorized (should be rare)
    for c in df.columns:
        if c not in seen:
            out.append(c)
            seen.add(c)
    return out


def validate_ai_dataset(
    ai_df: pd.DataFrame,
    feature_sets: Mapping[str, Any],
    target_column: str,
) -> None:
    """Raise AssertionError or ValueError if the dataset fails C4 checks."""
    if target_column not in ai_df.columns:
        raise ValueError(f"Missing target column {target_column!r}")

    if len(ai_df) == 0:
        return

    y = ai_df[target_column]
    if not np.all(np.isin(y.dropna().unique(), [0, 1])):
        raise ValueError("Target must be binary 0/1")

    leak = set(feature_sets["excluded_leakage_columns"])
    allowed_num = set(feature_sets["allowed_numeric_features"])
    allowed_cat = set(feature_sets["allowed_categorical_features"])
    for col in leak:
        if col in allowed_num or col in allowed_cat:
            raise ValueError(f"Leakage column {col!r} must not be in allowed features")

    for col in ("scenario_name", "regime", "event_id", "row_id"):
        if col not in ai_df.columns:
            raise ValueError(f"Missing required column {col!r}")
        if ai_df[col].isna().any():
            raise ValueError(f"Column {col!r} has missing values")

    if ai_df["row_id"].duplicated().any():
        raise ValueError("Duplicate row_id values")

    # Required identifiers from spec
    for col in (
        "timestamp_utc",
        "step_index",
        "sat_1",
        "sat_2",
        "operator_1",
        "operator_2",
        "responsible_satellite",
        "responsible_operator",
        "dataset_version",
    ):
        if col not in ai_df.columns:
            raise ValueError(f"Missing required column {col!r}")

    # No all-null numeric features among those present (optional groups may omit cols)
    for c in feature_sets["allowed_numeric_features"]:
        if c not in ai_df.columns:
            continue
        if ai_df[c].notna().sum() == 0:
            raise ValueError(f"Feature column {c!r} is entirely null")


def write_dataset_schema(schema_info: Mapping[str, Any], path: str | Path) -> None:
    """Write human-readable Markdown schema documentation."""
    fs = schema_info["feature_sets"]
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# AI-LEO Policy Simulator Phase C4 AI Dataset",
        "",
        "## 1. Dataset name",
        "",
        schema_info.get("dataset_name", "AI-LEO Policy Simulator Phase C4 AI Dataset"),
        "",
        "## 2. Version",
        "",
        str(schema_info.get("dataset_version", "C4_v1")),
        "",
        "## 3. Purpose",
        "",
        "To support machine-learning research on prioritizing unresolved required "
        "policy actions from SGP4-derived conjunction-screening candidates.",
        "",
        "## 4. Target column",
        "",
        f"`{fs['target_column']}`",
        "",
        "## 5. Target definition",
        "",
        schema_info.get(
            "target_definition",
            "1 when a policy regime marks an action as required and the simulated "
            "action outcome is not completed; 0 otherwise.",
        ),
        "",
        "## 6. Allowed numeric features",
        "",
        *(f"- `{c}`" for c in fs["allowed_numeric_features"]),
        "",
        "### Policy-derived numeric (use with caution)",
        "",
        "- `success_probability`: simulated governance-model output, not an observational "
        "or operational probability. For stricter predictive studies, consider excluding "
        "this column.",
        "",
        "## 7. Allowed categorical features",
        "",
        *(f"- `{c}`" for c in fs["allowed_categorical_features"]),
        "",
        "## 8. Grouping columns",
        "",
        *(f"- `{c}`" for c in fs["grouping_columns"]),
        "",
        "## 9. Audit columns",
        "",
        "Outcome and governance audit fields (present for traceability; not leakage-safe "
        "inputs if training strictly predictive models from pre-action information):",
        "",
        *(f"- `{c}`" for c in fs["audit_columns"]),
        "",
        "## 10. Excluded leakage columns",
        "",
        "These must not be used as input features (identifiers and post-outcome fields):",
        "",
        *(f"- `{c}`" for c in fs["excluded_leakage_columns"]),
        "",
        "## 11. Non-operational scope",
        "",
        schema_info.get(
            "non_operational_notice",
            "Research and education only; not operational SSA or flight safety.",
        ),
        "",
        "## 12. How to regenerate",
        "",
        "```bash",
        schema_info.get(
            "generation_command",
            "python phaseC/scripts/export_ai_dataset.py --config "
            "phaseC/configs/ai_dataset_demo_100sat.yaml",
        ),
        "```",
        "",
        "## 13. Limitations",
        "",
        "- Synthetic satellite population",
        "- SGP4-based research screening only",
        "- Proxy governance metrics",
        "- No operational probability of collision",
        "- No maneuver planning",
        "- No flight safety use",
        "",
    ]
    p.write_text("\n".join(lines), encoding="utf-8")


def summarize_ai_dataset(
    ai_df: pd.DataFrame,
    feature_sets: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, Any]:
    """JSON-serializable summary statistics for the exported dataset."""
    ad = config.get("ai_dataset", {})
    target = str(feature_sets["target_column"])
    y = ai_df[target]
    pos = int((y == 1).sum())
    n = int(len(ai_df))
    rate = float(pos / n) if n else 0.0

    scenario_name = str(config.get("scenario_name", ""))
    pop_note = ad.get("non_operational_notice", "")

    regimes = sorted(ai_df["regime"].dropna().unique().tolist()) if "regime" in ai_df.columns else []

    n_events = int(ai_df["event_id"].nunique()) if "event_id" in ai_df.columns else 0

    sat_cols = {"sat_1", "sat_2"}
    sat_set: set[str] = set()
    for c in sat_cols:
        if c in ai_df.columns:
            sat_set.update(ai_df[c].astype(str).unique().tolist())
    n_satellites = len(sat_set)

    op_cols = {"operator_1", "operator_2", "responsible_operator"}
    op_set: set[str] = set()
    for c in op_cols:
        if c in ai_df.columns:
            op_set.update(ai_df[c].dropna().astype(str).unique().tolist())
    n_operators = len(op_set)

    num_allowed = sum(
        1 for c in feature_sets["allowed_numeric_features"] if c in ai_df.columns
    )
    cat_allowed = sum(
        1 for c in feature_sets["allowed_categorical_features"] if c in ai_df.columns
    )

    return {
        "scenario_name": scenario_name,
        "dataset_version": str(ad.get("dataset_version", "C4_v1")),
        "n_rows": n,
        "target_column": target,
        "target_positive_count": pos,
        "target_positive_rate": rate,
        "regimes_present": regimes,
        "n_events": n_events,
        "n_satellites": n_satellites,
        "n_operators": n_operators,
        "allowed_numeric_feature_count": num_allowed,
        "allowed_categorical_feature_count": cat_allowed,
        "leakage_columns_excluded": list(feature_sets["excluded_leakage_columns"]),
        "grouping_columns": list(feature_sets["grouping_columns"]),
        "non_operational_notice": str(pop_note),
    }


def json_safe_summary(summary: Mapping[str, Any]) -> dict[str, Any]:
    """Ensure all values are JSON-serializable."""
    return json.loads(json.dumps(summary, default=str))
