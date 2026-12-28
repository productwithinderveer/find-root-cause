# Adapter contract

The RCA method needs evidence. Adapters retrieve it. The method never calls a platform directly, so a new platform means a new adapter, not a new method. The core method must not prefer, require or automatically probe any vendor. Source selection follows user intent, evidence availability and the specific analytical need.

## Rules

1. **Select only relevant sources.** Start with user-supplied evidence. Use a connected platform only when requested or when a named evidence gap makes it materially useful. Never perform a vendor connection check as a default step.
2. **Report capabilities.** Before relying on a source, say what it can do: operations, dimensions, grains, history range, known limits.
3. **No false access.** A URL, platform or file is accessible only if the tool, permission or data is actually present **and** a read succeeded. Otherwise status is `not available` and the user is asked for an export or numbers.
4. **Summaries, not raw rows.** Return aggregates, counts and series. Large result sets are summarised.
5. **Normalised shapes.** Series are `days` + `data` (or CSV date + value). Breakdowns are one series per segment plus an aggregate. `scripts/` read these.
6. **Honest status.** Every read returns a status and any limitation.

## Operations

| Operation | Returns | Used for |
|---|---|---|
| `resolve(url)` | platform, object id, or `not available` | Intake |
| `describe(object)` | metric definition: events, filters, window, type | Preflight A |
| `series(metric, window, grain)` | time series | Preflight D, decomposition |
| `breakdown(metric, dimension, window)` | one series per segment, with truncation info | Analysis methods |
| `compare(metric, window_a, window_b)` | two windows | Funnels, paths, anything lacking a compare option |
| `funnel_steps`, `cohort_matrix`, `lifecycle_counts`, `paths_edges`, `quantiles` | metric-type specific results | Metric playbooks |
| `changes(window)` | flags, experiments, annotations, releases, code history | Context |
| `errors(window)`, `logs(window)`, `sessions(segment)` | failures and examples | Analysis methods |
| `schema(event)` | events, properties, sample values | Preflight C |

Not every adapter supports every operation. Unsupported operations return `not available`.

## Statuses

`ok`, `empty` (ran, nothing returned), `partial` (truncated or incomplete; say how), `failed` (error), `not available` (no tool, permission or data).

## Adapters in this skill

| Adapter | Status | Scope |
|---|---|---|
| [manual](manual.md) | **Implemented** | CSV/XLSX, pasted tables, SQL results, logs, text evidence and company-context files |
| [posthog](posthog.md) | **Implemented, optional** | PostHog MCP tools when present, authorized and relevant to the question |
| Amplitude | **Not implemented** | Requires a dedicated adapter and validation |
| Mixpanel | **Not implemented** | Requires a dedicated adapter and validation |
| SQL warehouse connectors | **Not implemented as live connectors** | Pasted SQL/results work through manual adapter; live access requires a dedicated adapter |
| GitHub / deployment systems | **Not implemented** | Release and deploy notes can be supplied manually; live history requires a dedicated adapter |

The architecture is extensible, but do not describe an unimplemented adapter as supported. Add a platform only after its adapter contract, capability mapping, failure behavior and tests exist.
