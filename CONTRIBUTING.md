# Contributing

Thank you for your interest in the AI-LEO Policy Simulator. This is a small
research-grade project. Contributions are welcome under the following rules.

## Issues and suggestions

- Open a GitHub issue for bugs, reproducibility problems, documentation
  improvements, or research-use questions.
- Please describe your environment (OS, Python version, Node.js version) and
  the exact command and config you ran when reporting reproducibility issues.

## Pull requests

- Keep changes small and focused.
- Preserve the **non-operational** scope of the project everywhere
  (`README.md`, dashboard pages, generated figures, website copy).
- Run the full test and build chain locally before submitting:

  ```bash
  python -m pytest phaseC/tests -q
  cd phaseC/frontend && npm run lint && npm run typecheck && npm run build
  ```

- Run the public-export validator before publishing or releasing:

  ```bash
  bash validate_public_export.sh
  ```

## Things we do not accept

- **No operational flight-use claims.** This simulator is not a collision-
  warning, conjunction-assessment, maneuver-recommendation, or flight-safety
  tool, and contributions must not present it that way.
- **No private or proprietary SSA data**, no licensed catalog feeds, no
  operational ephemerides, no operator-confidential telemetry, no sensitive
  conjunction products.
- **No private contact data, phone numbers, journal-portal screenshots, or
  private editorial messages** in any committed file or asset.
- **No large generated artifacts** (full-run CSVs, full-run JSONs,
  high-resolution figure batches). Archive these on Zenodo / Figshare and
  link the DOI from the README instead.

## Licensing of contributions

By submitting a pull request you agree that your contribution is licensed
under the project's [MIT License](LICENSE) for code, and under CC BY 4.0
(recommended) for documentation, screenshots, and evidence-pack assets.

## Research-use only

Contributions must remain consistent with the research, policy-analysis, and
education scope described in [`NON_OPERATIONAL_NOTICE.md`](NON_OPERATIONAL_NOTICE.md).
