# Phase C8.2 — Visual QA checklist

Non-operational research dashboard. Use this list before screenshots or thesis
figures.

## 1. Start the backend

From the repository root:

```bash
python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000
```

Confirm `GET /health` returns `ok` (the header badge should show online).

## 2. Start the frontend

```bash
cd phaseC/frontend
npm install
npm run dev
```

Open <http://localhost:3000>.

## 3. Pages to inspect

| Path | What to verify |
| --- | --- |
| `/` | Overview loads; scenario selector + run demo in header. |
| `/orbits` | Title “Orbit Visualization”; sample summary; viewer toggle; no crash when data missing. |
| `/conjunctions` | Metric cards + table; wording stays “conjunction-screening candidates”. |
| `/policy` | Regime interpretation card + charts. |
| `/ai-triage` | Analyst-review card; probabilities as percentages. |
| `/evidence` | Reproduction commands match local workflow; citation line present. |

## 4. Orbit viewer modes to test

With dashboard exports present for the selected scenario:

1. **2D projection** — switch **XY**, **XZ**, **YZ**; confirm chart axes and Earth reference update.
2. **Pseudo-3D** — confirm SVG renders, operator colors, hover tooltip.
3. **Backend stopped** — confirm `ErrorState` with `python -m uvicorn …` snippet.
4. **Empty export** — confirm amber panel + `make_visual_analytics.py` command (no chart crash).

## 5. Screenshot recommendations

- **Orbits / Pseudo-3D**: wide layout with summary panel + viewer for thesis methodology figure.
- **Orbits / XZ**: highlight out-of-plane structure vs equatorial XY.
- **Conjunctions**: include metric cards + table header for “screening candidates” context.
- **Policy**: include R0/R1/R2 interpretation card above charts.

## 6. Known limitations

- **Pseudo-3D** is a fixed oblique projection for communication only; it is not a photorealistic globe or certified geometry.
- **Not operational SSA** and **not collision warning** products.
- **No maneuver command** or closed-loop control in the UI or API.
- **Cesium / WebGL globe** is explicitly deferred unless separately approved; this phase uses Recharts + SVG only.
- **AI triage** percentages assume model scores on \[0, 1\]; if exports use a different convention, treat table values as raw scores.
