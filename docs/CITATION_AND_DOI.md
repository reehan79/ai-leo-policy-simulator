# Citation and DOI

Three citable objects are associated with the AI-LEO Policy Simulator:

1. **The peer-reviewed / preprint paper** (already has a DOI).
2. **The simulator software** (DOI to be minted via Zenodo).
3. **The evidence pack / archived datasets** (DOI to be minted via Zenodo or
   Figshare).

When you reference the project in a paper, thesis, or report, please cite all
relevant objects that are available at the time of writing.

## 1. Paper

**SSRN:** <https://ssrn.com/abstract=6679959>
**DOI:** <https://doi.org/10.2139/ssrn.6679959>

```text
Mahmood, R., & Zulfiqar, M. (2026). AI-Assisted Policy Simulation for
Multi-Operator LEO Governance: Reproducible Evidence Packs and Learning-Based
Risk Triage. SSRN. https://doi.org/10.2139/ssrn.6679959
```

BibTeX:

```bibtex
@article{mahmood_zulfiqar_2026_ai_leo_policy,
  author  = {Mahmood, Rehan and Zulfiqar, Maheen},
  title   = {AI-Assisted Policy Simulation for Multi-Operator LEO Governance:
             Reproducible Evidence Packs and Learning-Based Risk Triage},
  journal = {SSRN},
  year    = {2026},
  doi     = {10.2139/ssrn.6679959},
  url     = {https://ssrn.com/abstract=6679959}
}
```

## 2. Software (DOI pending)

The software DOI will be minted by Zenodo once a tagged GitHub release is
archived. Until then, the placeholder `DOI_PENDING` appears in
[`../CITATION.cff`](../CITATION.cff), [`../.zenodo.json`](../.zenodo.json),
and [`../README.md`](../README.md).

```text
Zulfiqar, M., Hasnain, D., & Mahmood, R. (2026). AI-LEO Policy Simulator:
SGP4-Based Policy Simulation and AI Triage for Multi-Operator LEO Governance
(Version 1.0.0) [Software]. DOI pending (Zenodo).
https://github.com/reehan79/ai-leo-policy-simulator
```

When the DOI is minted, replace `DOI_PENDING` in the four files above and add
a short entry to [`../CHANGELOG_PUBLIC.md`](../CHANGELOG_PUBLIC.md).

## 3. Evidence pack (DOI pending)

Curated screenshots, sample outputs, schema documentation, and reproducibility
text will be archived as a separate Zenodo or Figshare record so that the
large generated artifacts have their own DOI.

```text
Zulfiqar, M., Hasnain, D., & Mahmood, R. (2026). AI-LEO Policy Simulator
Evidence Pack: Screenshots, Sample Outputs, and Reproducibility Materials
[Dataset]. DOI pending (Zenodo / Figshare).
```

A preview of the evidence pack lives in this repository under
[`../evidence_pack_preview/`](../evidence_pack_preview/).

## How to find the right DOI

| You want to cite ... | Use this DOI |
|----------------------|--------------|
| The methodology, results, and discussion as published | SSRN paper DOI |
| The exact version of the simulator code you ran | Software DOI (Zenodo) once minted |
| Bundled screenshots, sample outputs, reproducibility text | Evidence-pack DOI (Zenodo / Figshare) once minted |

## Recommended route

1. Cite the SSRN paper now (already has a DOI).
2. Cite the software DOI after the Zenodo software release.
3. Cite the evidence-pack DOI after the Zenodo / Figshare archival.
4. Where space allows, cite all three for full reproducibility.

## See also

- [`../CITATION.cff`](../CITATION.cff) — GitHub-readable citation metadata.
- [`../.zenodo.json`](../.zenodo.json) — Zenodo software metadata.
- [`../README.md`](../README.md) — citation block for quick reuse.
