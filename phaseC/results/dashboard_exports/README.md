# Dashboard JSON exports (Phase C6)

This directory holds **lightweight JSON** exports produced by `make_visual_analytics.py` for a **future** website, API, or dashboard frontend. The manifest file lists figure paths and data export paths relative to the repository root.

- These files are **simulation and policy-analysis artifacts** only. They do **not** contain operational SSA data, certified ephemerides, or organization-specific conjunction products.
- Generated `*.json` files here are **gitignored** by default; this README remains tracked.

Regenerate exports (and figures) for the 100-satellite demo:

```bash
python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml
```
