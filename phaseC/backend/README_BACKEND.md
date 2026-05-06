# Phase C7 — FastAPI backend

## What this backend does

The Phase C7 API exposes **read-only** access to **dashboard JSON exports** under `phaseC/results/dashboard_exports/`, **figure file metadata** under `phaseC/figures/`, and a **controlled** on-demand run of the existing Phase C6 visual analytics pipeline for **two** allowed scenario configs only. It does **not** serve large CSVs, raw submission packages, or maneuver commands.

Dependencies are listed in the **repository root** `requirements.txt` (`fastapi`, `uvicorn[standard]`, `pydantic`, etc.); no separate frontend stack is required for this backend. Phase C9 public-release notes and deployment planning (documentation only) are under `phaseC/public_release/`.

## Non-operational scope

AI-LEO Policy Simulator outputs are **research-grade simulations** for policy analysis and education only. They are **not** operational SSA, collision warnings, maneuver commands, or flight-safety recommendations. Do **not** expose this API publicly without a security review, authentication, and an explicit operational posture decision.

## Install

From the repository root (preferably in a virtual environment):

```bash
pip install -r requirements.txt
```

## Start the API

```bash
uvicorn phaseC.backend.main:app --reload --host 127.0.0.1 --port 8000
```

If your shell’s `uvicorn` entrypoint points at an older Python, use the same interpreter you use for tests:

```bash
python3 -m uvicorn phaseC.backend.main:app --reload --host 127.0.0.1 --port 8000
```

## Quick smoke URLs

- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/scenarios
- http://127.0.0.1:8000/docs

## Generate dashboard JSON (and figures)

If exports are missing, run the pipeline via the API or the CLI.

**API (POST):** `POST /run/visual-demo` with JSON body:

```json
{
  "scenario_id": "visual_analytics_demo_100sat",
  "force": false
}
```

When the dashboard manifest already exists and `force` is `false`, the server returns **cached** and does not rerun the pipeline.

**CLI (equivalent):**

```bash
python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml
```

## How a future frontend will use this

A web dashboard (Phase C8) can call stable JSON endpoints (scenario summary, orbit sample, policy summary, manifest, etc.) and use the **figures** metadata endpoint to know which PDFs exist and where they live relative to the repo. CORS is limited to common **local** dev origins (`localhost` / `127.0.0.1` on ports 3000 and 4200); it is **not** a wildcard (`*`) configuration.

## Automated tests

```bash
python -m pytest phaseC/tests/test_backend_health_smoke.py phaseC/tests/test_backend_results_smoke.py -q
```
