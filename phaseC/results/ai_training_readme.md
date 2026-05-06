# Phase C5 — AI model training outputs (local)

Running `python phaseC/scripts/train_ai_models.py --config phaseC/configs/ai_training_demo_100sat.yaml` (or the `1000sat` config) writes artifacts under `phaseC/results/`:

| Artifact | Role |
|----------|------|
| `*_ai_model_scores.csv` | Per-experiment, per-model test metrics after group split and validation threshold tuning |
| `*_ai_predictions_sample.csv` | Sampled test rows with `y_true`, `y_proba`, `y_pred` |
| `*_ai_best_model_summary.md` | Human-readable summary (best strict vs overall, metric table, non-operational notice) |
| `*_ai_training_summary.json` | Run metadata, warnings, and best-model selection |
| `_*_ai_dataset_schema.md` | Per-run copy of the C4 schema Markdown (does not replace committed `ai_dataset_schema.md`) |

Intermediate C1–C4 CSV/JSON files use the same `ai_training_demo_*` prefix from the config `output` block.

**Git policy:** Root `.gitignore` ignores `phaseC/results/*.csv`, `*.json`, `*_ai_best_model_summary.md`, and `*_ai_dataset_schema.md` so large or regenerated files stay local. See [README.md](README.md) and [README_PHASEC.md](../README_PHASEC.md) for scope.

These models are **research-grade triage** on simulated SGP4-derived policy events only; they are **not** operational SSA, collision prediction, maneuver recommendation, or flight-safety decision support.
