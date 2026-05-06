AI-LEO Policy Simulator — reproducibility pointers (Phase C)
============================================================

Local regeneration (visual analytics / dashboard JSON exports)
----------------------------------------------------------------
From the repository root:

  python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml

  python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_1000sat.yaml

These commands regenerate Phase-C dashboard-oriented artifacts per config. Large
outputs should be archived with a DOI (Zenodo/Figshare), not committed wholesale to Git.
