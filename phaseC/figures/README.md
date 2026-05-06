# Phase C6 figures directory

Generated **Phase C6** visual analytics figures (matplotlib, PDF by default) are written here when you run `make_visual_analytics.py`. Typical filenames look like `C6_100sat_*.pdf` or `C6_1000sat_*.pdf`, as set in each config’s `output` block.

- Figures are **research and education visuals** derived from the non-operational SGP4 + screening + policy + AI triage pipeline. They are **not** operational SSA displays, certified conjunction graphics, or flight-safety products.
- PDFs and PNGs under this folder are **gitignored** by default so local runs do not clutter the repository; only this README is tracked unless publication/release explicitly versions selected assets.

Regenerate the 100-satellite demo figures (and the full C1–C6 artifact chain):

```bash
python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml
```
