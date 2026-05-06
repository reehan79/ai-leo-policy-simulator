"""Aggregate metrics for policy-regime decisions (non-operational governance proxies)."""

from __future__ import annotations

from typing import Any, Mapping, Optional

import numpy as np
import pandas as pd

NON_OPERATIONAL_POLICY_NOTICE = (
    "Policy decisions and metrics are research-grade governance simulation outputs "
    "derived from SGP4-based screening candidates. They are not operational maneuver "
    "commands, certified collision-avoidance actions, or flight-safety recommendations."
)


def _all_operators(
    decisions_df: pd.DataFrame, population_df: Optional[pd.DataFrame]
) -> list[str]:
    from_events = set()
    if not decisions_df.empty:
        from_events.update(decisions_df["operator_1"].astype(str).unique())
        from_events.update(decisions_df["operator_2"].astype(str).unique())
        from_events.update(decisions_df["responsible_operator"].astype(str).unique())
    from_pop: set[str] = set()
    if population_df is not None and not population_df.empty and "operator" in population_df.columns:
        from_pop.update(population_df["operator"].astype(str).unique())
    ops = sorted(from_events | from_pop)
    return ops


def summarize_policy_regimes(
    decisions_df: pd.DataFrame,
    population_df: Optional[pd.DataFrame] = None,
    config: Optional[Mapping[str, Any]] = None,
) -> pd.DataFrame:
    _ = config
    if decisions_df.empty:
        return pd.DataFrame(
            columns=[
                "scenario_name",
                "regime",
                "n_events",
                "n_required_actions",
                "n_completed_actions",
                "n_unresolved_actions",
                "unresolved_action_rate",
                "mean_risk_proxy",
                "mean_residual_risk_proxy",
                "total_residual_risk_proxy",
                "mean_mitigation_effectiveness",
                "total_coordination_load_proxy",
                "mean_coordination_load_proxy",
                "total_penalty",
                "burden_share_top1",
                "burden_mismatch_index",
            ]
        )

    grp_keys = ["scenario_name", "regime"]
    rows: list[dict[str, Any]] = []

    for key, sub in decisions_df.groupby(grp_keys, sort=True):
        scenario_name, regime = key
        n_events = len(sub)
        req = sub["action_required"].astype(bool)
        n_required = int(req.sum())
        done = req & sub["action_done"].astype(bool)
        n_completed = int(done.sum())
        unresolved = sub["unresolved_required_action"].astype(bool)
        n_unresolved = int(unresolved.sum())
        rate = float(n_unresolved / n_required) if n_required > 0 else 0.0

        mean_risk = float(sub["risk_proxy"].mean())
        mean_resid = float(sub["residual_risk_proxy"].mean())
        total_resid = float(sub["residual_risk_proxy"].sum())
        mean_mitig = float(sub["mitigation_effectiveness"].mean())
        coord = sub["coordination_load_proxy"].astype(float)
        total_coord = float(coord.sum())
        mean_coord = float(coord.mean()) if n_events > 0 else 0.0
        total_pen = float(sub["realized_penalty"].sum())

        burden_top1 = 0.0
        mismatch = 0.0
        if n_required > 0:
            ops = _all_operators(sub, population_df)
            exposure: dict[str, int] = {op: 0 for op in ops}
            burden_count: dict[str, int] = {op: 0 for op in ops}
            for _, r in sub.iterrows():
                o1, o2 = str(r["operator_1"]), str(r["operator_2"])
                exposure[o1] = exposure.get(o1, 0) + 1
                exposure[o2] = exposure.get(o2, 0) + 1
            for _, r in sub.loc[req].iterrows():
                ro = str(r["responsible_operator"])
                burden_count[ro] = burden_count.get(ro, 0) + 1

            denom_exp = 2 * n_events
            burden_shares: list[float] = []
            exposure_shares: list[float] = []
            for op in ops:
                b_share = burden_count.get(op, 0) / n_required
                e_share = exposure.get(op, 0) / denom_exp if denom_exp > 0 else 0.0
                burden_shares.append(b_share)
                exposure_shares.append(e_share)
            burden_top1 = float(max(burden_shares)) if burden_shares else 0.0
            mismatch = float(
                sum(abs(b - e) for b, e in zip(burden_shares, exposure_shares)) / 2.0
            )

        rows.append(
            {
                "scenario_name": scenario_name,
                "regime": regime,
                "n_events": n_events,
                "n_required_actions": n_required,
                "n_completed_actions": n_completed,
                "n_unresolved_actions": n_unresolved,
                "unresolved_action_rate": rate,
                "mean_risk_proxy": mean_risk,
                "mean_residual_risk_proxy": mean_resid,
                "total_residual_risk_proxy": total_resid,
                "mean_mitigation_effectiveness": mean_mitig,
                "total_coordination_load_proxy": total_coord,
                "mean_coordination_load_proxy": mean_coord,
                "total_penalty": total_pen,
                "burden_share_top1": burden_top1,
                "burden_mismatch_index": mismatch,
            }
        )

    return pd.DataFrame(rows)


def summarize_operator_burden(decisions_df: pd.DataFrame) -> pd.DataFrame:
    if decisions_df.empty:
        return pd.DataFrame(
            columns=[
                "scenario_name",
                "regime",
                "operator",
                "event_exposure_count",
                "assigned_required_actions",
                "completed_actions",
                "unresolved_actions",
                "burden_share",
                "event_exposure_share",
                "penalty_total",
            ]
        )

    rows: list[dict[str, Any]] = []
    for (scenario_name, regime), sub in decisions_df.groupby(
        ["scenario_name", "regime"], sort=True
    ):
        n_events = len(sub)
        req_mask = sub["action_required"].astype(bool)
        n_required = int(req_mask.sum())
        ops = _all_operators(sub, None)

        exposure: dict[str, int] = {op: 0 for op in ops}
        for _, r in sub.iterrows():
            o1, o2 = str(r["operator_1"]), str(r["operator_2"])
            exposure[o1] = exposure.get(o1, 0) + 1
            exposure[o2] = exposure.get(o2, 0) + 1

        assigned: dict[str, int] = {op: 0 for op in ops}
        completed: dict[str, int] = {op: 0 for op in ops}
        unresolved: dict[str, int] = {op: 0 for op in ops}
        penalty: dict[str, float] = {op: 0.0 for op in ops}

        sub_req = sub.loc[req_mask]
        for _, r in sub_req.iterrows():
            ro = str(r["responsible_operator"])
            assigned[ro] = assigned.get(ro, 0) + 1
            if r["action_done"]:
                completed[ro] = completed.get(ro, 0) + 1
            else:
                unresolved[ro] = unresolved.get(ro, 0) + 1
            penalty[ro] = penalty.get(ro, 0.0) + float(r["realized_penalty"])

        denom_exp = 2 * n_events
        for op in ops:
            ec = exposure.get(op, 0)
            ar = assigned.get(op, 0)
            e_share = ec / denom_exp if denom_exp > 0 else 0.0
            b_share = ar / n_required if n_required > 0 else 0.0
            rows.append(
                {
                    "scenario_name": scenario_name,
                    "regime": regime,
                    "operator": op,
                    "event_exposure_count": ec,
                    "assigned_required_actions": ar,
                    "completed_actions": completed.get(op, 0),
                    "unresolved_actions": unresolved.get(op, 0),
                    "burden_share": b_share,
                    "event_exposure_share": e_share,
                    "penalty_total": penalty.get(op, 0.0),
                }
            )

    return pd.DataFrame(rows)


def summarize_policy_pipeline(
    scenario_name: str,
    n_satellites: int,
    n_candidate_events: int,
    regimes: list[str],
    output_files: Mapping[str, str],
    runtime_seconds: float,
    regime_summary: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "scenario_name": scenario_name,
        "n_satellites": int(n_satellites),
        "n_candidate_events": int(n_candidate_events),
        "regimes": list(regimes),
        "non_operational_notice": NON_OPERATIONAL_POLICY_NOTICE,
        "output_files": dict(output_files),
        "runtime_seconds": float(runtime_seconds),
    }
    if regime_summary is not None:
        out["regime_summary"] = regime_summary
    return out


def regime_summary_records(regime_df: pd.DataFrame) -> list[dict[str, Any]]:
    if regime_df.empty:
        return []
    return [
        {k: _json_scalar(v) for k, v in row.items()}
        for row in regime_df.to_dict(orient="records")
    ]


def _json_scalar(v: Any) -> Any:
    if v is None or isinstance(v, (str, bool)):
        return v
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, float):
        if np.isnan(v):
            return None
        return float(v)
    return v
