# Governance regimes — R0 / R1 / R2

The simulator compares three **simplified governance abstractions** for
multi-operator LEO conjunction-candidate handling. They are research and
education devices for studying policy trade-offs. **They are not legal
rules, regulatory frameworks, or operational procedures, and they do not
prescribe behavior for any real operator, mission, or service.**

## R0 — Uncoordinated baseline

- Each operator decides independently, without coordination.
- Models a "do nothing collectively" baseline: actions, when taken, are
  driven by per-operator behavior only.
- Useful as a reference point against which coordination regimes are
  compared.

**Main question.** What happens to unresolved required actions and residual
risk proxies when operators behave independently?

## R1 — Soft / capability-based coordination

- Operators coordinate using lightweight, capability-weighted signals
  (e.g., who is in a better position to act on a given candidate event).
- Models a "soft coordination" regime where capability differences influence
  which operator carries the action burden.

**Main question.** Can lightweight capability-weighted coordination reduce
unresolved required actions while keeping coordination cost bounded?

## R2 — Fairness-aware allocation

- Builds on R1 but adds a **fairness constraint** so that responsibility
  allocation does not concentrate on a small subset of operators over time.
- Models a "fairness-aware" regime where action burden is distributed more
  evenly across operators, accepting some additional coordination cost.

**Main question.** Can a fairness constraint produce more equitable burden
allocation across operators with acceptable trade-offs?

## Outputs and metrics

For each regime, the policy engine in
[`phaseC/src/policy_engine.py`](../phaseC/src/policy_engine.py) and the
metrics in
[`phaseC/src/policy_metrics.py`](../phaseC/src/policy_metrics.py) emit:

- Per-event decision rows (`*_policy_decisions.csv`).
- Regime-level summaries (`*_policy_regime_summary.csv`,
  `*_policy_summary.json`) with fields including `unresolved_required_action`
  counts, residual-risk proxies, mitigation effectiveness proxies, burden
  share, and burden mismatch index.
- Operator-level summaries (`*_policy_operator_summary.csv`).

Lower values are better for `burden_top1_share` (less concentrated burden)
and `burden_mismatch_index` (closer to a fair share of operator size).

## Comparison protocol

A run with all three regimes (R0 / R1 / R2) is **deterministic per regime**
given the same seed, the same scenario YAML, and the same code version. This
is what enables reproducible policy comparisons.

## Limitations and caveats

- Regimes are simplified abstractions, not full policy designs.
- Risk proxies are bounded research metrics, not operational risk
  probabilities.
- All inputs are synthetic; results do not generalize to real operator
  behavior, real catalogs, or real conjunction events.
- Outputs must not be presented as operational SSA, collision warnings, or
  flight-safety information. See [`../NON_OPERATIONAL_NOTICE.md`](../NON_OPERATIONAL_NOTICE.md).
