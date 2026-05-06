# AI-LEO Policy Simulator

**Status:** Research-grade prototype &middot; **Non-operational** &middot;
**Software DOI:** pending (Zenodo) &middot;
**Evidence-pack DOI:** pending (Zenodo / Figshare) &middot;
**Paper DOI:** [10.2139/ssrn.6679959](https://doi.org/10.2139/ssrn.6679959)

Public website: <https://ai-leo-policy.cubestem.com/>

![AI-LEO Policy Simulator workflow collage](screenshots/ai_leo_screenshot_collage.png)

---

## What problem does this address?

Low Earth orbit is becoming increasingly crowded as large constellations and
multiple operators place more satellites into overlapping orbital environments.
The governance problem is not only technical screening; it is also coordination
burden, responsibility allocation, and fairness. When close-approach-like
situations occur, who should act, who carries the workload, and how should
responsibility be distributed across operators under uncertainty?

The AI-LEO Policy Simulator is a reproducible, research-grade tool that lets
policy analysts, researchers, and educators study these questions through a
transparent, end-to-end pipeline.

## What this simulator does

- **Synthetic LEO population generation** with versioned YAML configs
- **SGP4 propagation** of generated TLEs to per-step Cartesian states
- **Conjunction-screening candidate export** using geometric criteria and
  bounded risk proxies (research-grade screening output, not warnings)
- **R0 / R1 / R2 governance regime comparison** (uncoordinated, soft
  coordination, fairness-aware allocation)
- **AI-ready dataset export** for analyst-facing prioritization research
- **Bounded AI triage** model training and evaluation (XGBoost / LR / MLP /
  heuristic baseline) with grouped held-out evaluation
- **Local FastAPI backend** serving read-only dashboard JSON
- **Local Next.js dashboard** visualizing orbits, candidates, regimes, and triage
- **Static public website assets** (HTML + CSS) for offline preview
- **Evidence-pack preparation** for Zenodo / Figshare archival

## Governance regimes

| Regime | Meaning | Main question |
|--------|---------|---------------|
| **R0** | Uncoordinated baseline | What happens when operators act independently with no coordination? |
| **R1** | Soft / capability-based coordination | Can lightweight, capability-weighted coordination reduce unresolved actions? |
| **R2** | Fairness-aware allocation | Can responsibility allocation be made more equitable across operators with acceptable cost? |

R0 / R1 / R2 are simplified policy abstractions for research and discussion.
They are not legal rules, not operational procedures, and not flight-safety
authorities. See [`docs/GOVERNANCE_REGIMES.md`](docs/GOVERNANCE_REGIMES.md).

## Quick start

### 1. Python environment (from repo root)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate demo outputs (100-satellite scenario)

```bash
python phaseC/scripts/make_visual_analytics.py \
  --config phaseC/configs/visual_analytics_demo_100sat.yaml
```

### 3. Local FastAPI backend (read-only)

```bash
python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000
```

### 4. Local Next.js dashboard

```bash
cd phaseC/frontend
npm install
npm run dev
```

Open <http://localhost:3000>.

### 5. Static website preview (no backend needed)

```bash
cd website_static
python -m http.server 8088
```

Open <http://127.0.0.1:8088/>.

The static site is the same package deployed to the public website. It is
self-contained HTML + CSS with no API calls.

For full reproducibility commands, see [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Paper

- **SSRN:** <https://ssrn.com/abstract=6679959>
- **DOI:** <https://doi.org/10.2139/ssrn.6679959>

> Mahmood, R., and Zulfiqar, M. *AI-Assisted Policy Simulation for
> Multi-Operator LEO Governance: Reproducible Evidence Packs and
> Learning-Based Risk Triage.* SSRN, 2026.
> <https://doi.org/10.2139/ssrn.6679959>

## Citation

Cite the paper now; cite the software and evidence-pack DOIs once Zenodo /
Figshare records are minted.

### Paper

```text
Mahmood, R., & Zulfiqar, M. (2026). AI-Assisted Policy Simulation for
Multi-Operator LEO Governance: Reproducible Evidence Packs and Learning-Based
Risk Triage. SSRN. https://doi.org/10.2139/ssrn.6679959
```

### Software (DOI pending)

```text
Zulfiqar, M., Hasnain, D., & Mahmood, R. (2026). AI-LEO Policy Simulator:
SGP4-Based Policy Simulation and AI Triage for Multi-Operator LEO Governance
(Version 1.0.0) [Software]. DOI pending (Zenodo).
```

### Evidence pack (DOI pending)

```text
Zulfiqar, M., Hasnain, D., & Mahmood, R. (2026). AI-LEO Policy Simulator
Evidence Pack: Screenshots, Sample Outputs, and Reproducibility Materials
[Dataset]. DOI pending (Zenodo / Figshare).
```

See [`docs/CITATION_AND_DOI.md`](docs/CITATION_AND_DOI.md) and
[`CITATION.cff`](CITATION.cff).

## Non-operational notice

This simulator is for research, policy analysis, and education only. It is
**not** operational SSA, **not** a collision-warning system, **not** a
maneuver-command tool, and **not** flight-safety decision support. See
[`NON_OPERATIONAL_NOTICE.md`](NON_OPERATIONAL_NOTICE.md).

## License

- **Code:** [MIT](LICENSE)
- **Documentation, screenshots, and evidence-pack preview:** Creative Commons
  Attribution 4.0 International (CC BY 4.0) recommended

## Website

<https://ai-leo-policy.cubestem.com/>

## Repository contents

```text
.
├── README.md                  This file
├── LICENSE                    MIT (code)
├── CITATION.cff               GitHub-readable citation metadata
├── .zenodo.json               Zenodo software metadata
├── requirements.txt           Python dependencies
├── REPRODUCIBILITY.md         Step-by-step reproduction commands
├── DATA_AVAILABILITY.md       Data-availability statement
├── NON_OPERATIONAL_NOTICE.md  Scope disclaimer
├── CHANGELOG_PUBLIC.md        Public changelog
├── CONTRIBUTING.md            How to contribute
├── SECURITY.md                Security policy
├── validate_public_export.sh  Pre-publication validator
├── docs/                      Architecture, governance, screenshots, citation
├── screenshots/               Reviewed PNG screenshots and collages
├── evidence_pack_preview/     Public evidence-pack preview (Phase C9)
├── website_static/            Static public site (HTML + CSS)
└── phaseC/                    Phase-C simulator code, tests, backend, frontend
    ├── src/                   Population, SGP4, screening, policy, AI, viz
    ├── scripts/               CLI entry points (C1 -> C6)
    ├── configs/               YAML configs (100-sat / 1000-sat demos)
    ├── tests/                 Pytest smoke tests
    ├── backend/               FastAPI read-only API
    ├── frontend/              Next.js 14 + TypeScript dashboard
    ├── data/                  Synthetic-only data folder (README)
    ├── results/               Generated outputs (README + schema docs)
    └── figures/               Generated figures (README only)
```

## Authors

- Maheen Zulfiqar
- Daniyal Hasnain
- Rehan Mahmood
