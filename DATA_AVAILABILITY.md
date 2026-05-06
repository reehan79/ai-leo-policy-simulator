# Data availability

## Synthetic-only inputs

The AI-LEO Policy Simulator uses **synthetic** LEO populations and
research-grade SGP4-based propagation outputs generated from versioned
configuration files under `phaseC/configs/`.

- **No private, proprietary, or operational SSA data** is included in this
  repository.
- **No real catalog or licensed TLE feed data** is bundled. Future public
  TLE-style ingestion pipelines should document their licensing in
  `phaseC/data/README.md`.

## Generated outputs

Phase-C scripts (`run_sgp4_demo.py`, `export_conjunction_events.py`,
`run_policy_demo.py`, `export_ai_dataset.py`, `train_ai_models.py`,
`make_visual_analytics.py`) write CSV / JSON outputs under `phaseC/results/`
and figure PDFs under `phaseC/figures/`. These generated outputs are
**gitignored** by default to keep the repository small. README files and the
documented schema (`phaseC/results/ai_dataset_schema.md`) are tracked.

## Distribution strategy

| Distribution channel | Content |
|----------------------|---------|
| **GitHub** (this repo) | Source code, tests, configs, small README and schema documentation, static website assets, screenshot-pack preview |
| **Zenodo** (planned)   | Software DOI for the tagged release; dataset DOI for archived large generated outputs |
| **Figshare** (optional) | Alternative dataset DOI for evidence packs and large CSV / JSON / figure batches |
| **Project website**     | <https://ai-leo-policy.cubestem.com/> — landing page, links to code and DOIs |

Large generated tables (full conjunction-candidate exports, full AI prediction
sets, full dashboard JSON for 1000-sat runs) and high-resolution figure
batches will be archived on Zenodo / Figshare with their own DOI rather than
shipped inside the public Git repository.

## Related identifiers

| Object | Identifier | Status |
|--------|------------|--------|
| SSRN paper | [10.2139/ssrn.6679959](https://doi.org/10.2139/ssrn.6679959) | Available |
| Software DOI (Zenodo) | DOI_PENDING | Mint after first tagged release |
| Evidence-pack DOI (Zenodo / Figshare) | DOI_PENDING | Mint with archived evidence pack |

See [`docs/CITATION_AND_DOI.md`](docs/CITATION_AND_DOI.md) for detailed
citation guidance.

## Non-operational notice

All bundled and generated artifacts are research outputs and must be treated
as such. See [`NON_OPERATIONAL_NOTICE.md`](NON_OPERATIONAL_NOTICE.md).
