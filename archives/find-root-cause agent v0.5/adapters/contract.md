# Adapter contract

The RCA method needs evidence. Adapters retrieve it. The method never calls a platform directly, so a new platform means a new adapter, not a new method.

## Rules

1. **Report capabilities.** Before relying on a source, say what it can do: operations, dimensions, grains, history range, known limits.
2. **No false access.** A URL, platform or file is accessible only if the tool, permission or data is actually present **and** a read succeeded. Otherwise status is `not available` and the user is asked for an export or numbers.
3. **Summaries, not raw rows.** Return aggregates, counts and series. Large result sets are summarised.
4. **Normalised shapes.** Series are `days` + `data` (or CSV date + value). Breakdowns are one series per segment plus an aggregate. `scripts/` read these.
5. **Honest status.** Every read returns a status and any limitation.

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

| Adapter | Status |
|---|---|
| [posthog](posthog.md) | Supported (needs the PostHog MCP tools in the session) |
| [manual](manual.md) | Supported: CSV/XLSX, pasted tables, SQL results, text evidence |
| GitHub (change source: releases, merged PRs, deploys, git history) | **Not implemented.** Planned as the next adapter. Git history is the highest-signal change source and is independent of the analytics tool |

Other platforms (other analytics tools, SQL warehouses, monitoring systems) follow the same contract. Document them only when they exist.
