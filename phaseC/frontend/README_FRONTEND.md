# Phase C8 / C8.2 — Web visualization dashboard

Local Next.js + TypeScript + Tailwind dashboard that consumes the Phase C7
FastAPI backend and visualizes the SGP4 + conjunction screening + policy + AI
triage simulation outputs. **Research-grade, non-operational.**

Public-release metadata, website draft copy, and deployment planning (no public deploy yet) live under `phaseC/public_release/`.

**Phase C8.2** adds multi-plane 2D orbit views (XY / XZ / YZ), an SVG **pseudo-3D**
orbit viewer with a 2D vs 3D-style toggle, a per-page orbit sample summary, and
small usability improvements on conjunctions, policy, AI triage, and evidence.
See [C8_2_VISUAL_QA.md](./C8_2_VISUAL_QA.md) for a manual QA pass.

## What this dashboard does

- **Dashboard** — overview metrics from `scenario-summary` and `dashboard-manifest`.
- **Orbits** — Sample summary; **2D** orthographic scatter (XY / XZ / YZ) with Earth-radius reference; optional **pseudo-3D** SVG oblique view of `x_km, y_km, z_km`.
- **Conjunctions** — sortable, filterable table of conjunction-screening candidates.
- **Policy** — R0/R1/R2 unresolved actions, residual risk proxy, mitigation effectiveness, coordination load proxy, and operator burden share.
- **AI Triage** — top events ranked by predicted probability, with model/experiment/y_true/y_pred columns.
- **Evidence** — generated figure files (with `exists` flags), manifest entries, reproduction commands, and citation placeholder.

## Non-operational scope

Outputs visualized here are simulator artifacts. They are **not** operational
SSA, collision warning, maneuver command, or flight-safety decision support.
This is a local research prototype for policy-analysis figures. Every page in
the UI carries a non-operational notice.

## Prerequisites

- Node.js 18.18+ (tested against 18.20).
- The Phase C7 FastAPI backend reachable at `http://127.0.0.1:8000`.
- Phase C6 dashboard exports already produced under
  `phaseC/results/dashboard_exports/` (the dashboard will tell you to run
  the visual pipeline if any export is missing).

### Run the backend (in one terminal, from the repo root)

```bash
python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000
```

If exports are missing, also run the visual pipeline:

```bash
python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml
```

### Run the frontend (in another terminal)

```bash
cd phaseC/frontend
npm install
npm run dev
```

Then open <http://localhost:3000>.

## Environment variables

| Name | Default | Description |
| --- | --- | --- |
| `NEXT_PUBLIC_API_BASE_URL` | `http://127.0.0.1:8000` | Phase C7 FastAPI backend base URL. Do **not** include a trailing slash. |

A starter file is provided as `.env.example`. Copy it to `.env.local` if you
need to override the default (gitignored):

```bash
cp .env.example .env.local
```

## Pages

| Path | Description |
| --- | --- |
| `/` | Dashboard overview with metric cards, manifest summary, and run button. |
| `/orbits` | Orbit Visualization: summary metrics; 2D planes + pseudo-3D toggle; Earth reference in 2D. |
| `/conjunctions` | Metric cards + conjunction-screening candidates table (sortable + filterable). |
| `/policy` | R0/R1/R2 interpretation card + regime charts + operator burden chart. |
| `/ai-triage` | Analyst-review note + top rows with probability as **percentage**. |
| `/evidence` | Figure manifest, manifest files, reproduction commands, citation placeholder. |

## Available scripts

| Script | Purpose |
| --- | --- |
| `npm run dev` | Local dev server with hot reload. |
| `npm run build` | Production build (`next build`). |
| `npm run start` | Serve the production build. |
| `npm run lint` | ESLint via `next lint`. |
| `npm run typecheck` | `tsc --noEmit` strict type check. |

## Stack

- **Next.js 14** (App Router) + **React 18**
- **TypeScript** (strict)
- **Tailwind CSS 3**
- **Recharts** for charts (BarChart, ScatterChart)
- **lucide-react** for icons

No state-management library is used; per-page local state plus a tiny
`useScenario()` hook (localStorage-backed) and a `useRefreshKey()` event hook
keep the dependency surface small.

## Known limitations (C8 / C8.2)

- **Pseudo-3D** is a fixed oblique SVG projection (thesis-friendly), not a WebGL/Cesium globe.
- **Local-only.** No public deployment, no authentication, no security review.
- **PDF figures are listed by name and path only**; the dashboard does not
  embed PDFs in the browser yet.
- **No service worker / offline mode.**
- The `Run 100-sat demo` button drives `POST /run/visual-demo` against the
  local backend; long-running runs will block until the backend responds.

## Future work

- Optional heavier **WebGL / Cesium** globe only if bundle size, build, and
  graceful fallback requirements are met separately.
- **C9** — public release cleanup, evidence pack, DOI assignment, and
  curated figure assets.
- **C10** — thesis/report packaging with the dashboard as a supporting tool.

## Citation

> AI-LEO Policy Simulator Phase C prototype, DOI pending.
