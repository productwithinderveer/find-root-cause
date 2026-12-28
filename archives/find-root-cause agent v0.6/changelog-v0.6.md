# v0.6 changelog — company context compatibility

## Goal

Make the RCA skill usable within a company's operating ecosystem by allowing it to ingest releases, campaigns, incidents, experiments, billing/pricing changes, infrastructure events and other operational context, then test those leads against metric evidence.

## Changes

- Added a reusable optional `company-context/` pack with a CSV starter index and README.
- Added a context schema with timestamps, scope, source provenance, status, owner and actual outcome.
- Added a context-intake module with bounded discovery, a default 30-day lookback, timezone handling and source-read status.
- Added a context-correlation module that ranks up to three context candidates using temporal fit, scope fit, mechanism fit and source quality, then defines discriminating tests.
- Integrated context intake and correlation into the skill orchestration after metric preflight and onset validation.
- Extended the manual adapter to read the optional context pack and relevant supporting files without unrestricted filesystem discovery.
- Added a paired context/no-context evaluation using the synthetic SaaS workbook and a separate context fixture.
- Preserved existing metric playbooks, scripts, evidence standards and diagnose-before-intervene guardrail.

## Non-goals

- No automatic Slack, Jira, GitHub, deployment, CRM or advertising-platform integrations.
- No causal scoring model or numerical confidence score.
- No changes to existing metric calculations or verdict definitions.

## Validation status

- Source project derived from the user's uploaded v0.5 archive.
- Context fixture: 5 rows parsed; required event fields present.
- Existing script suite: **31 passed** (`python -m unittest discover -s scripts/tests -v`).
- Markdown relative links: **0 broken** across 75 Markdown files.
- Canonical/Copilot mirror: **0 missing, differing or extra files** across mirrored skill assets.
- Live context compatibility and efficiency: pending benchmark runs. Do not claim measured improvement until tested.
