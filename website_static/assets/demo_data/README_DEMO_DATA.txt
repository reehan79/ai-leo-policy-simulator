AI-LEO Policy Simulator -- demo data (Phase C9.4)
==================================================

Purpose
-------
This folder contains curated, public-safe JSON subsamples used by the static
demo preview at:
  https://ai-leo-policy.cubestem.com/demo.html

It is loaded by `demo.js` via plain `fetch` against relative paths. No backend
call is made; no live FastAPI service is exposed.

Source
------
The files are derived from the Phase C6 dashboard exports for the 1000-sat
visual analytics demo, generated locally with:

  python phaseC/scripts/make_visual_analytics.py \
    --config phaseC/configs/visual_analytics_demo_1000sat.yaml

Source files (kept inside the private repository, not on the public web):
  C6_1000sat_scenario_summary.json
  C6_1000sat_orbit_sample.json
  C6_1000sat_conjunction_events_sample.json
  C6_1000sat_policy_summary.json
  C6_1000sat_operator_burden.json
  C6_1000sat_ai_triage_sample.json

Curated files in this folder
----------------------------
  scenario_summary_1000sat.json
    - Scenario metadata (scenario_name, n_satellites, regimes, models, best
      strict / best overall AI model). Full source kept; small.

  orbit_sample_1000sat.json
    - Sampled SGP4-propagated states {satellite_id, timestamp_utc, x_km, y_km,
      z_km, altitude_km, operator}. Capped at 1500 records.

  conjunction_events_sample_1000sat.json
    - Sampled conjunction-screening candidates {event_id, miss_distance_km,
      relative_velocity_km_s, risk_proxy, operator pair, geometry}. Capped at
      200 records. These are research-grade screening candidates only; not
      operational collision warnings.

  policy_summary_1000sat.json
    - Per-regime aggregates for R0, R1, R2 (unresolved actions, residual risk
      proxy, mitigation effectiveness, coordination load proxy, total penalty,
      burden share). Full source kept; small.

  operator_burden_1000sat.json
    - Per-operator-per-regime exposure / assigned actions / completion /
      penalty totals / burden share. Full source kept; small.

  ai_triage_sample_1000sat.json
    - Top simulated unresolved-coordination probabilities sorted descending,
      capped at 200 records. Decision-support triage only; not maneuver
      recommendations or operational alerts.

Row caps
--------
- Orbit: max 1500 records
- Conjunction events: max 200 records
- AI triage: max 200 records
- Scenario / policy / operator burden: full (already small)

Hosting policy
--------------
- Keep these files small enough for a static website.
- Do NOT host raw, full-size CSV / JSON exports here.
- Archive full evidence packs through Zenodo / Figshare for DOI-backed
  citation.
- Do NOT add internal local file paths; do NOT add submission, reviewer, or
  Journal submission-portal references; do NOT add private personal contact details.

Non-operational notice
----------------------
This static preview uses pre-generated research simulation outputs. It is not
operational SSA, not a collision-warning system, not a maneuver-command tool,
and not flight-safety decision support.
