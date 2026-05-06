# AI-LEO Policy Simulator Phase C4 AI Dataset

## 1. Dataset name

AI-LEO Policy Simulator Phase C4 AI Dataset

## 2. Version

C4_v1

## 3. Purpose

To support machine-learning research on prioritizing unresolved required policy actions from SGP4-derived conjunction-screening candidates.

## 4. Target column

`unresolved_required_action`

## 5. Target definition

1 when action_required is true and action_done is false; 0 otherwise.

## 6. Allowed numeric features

- `miss_distance_km`
- `relative_velocity_km_s`
- `altitude_mean_km`
- `risk_proxy`
- `distance_threshold_km`
- `selected_action_score`
- `success_probability`
- `coordination_load_proxy`
- `burden_before_operator`
- `burden_after_operator`
- `sat1_altitude_km`
- `sat2_altitude_km`
- `sat1_size_proxy`
- `sat2_size_proxy`
- `sat1_maneuverability`
- `sat2_maneuverability`
- `sat1_compliance`
- `sat2_compliance`
- `sat1_transparency`
- `sat2_transparency`
- `sat1_fuel_budget_proxy`
- `sat2_fuel_budget_proxy`
- `sat1_mission_priority`
- `sat2_mission_priority`

### Policy-derived numeric (use with caution)

- `success_probability`: simulated governance-model output, not an observational or operational probability. For stricter predictive studies, consider excluding this column.

## 7. Allowed categorical features

- `scenario_name`
- `regime`
- `operator_1`
- `operator_2`
- `responsible_operator`
- `responsibility_reason`
- `screening_method`

## 8. Grouping columns

- `scenario_name`
- `scenario_regime_group`
- `event_group_id`
- `sat_pair_group_id`
- `time_step_group`

## 9. Audit columns

Outcome and governance audit fields (present for traceability; not leakage-safe inputs if training strictly predictive models from pre-action information):

- `action_required`
- `action_done`
- `realized_penalty`
- `residual_risk_proxy`
- `mitigation_effectiveness`

## 10. Excluded leakage columns

These must not be used as input features (identifiers and post-outcome fields):

- `unresolved_required_action`
- `action_required`
- `action_done`
- `realized_penalty`
- `residual_risk_proxy`
- `mitigation_effectiveness`
- `row_id`
- `event_id`
- `timestamp_utc`
- `responsible_satellite`
- `sat_1`
- `sat_2`

## 11. Non-operational scope

This dataset is derived from research-grade SGP4-based screening candidates and policy-simulation outputs. It is intended for AI triage research only and is not operational SSA, collision prediction, or flight-safety decision support.

## 12. How to regenerate

```bash
python phaseC/scripts/export_ai_dataset.py --config phaseC/configs/ai_dataset_demo_100sat.yaml
```

## 13. Limitations

- Synthetic satellite population
- SGP4-based research screening only
- Proxy governance metrics
- No operational probability of collision
- No maneuver planning
- No flight safety use
