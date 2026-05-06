# Architecture

The AI-LEO Policy Simulator is organized as a one-way Phase-C pipeline that
generates synthetic LEO populations, propagates them with SGP4, screens for
conjunction-screening candidates, evaluates simplified governance regimes,
exports an AI-ready dataset, trains bounded triage models, and visualizes the
results through a static website and an optional local dashboard.

## High-level data flow

```mermaid
flowchart TD
  A[YAML config<br/>phaseC/configs/*.yaml] --> B[C1: synthetic population<br/>phaseC/src/population.py]
  B --> C[C1: SGP4 propagation<br/>phaseC/src/sgp4_propagator.py]
  C --> D[C2: conjunction screening<br/>phaseC/src/conjunction_screen.py]
  D --> E[C3: policy engine R0/R1/R2<br/>phaseC/src/policy_engine.py]
  E --> F[C4: AI-ready dataset<br/>phaseC/src/ai_dataset.py]
  F --> G[C5: model training and evaluation<br/>phaseC/src/ai_models.py]
  E --> H[C6: visual analytics<br/>phaseC/src/visual_analytics.py]
  G --> H
  H --> I[Generated figures + dashboard JSON<br/>phaseC/figures + phaseC/results/dashboard_exports]
  I --> J[FastAPI backend read-only<br/>phaseC/backend]
  J --> K[Next.js dashboard<br/>phaseC/frontend]
  I --> L[Static website + screenshots<br/>website_static + screenshots]
```

## Phase-by-phase summary

| Phase | Module / script | Purpose |
|-------|-----------------|---------|
| C1 | `phaseC/src/population.py`, `phaseC/src/sgp4_propagator.py`, `phaseC/scripts/run_sgp4_demo.py` | Build synthetic LEO populations and SGP4-propagate per-step Cartesian states. |
| C2 | `phaseC/src/conjunction_screen.py`, `phaseC/scripts/export_conjunction_events.py` | Screen state samples for close-approach candidates using geometric thresholds and bounded risk proxies. |
| C3 | `phaseC/src/policy_engine.py`, `phaseC/src/policy_metrics.py`, `phaseC/scripts/run_policy_demo.py` | Apply R0 / R1 / R2 policy regimes deterministically per regime, compute regime / operator summaries. |
| C4 | `phaseC/src/ai_dataset.py`, `phaseC/scripts/export_ai_dataset.py` | Export an event-level CSV with `unresolved_required_action` target and grouping columns. |
| C5 | `phaseC/src/ai_models.py`, `phaseC/src/ai_model_metrics.py`, `phaseC/scripts/train_ai_models.py` | Train and evaluate logistic regression, MLP, XGBoost, and a heuristic baseline; emit best-model summary. |
| C6 | `phaseC/src/visual_analytics.py`, `phaseC/src/dashboard_export.py`, `phaseC/scripts/make_visual_analytics.py` | Generate matplotlib figures (PDFs) plus dashboard JSON exports for the frontend. |
| C7 | `phaseC/backend/` (FastAPI) | Read-only API serving manifest, summary, and figure metadata to the dashboard. Local use only. |
| C8 | `phaseC/frontend/` (Next.js + TS) | Local dashboard pages: overview, orbits, conjunctions, policy, AI triage, evidence. |

## Configuration model

All simulator behavior is driven by versioned YAML files under
`phaseC/configs/`. Each config bundles population, propagation, screening,
policy, and output sections so that a single command can reproduce a full
run. See `phaseC/configs/visual_analytics_demo_100sat.yaml` for a complete
example.

## Output policy

- Generated CSVs / JSONs / PDFs / PNGs are **gitignored** by default so the
  repository stays small (`.gitignore`).
- README / schema documentation under `phaseC/results/`,
  `phaseC/results/dashboard_exports/`, and `phaseC/figures/` is tracked.
- Reviewed screenshots are tracked in `screenshots/` and
  `website_static/assets/screenshots/`.
- Large generated artifacts (full-run dashboards, full predictions) are
  expected to live on Zenodo / Figshare with a DOI, not in Git. See
  [`../DATA_AVAILABILITY.md`](../DATA_AVAILABILITY.md).

## Non-operational scope

This architecture is research-grade. It is not designed, validated, or
certified for operational SSA, collision warning, maneuver command, or
flight-safety decision support. See [`../NON_OPERATIONAL_NOTICE.md`](../NON_OPERATIONAL_NOTICE.md).
