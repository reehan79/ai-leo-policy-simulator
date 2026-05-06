# Reproducibility — AI-LEO Policy Simulator

All commands assume you cloned this repository and are at the repository root
unless stated otherwise.

## 1. Environment setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Python 3.10+ recommended. The pinned dependency is `httpx==0.27.2`; other
packages are installed at the latest available version compatible with the
listed pins.

## 2. 100-satellite visual analytics demo (fast)

```bash
python phaseC/scripts/make_visual_analytics.py \
  --config phaseC/configs/visual_analytics_demo_100sat.yaml
```

This runs the full Phase C1 -> C2 -> C3 -> C4 -> C5 -> C6 chain for a
synthetic 100-satellite scenario. Outputs go under `phaseC/results/` (CSV /
JSON), `phaseC/figures/` (PDF), and `phaseC/results/dashboard_exports/`
(JSON). Generated artifacts are gitignored by default.

## 3. 1000-satellite visual analytics demo (slower)

```bash
python phaseC/scripts/make_visual_analytics.py \
  --config phaseC/configs/visual_analytics_demo_1000sat.yaml
```

Same pipeline as above with a larger synthetic population. Expect runtime to
grow with the SGP4 propagation and screening cost.

## 4. Read-only FastAPI backend (local only)

```bash
python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000
```

The backend serves dashboard JSON and figure metadata from `phaseC/results/`
and `phaseC/figures/`. CORS is restricted to local development origins. **Do
not expose this service publicly without a security review.** See
[`SECURITY.md`](SECURITY.md).

## 5. Next.js dashboard (local only)

```bash
cd phaseC/frontend
npm install
npm run dev
```

Open <http://localhost:3000>. Default backend URL is
`http://127.0.0.1:8000` and can be overridden through `NEXT_PUBLIC_API_BASE_URL`.

## 6. Tests

From the repository root:

```bash
python -m pytest phaseC/tests -q
```

Optional repository-root tests (top-level `tests/` folder) live in the
private development repository; they are not bundled with the public release.

## 7. Frontend quality and production build

```bash
cd phaseC/frontend
npm run lint
npm run typecheck
npm run build
```

## 8. Static website preview (no build, no backend)

```bash
cd website_static
python -m http.server 8088
```

Open <http://127.0.0.1:8088/>.

## Per-phase entry points

| Phase | Script | Config example |
|-------|--------|----------------|
| C1 — SGP4 propagation | `phaseC/scripts/run_sgp4_demo.py` | `phaseC/configs/sgp4_demo_100sat.yaml` |
| C2 — Conjunction screening | `phaseC/scripts/export_conjunction_events.py` | `phaseC/configs/conjunction_demo_100sat.yaml` |
| C3 — Policy demo (R0/R1/R2) | `phaseC/scripts/run_policy_demo.py` | `phaseC/configs/policy_demo_100sat.yaml` |
| C4 — AI dataset export | `phaseC/scripts/export_ai_dataset.py` | `phaseC/configs/ai_dataset_demo_100sat.yaml` |
| C5 — AI model training | `phaseC/scripts/train_ai_models.py` | `phaseC/configs/ai_training_demo_100sat.yaml` |
| C6 — Visual analytics | `phaseC/scripts/make_visual_analytics.py` | `phaseC/configs/visual_analytics_demo_100sat.yaml` |

Substitute the corresponding `_1000sat.yaml` config for the larger scenarios.

## Scaling note

Configs ending in `_1000sat.yaml` mirror the 100-satellite workflows but take
significantly longer because SGP4 and conjunction-candidate screening costs
grow with population size. For first-pass exploration prefer the 100-sat
configs.

## Non-operational scope

These reproduction commands generate research and education artifacts only.
They are not operational SSA, conjunction warnings, maneuver commands, or
flight-safety decision support. See [`NON_OPERATIONAL_NOTICE.md`](NON_OPERATIONAL_NOTICE.md).
