# v0.5 changelog — investigation efficiency and source-agnostic gates

## Changes

- Added an explicit metric/data validation sequence and stop/continue gate before broad hypothesis testing.
- Clarified how to handle source-wide data cutoffs, incomplete windows, automation-only samples, and invalid/missing denominators without assuming PostHog-specific behavior for CSV, Excel, SQL, logs, or other platforms.
- Made post-preflight diagnostic checks conditional on valid, interpretable data and a specific hypothesis; retained targeted diagnostics that can explain a data-quality issue.
- Clarified reuse of stable metadata versus fresh analytical queries, including the distinction between a new tool invocation and verified cache bypass.
- Reworked the paths playbook to require an explicit path definition, valid windows, and a valid entrant denominator before interpreting rates or shares; made segmentation, recordings, and error checks conditional.
- Expanded the evaluation protocol with run-record and tool-call trace guidance, explicit measurement provenance, and context/cache metadata.
- Synchronized the Copilot-discoverable skill tree from the canonical source.

## Validation status

- Script tests: **31 passed** (`python -m unittest discover -s scripts/tests -v`).
- Markdown relative links: **0 broken relative links** across 31 canonical Markdown files.
- Canonical/Copilot copy consistency: **35 files checked; 0 missing or differing files; 0 extra files**.
- Live PostHog behavior and efficiency improvement: not established by this document change; benchmark v0.5 under comparable conditions.
- Historical raw tool-call traces remain unavailable; prior step/runtime figures are user-reported and are not treated as verified telemetry.
