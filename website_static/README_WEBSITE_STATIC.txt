AI-LEO Policy Simulator — website_static (Phase C9.1)
======================================================

This folder is a self-contained static website draft (HTML + CSS + plain text
only). It is intended to be copied later to the public host
https://ai-leo-policy.cubestem.com/ after content review.

Contents
--------
- index.html       — Landing page with quick overview and local run steps
- tutorial.html    — Detailed quick tutorial
- styles.css       — Shared stylesheet (no external assets)
- simulator_quickstart.txt — Copy-paste commands for local use
- website_copy_short.txt   — Short marketing blurb
- website_copy_long.txt    — Longer public explanation
- screenshot_placeholders.txt — List of screenshots to capture later
- deployment_notes.txt   — Static-first deployment guidance

There is no build step, no npm, no React bundle, and no backend dependency for
these files. Do not embed API keys, .env values, or private contact data.

Local preview
-------------
Option A: open index.html directly in a browser (file://).

Option B: from this directory, run a simple static server, for example:
  python -m http.server 8080
Then visit http://127.0.0.1:8080/

Paths in tutorial.html use an example absolute repo path for developer
machines; adjust to your own clone location when following the tutorial.
