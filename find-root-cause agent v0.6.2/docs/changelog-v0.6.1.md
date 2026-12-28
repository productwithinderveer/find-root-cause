# v0.6.1 changelog — manual evidence extraction and reuse

## Goal

Reduce avoidable execution overhead in workbook-led investigations without weakening preflight, analytical checks, evidence standards or company-context reasoning.

## Changes

- Added a reader-selection step before XLSX parsing; the adapter no longer assumes a particular optional package is installed.
- Defined a one-pass manual evidence bundle covering source identity, metric definitions, relevant observations, context records, data-quality flags and sheet/field provenance.
- Required preflight, metric playbooks and context correlation to reuse the same extracted evidence when source, definition, population, filters, window, grain and freshness match.
- Added an output-capture recovery rule: retrieve an existing result before rerunning a parser because a tool omitted its displayed output.
- Clarified that the arithmetic scripts consume normalized CSV/JSON evidence and are not workbook readers.
- Preserved v0.6 context intake/correlation, metric definitions, verdicts, evidence standards, diagnosis-before-intervention guardrail and existing calculations.

## Non-goals

- No reduction in analytical checks or evidence thresholds.
- No changes to metric calculations, context ranking, causal standards or verdict definitions.
- No new external integrations or automatic package installation.

## Validation

- Existing script tests rerun on this package; results recorded below after validation.
- Canonical and Copilot-discoverable skill copies must remain identical.
- Runtime improvement is not claimed; it must be measured in repeat benchmark runs.
