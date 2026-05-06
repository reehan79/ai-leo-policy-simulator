# Screenshots

This document lists the public, reviewed PNG screenshots bundled with the
public release. They live in two places:

- [`../screenshots/`](../screenshots/) — top-level convenience copy used by
  `README.md` and the public website preview.
- [`../website_static/assets/screenshots/`](../website_static/assets/screenshots/)
  — assets served by the static site under `website_static/`.

Both folders contain identical content; if you regenerate one set, mirror the
other.

## Files

| File | Purpose |
|------|---------|
| `homepage_ai_leo_policy.png` | Landing-style overview of the workflow framing. |
| `orbit_visualization_1000sat_1.png` | 1000-satellite orbit projection (sample panel). |
| `orbit_visualization_1000sat_2.png` | Alternate orbit projection panel. |
| `orbit_visualization_1000sat_3.png` | Alternate orbit projection panel. |
| `orbit_visualization_1000sat_3D.png` | Pseudo-3D oblique orbit visualization. |
| `conjunction_candidates_1000sat.png` | Conjunction-screening candidate table (research-grade). |
| `policy_comparison_1000sat.png` | R0 / R1 / R2 policy comparison view. |
| `ai_triage_1000sat.png` | Bounded AI triage preview. |
| `evidence_pack.png` | Evidence / reproducibility page capture. |
| `ai_leo_screenshot_collage.png` | Six-panel workflow collage (~2000 px wide). |
| `ai_leo_screenshot_collage_large.png` | High-resolution collage (~4000 px wide) for README and outreach. |

## Regenerating the collage

The collage PNGs are produced by a small Pillow script kept in the private
development repository (Phase C9.4). The script reads the panel PNGs from
the screenshots folder and lays them out as a six-panel mosaic with a title
strip.

If you need to regenerate the collage from the public repository, replicate
the script logic over the panel set in `screenshots/` using Pillow. The
exact panel order is:

1. `homepage_ai_leo_policy.png` — "Homepage / 10-second workflow"
2. `orbit_visualization_1000sat_3D.png` — "1000-satellite orbit visualization"
3. `conjunction_candidates_1000sat.png` — "Conjunction-screening candidates"
4. `policy_comparison_1000sat.png` — "R0/R1/R2 policy comparison"
5. `ai_triage_1000sat.png` — "AI triage"
6. `evidence_pack.png` — "Evidence pack"

## Privacy and exclusions

Screenshots in this repository have been reviewed to exclude:

- Browser private data (tabs, bookmarks, account names, autofill, cookies).
- Phone numbers and private personal contact details.
- Private editorial messages or non-public manuscript materials.
- Internal-only repository paths or workstation directory views.

All assets here reinforce the project's **non-operational** scope. See
[`../NON_OPERATIONAL_NOTICE.md`](../NON_OPERATIONAL_NOTICE.md).
