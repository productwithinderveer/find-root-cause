# v0.6.2 changelog — platform-independent core

## Goal

Make the RCA skill visibly and operationally independent of PostHog while retaining PostHog as an optional supported adapter.

## Changes

- Removed PostHog-first wording from the skill description and core intake flow.
- Added explicit source-selection rules: use supplied evidence first; connect to a platform only when requested or materially needed.
- Prohibited default vendor discovery and connection checks, including automatic PostHog probing.
- Clarified that a source's absence or unsupported capability must not block analysis using other readable evidence.
- Made adapter support status explicit: manual and PostHog are implemented; Amplitude, Mixpanel, live SQL warehouse, GitHub and deployment connectors are not implemented in this version.
- Kept PostHog-specific query procedures inside the optional PostHog adapter.
- Added a platform-independent architecture note.

## Preserved

- Metric definitions, preflight gates, context intake/correlation, causal standards, verdicts, diagnosis-before-intervention guardrail, one-pass evidence extraction and reuse.

## Validation

- Existing script tests and canonical/mirror consistency checked for this package.
- Live connector behavior and runtime improvement are not claimed; validate with a workbook-only run and a separate PostHog-requested run.
