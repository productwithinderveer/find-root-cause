# Who owns what

| Layer | Files | Owns | Does not own |
|---|---|---|---|
| Entrypoint | `SKILL.md` | Orchestration, routing, shared policy | Metric-specific checks |
| Shared references | `references/` | Reusable methods and evidence standards | Tool calls |
| Metric playbooks | `modules/` | Checks and interpretation specific to one metric type | Preflight, shared methods, evidence standards, report format |
| Input and context | `references/input-and-context.md`, `modules/context-intake.md`, `modules/context-correlation.md`, `references/context-schema.md` | Normalising the problem; loading, structuring and testing company context | Metric analysis and causal judgement |
| Adapters | `adapters/` | Retrieving evidence: queries, normalisation, capability reporting, one-pass manual evidence extraction | Interpretation |
| Scripts | `scripts/` | Deterministic arithmetic: baselines, attribution, mix vs rate | Judgement or repeated source extraction |
| Output | `references/brief-format.md` | Report and recommendations, including material context sources checked | Analysis |

A playbook may add checks. It may not skip preflight, lower an evidence standard, or raise confidence. If a playbook and the shared references disagree, the shared references win.

## Playbook shape

Each playbook has numbered checks followed by a Contract block:

| Field | Content |
|---|---|
| Inputs | Metric type, definition, window, grain, dimensions needed |
| Needs | Evidence that must be available. If missing, mark the dependent checks `not available` |
| Outputs | Findings with labels, limitations, next actions |
| Stop | When to stop, retry, ask, or report Unknown |
| Sources | How the evidence can be obtained: any implemented relevant adapter and manual inputs; PostHog is optional |

## Rules for playbooks

- Point to shared checks (preflight, analysis methods). Do not restate them.
- If a question spans several metric types, run playbooks in sequence and keep one check log and one query list.
- Route by metric type, or by the shape of the data when the metric comes from SQL (count over time, multi-step conversion, cohort return).

## Shared manual evidence bundle

For manual CSV/XLSX investigations, the adapter creates one compact evidence bundle containing source identity, definitions, relevant observations, data-quality flags and sheet/field provenance. Preflight, metric playbooks and context correlation consume that same bundle. They must not independently reopen or reparse the source. A second extraction is allowed only for a named unresolved question, missing fields or a freshness requirement; record the reason and preserve the source/definition boundary. See [manual adapter](../adapters/manual.md#efficient-inspection-and-one-pass-evidence-extraction).
