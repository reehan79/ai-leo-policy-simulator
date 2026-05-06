# Public changelog

Append-only changelog for the public release of the AI-LEO Policy Simulator.
Internal-only milestones are tracked in the private development repository.

## v1.0.0 — Initial public release candidate (2026-05-06)

- First public-export package for the AI-LEO Policy Simulator (Phase C9.5).
- Phase-C simulator pipeline (C1 -> C6): synthetic population generation,
  SGP4 propagation, conjunction-screening candidate export, R0 / R1 / R2
  policy-regime comparison, AI-ready dataset export, bounded AI triage
  training, and visual analytics.
- Read-only FastAPI backend (`phaseC/backend/`) for local dashboard JSON.
- Next.js 14 + TypeScript dashboard (`phaseC/frontend/`) with non-operational
  notices on every page.
- Static public website assets (`website_static/`) with R0 / R1 / R2
  explanations, citation guidance, and screenshots.
- Reviewed screenshots (`screenshots/`) and evidence-pack preview
  (`evidence_pack_preview/`).
- Citation metadata (`CITATION.cff`, `.zenodo.json`) referencing the SSRN
  paper [10.2139/ssrn.6679959](https://doi.org/10.2139/ssrn.6679959); software
  DOI placeholder (`DOI_PENDING`) to be replaced after the first Zenodo
  archival.
- Validation script `validate_public_export.sh` for pre-publication checks.

## Upcoming

- Mint Zenodo software DOI from a GitHub release tag (replace `DOI_PENDING`
  in `CITATION.cff`, `.zenodo.json`, `README.md`, and
  `docs/CITATION_AND_DOI.md`).
- Mint dataset / evidence-pack DOI on Zenodo or Figshare.
- Add DOI badges to the public website and README.
