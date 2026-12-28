# Platform-independent RCA architecture

## Product boundary

Find Root Cause is an RCA method, not a PostHog wrapper. Its core owns metric validation, investigation sequencing, context correlation, causal evidence standards, verdicts and reporting. These rules remain stable across data providers.

## Source selection

1. Start with the user's supplied evidence.
2. Identify the metric and the evidence needed to test it.
3. Select only an implemented adapter that can supply that evidence and is relevant to the user's request.
4. Do not perform default vendor discovery or connection checks.
5. If a source lacks the required event, property, dimension or operation, record the gap and stop querying that source for that question. Continue with other evidence.

## Current implementation status

- Manual adapter: CSV/XLSX, pasted tables, SQL results, logs, text evidence and company-context files.
- PostHog adapter: optional integration when PostHog MCP tools are available and relevant.
- Amplitude, Mixpanel, live SQL warehouse connectors, GitHub and deployment-system connectors: not implemented in this version.

The adapter contract is the source of truth for support status. Do not claim that architectural compatibility means a connector exists.

## User-facing behavior

- A workbook-only investigation should not mention PostHog.
- A PostHog investigation should use PostHog without changing the core RCA method.
- If the user asks for a platform that has no implemented adapter, state that limitation and request an export or supported evidence.
- Never let the absence of a platform connection block analysis of readable supplied evidence.
