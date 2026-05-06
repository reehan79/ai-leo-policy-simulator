"""
Governance policy regimes applied to conjunction-screening candidate events (non-operational).

Proxy metrics only — not operational maneuver commands or collision predictions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Mapping, MutableMapping

import numpy as np
import pandas as pd

Regime = Literal["R0", "R1", "R2"]

DECISION_COLUMNS = [
    "scenario_name",
    "regime",
    "event_id",
    "timestamp_utc",
    "step_index",
    "sat_1",
    "sat_2",
    "operator_1",
    "operator_2",
    "miss_distance_km",
    "relative_velocity_km_s",
    "risk_proxy",
    "action_required",
    "responsible_satellite",
    "responsible_operator",
    "responsibility_reason",
    "selected_action_score",
    "success_probability",
    "action_done",
    "unresolved_required_action",
    "realized_penalty",
    "residual_risk_proxy",
    "mitigation_effectiveness",
    "coordination_load_proxy",
    "burden_before_operator",
    "burden_after_operator",
]


def _regime_index(regime: str) -> int:
    order = {"R0": 0, "R1": 1, "R2": 2}
    if regime not in order:
        raise ValueError(f"Unknown regime {regime!r}; expected R0, R1, or R2")
    return order[regime]


@dataclass
class OperatorBurdenState:
    """Running counts and cumulative burden (sum of risk_proxy for assigned required actions)."""

    assigned_required: int = 0
    completed: int = 0
    unresolved: int = 0
    cumulative_burden_score: float = 0.0


@dataclass
class BurdenTracker:
    """Per-regime mutable state while processing events in order."""

    operators: MutableMapping[str, OperatorBurdenState] = field(default_factory=dict)

    def state(self, op: str) -> OperatorBurdenState:
        if op not in self.operators:
            self.operators[op] = OperatorBurdenState()
        return self.operators[op]

    def total_assigned(self) -> int:
        return sum(s.assigned_required for s in self.operators.values())

    def cumulative_for(self, op: str) -> float:
        return self.state(op).cumulative_burden_score

    def record_required_assignment(
        self, operator: str, risk_proxy: float, action_done: bool
    ) -> None:
        st = self.state(operator)
        st.assigned_required += 1
        st.cumulative_burden_score += float(risk_proxy)
        if action_done:
            st.completed += 1
        else:
            st.unresolved += 1


def build_population_lookup(population_df: pd.DataFrame) -> dict[str, pd.Series]:
    return {str(r["satellite_id"]): r for _, r in population_df.iterrows()}


def compute_satellite_action_score(
    event_row: pd.Series,
    side: Literal["1", "2"],
    policy_config: Mapping[str, Any],
    population_lookup: Mapping[str, pd.Series] | None = None,
) -> float:
    sat_col = "sat_1" if side == "1" else "sat_2"
    sid = str(event_row[sat_col])
    pr: pd.Series | None = None
    if population_lookup is not None:
        if sid not in population_lookup:
            raise KeyError(f"Missing population row for satellite {sid}")
        pr = population_lookup[sid]
    else:
        pr = event_row.get("_pop_" + side)
    if pr is None:
        raise KeyError(
            f"Missing population row for satellite {sid} "
            "(pass population_lookup=... or attach _pop_{side} on event_row)"
        )
    m = float(policy_config["maneuverability_weight"]) * float(pr["maneuverability"])
    f = float(policy_config["fuel_weight"]) * float(pr["fuel_budget_proxy"])
    c = float(policy_config["compliance_weight"]) * float(pr["compliance"])
    t = float(policy_config["transparency_weight"]) * float(pr["transparency"])
    mp = float(policy_config["mission_priority_weight"]) * (
        1.0 - float(pr["mission_priority"])
    )
    score = m + f + c + t + mp
    return float(np.clip(score, 0.0, 1.0))


def choose_responsible_actor(
    event_row: pd.Series,
    population_lookup: Mapping[str, pd.Series],
    regime: str,
    burden_tracker: BurdenTracker,
    policy_config: Mapping[str, Any],
) -> tuple[str, str, str]:
    s1 = str(event_row["sat_1"])
    s2 = str(event_row["sat_2"])
    op1 = str(event_row["operator_1"])
    op2 = str(event_row["operator_2"])

    def attach_pop(sat: str) -> pd.Series:
        if sat not in population_lookup:
            raise KeyError(f"Satellite {sat} not in population")
        return population_lookup[sat]

    _ = attach_pop(s1)
    _ = attach_pop(s2)
    score1 = compute_satellite_action_score(
        event_row, "1", policy_config, population_lookup
    )
    score2 = compute_satellite_action_score(
        event_row, "2", policy_config, population_lookup
    )

    action_required = float(event_row["risk_proxy"]) >= float(
        policy_config["action_threshold_risk_proxy"]
    )
    if not action_required:
        if score1 >= score2:
            return s1, op1, "no_action_threshold_logging"
        return s2, op2, "no_action_threshold_logging"

    if regime == "R0":
        if score1 >= score2:
            return s1, op1, "independent_highest_capability_logging"
        return s2, op2, "independent_highest_capability_logging"

    if regime == "R1":
        if score1 >= score2:
            return s1, op1, "capability_based_soft_coordination"
        return s2, op2, "capability_based_soft_coordination"

    if regime == "R2":
        fw = float(policy_config["fairness_weight"])
        total = burden_tracker.total_assigned()

        def norm_burden(op: str) -> float:
            return burden_tracker.state(op).assigned_required / max(1, total)

        eff1 = score1 - fw * norm_burden(op1)
        eff2 = score2 - fw * norm_burden(op2)
        if eff1 > eff2:
            return s1, op1, "fairness_aware_burden_allocation"
        if eff2 > eff1:
            return s2, op2, "fairness_aware_burden_allocation"
        if score1 >= score2:
            return s1, op1, "fairness_aware_burden_allocation"
        return s2, op2, "fairness_aware_burden_allocation"

    raise ValueError(f"Unknown regime {regime!r}")


def simulate_action_outcome(
    event_row: pd.Series,
    selected_actor_score: float,
    regime: str,
    policy_config: Mapping[str, Any],
    rng: np.random.Generator,
    action_required: bool,
) -> tuple[bool, float, float]:
    if not action_required:
        return False, 0.0, 0.0

    base = float(policy_config["base_action_success_probability"])
    p = base * 0.5 + float(selected_actor_score) * 0.5
    if regime == "R1":
        p += float(policy_config["coordination_success_bonus"])
    elif regime == "R2":
        p += float(policy_config["coordination_success_bonus"]) + float(
            policy_config["enforcement_success_bonus"]
        )
    p = float(np.clip(p, 0.01, 0.99))
    action_done = bool(rng.random() < p)
    risk = float(event_row["risk_proxy"])
    realized = 0.0
    if regime == "R2" and not action_done:
        realized = (
            float(policy_config["penalty_scale"])
            * risk
            * float(policy_config["unresolved_risk_multiplier"])
        )
    return action_done, p, realized


def _coordination_load(regime: str, action_required: bool) -> float:
    if not action_required:
        return 0.0
    if regime == "R0":
        return 0.5
    if regime == "R1":
        return 1.0
    return 1.5


def apply_regime_to_events(
    events_df: pd.DataFrame,
    population_df: pd.DataFrame,
    regime: str,
    policy_config: Mapping[str, Any],
    scenario_name: str,
    rng: np.random.Generator,
) -> pd.DataFrame:
    population_lookup = build_population_lookup(population_df)
    tracker = BurdenTracker()
    rows: list[dict[str, Any]] = []

    if events_df.empty:
        return pd.DataFrame(columns=DECISION_COLUMNS)

    for _, ev in events_df.iterrows():
        risk = float(ev["risk_proxy"])
        action_required = risk >= float(policy_config["action_threshold_risk_proxy"])

        resp_sat, resp_op, reason = choose_responsible_actor(
            ev, population_lookup, regime, tracker, policy_config
        )
        side = "1" if resp_sat == str(ev["sat_1"]) else "2"
        selected_score = compute_satellite_action_score(
            ev, side, policy_config, population_lookup
        )
        burden_before = tracker.cumulative_for(resp_op)

        action_done, success_p, realized_penalty = simulate_action_outcome(
            ev,
            selected_score,
            regime,
            policy_config,
            rng,
            action_required,
        )

        if action_required:
            tracker.record_required_assignment(resp_op, risk, action_done)

        burden_after = tracker.cumulative_for(resp_op)

        unresolved = action_required and not action_done
        if not action_required:
            mitig = 0.0
            residual = risk
        elif unresolved:
            mitig = 0.0
            residual = risk
        else:
            mitig = success_p
            residual = risk * (1.0 - mitig)

        rows.append(
            {
                "scenario_name": scenario_name,
                "regime": regime,
                "event_id": ev["event_id"],
                "timestamp_utc": ev["timestamp_utc"],
                "step_index": int(ev["step_index"]),
                "sat_1": ev["sat_1"],
                "sat_2": ev["sat_2"],
                "operator_1": ev["operator_1"],
                "operator_2": ev["operator_2"],
                "miss_distance_km": float(ev["miss_distance_km"]),
                "relative_velocity_km_s": float(ev["relative_velocity_km_s"]),
                "risk_proxy": risk,
                "action_required": action_required,
                "responsible_satellite": resp_sat,
                "responsible_operator": resp_op,
                "responsibility_reason": reason,
                "selected_action_score": selected_score,
                "success_probability": success_p,
                "action_done": action_done,
                "unresolved_required_action": unresolved,
                "realized_penalty": realized_penalty,
                "residual_risk_proxy": residual,
                "mitigation_effectiveness": mitig,
                "coordination_load_proxy": _coordination_load(regime, action_required),
                "burden_before_operator": burden_before,
                "burden_after_operator": burden_after,
            }
        )

    return pd.DataFrame(rows, columns=DECISION_COLUMNS)


def apply_policy_regimes(
    events_df: pd.DataFrame,
    population_df: pd.DataFrame,
    config: Mapping[str, Any],
) -> pd.DataFrame:
    policy_cfg = dict(config["policy"])
    regimes = list(policy_cfg["regimes"])
    scenario_name = str(config["scenario_name"])
    base_seed = int(config["random_seed"])

    parts: list[pd.DataFrame] = []
    for regime in regimes:
        r = str(regime)
        idx = _regime_index(r)
        off = int(policy_cfg["random_seed_offset"])
        seed = base_seed + off + idx
        rng = np.random.default_rng(seed)
        parts.append(
            apply_regime_to_events(
                events_df,
                population_df,
                r,
                policy_cfg,
                scenario_name,
                rng,
            )
        )
    out = pd.concat(parts, ignore_index=True)
    return out
