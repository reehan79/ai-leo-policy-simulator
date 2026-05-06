# Security policy

## Scope

This project is a research-grade prototype. There is currently **no live
public backend**. The static website at <https://ai-leo-policy.cubestem.com/>
serves HTML, CSS, and reviewed images only.

## FastAPI backend

The FastAPI service in `phaseC/backend/` is intended for **local development
and research use only**. It is configured with permissive local-dev CORS and
without authentication.

**Do not expose the FastAPI backend on a public network without a security
review.** A public deployment would minimally require:

- Authentication or signed access tokens.
- Strict per-IP rate limiting.
- Resource quotas (CPU, memory, disk) for the simulation pipeline.
- Job queueing and timeouts on the `POST /run/visual-demo` endpoint.
- Hardened CORS, request size limits, and structured logging.
- Abuse monitoring and a clear take-down path.
- Explicit legal and non-operational disclaimers in every API response and on
  the consumer surface.

The endpoint that triggers a pipeline run (`POST /run/visual-demo`) executes
local Python code. It must not be reachable by anonymous web clients in a
production setting.

## Reporting security concerns

If you identify a security concern, please open a GitHub issue tagged
`security` on
<https://github.com/reehan79/ai-leo-policy-simulator/issues> with a short
description and reproduction steps.

For sensitive reports that should not be public, contact the maintainers
through the GitHub repository's "Contact" / private vulnerability reporting
channel (placeholder until a dedicated address is published).

## What is out of scope

- Operational SSA, conjunction warning, maneuver command, or flight-safety
  decision support — see [`NON_OPERATIONAL_NOTICE.md`](NON_OPERATIONAL_NOTICE.md).
- Any claim that the simulator can be used in real flight operations.
