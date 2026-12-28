# PostHog adapter (optional)

Adapted from PostHog's `investigate-metric` skill. It targets PostHog MCP v2: typed query tools accept the query body directly (pass `kind`, `series`, `dateRange` as top-level fields; don't wrap in `InsightVizNode`).

**Optional source adapter.** Use only when the user supplies a PostHog URL, explicitly requests PostHog, or a specific unresolved question materially requires PostHog data and the tools are already available. Do not probe for a PostHog connection by default. Its absence must not block an investigation supported by other evidence. If unavailable or unsuitable, record the limitation and continue with the [manual adapter](manual.md) or another implemented adapter.

## Intake: URL or short_id

- Saved insight (URL or `short_id`): `posthog:insight-get` gives `query.kind` and the definition. Use `posthog:insight-query` for the numbers.
- A pasted query or result: read `kind` directly.
- Nothing pointed at: do not initiate PostHog discovery. Accept the supplied description and evidence; ask for additional data only when a material question cannot otherwise be tested.
- `HogQLQuery` insights: classify by what the SQL aggregates (count over time, multi-step conversion, cohort return), run it through `posthog:execute-sql`, and follow the closest playbook.

| `query.kind` | Playbook |
|---|---|
| `TrendsQuery` | [trend](../modules/trend.md) |
| `TrendsQuery` with `trendsFilter.display = "BoxPlot"` | [box-plot](../modules/box-plot.md) |
| `FunnelsQuery` | [funnel](../modules/funnel.md) |
| `RetentionQuery` | [retention](../modules/retention.md) |
| `StickinessQuery` | [stickiness](../modules/stickiness.md) |
| `LifecycleQuery` | [lifecycle](../modules/lifecycle.md) |
| `PathsQuery` | [paths](../modules/paths.md) |

## Tools

| Tool | Purpose |
|---|---|
| `posthog:query-trends` | Trends (count over time) |
| `posthog:query-funnel` | Funnels |
| `posthog:query-retention` | Retention |
| `posthog:query-stickiness` | Stickiness |
| `posthog:query-lifecycle` | Lifecycle |
| `posthog:query-paths` | Paths |
| `posthog:query-trends-actors` | Users behind a trend bucket (trends source only) |
| `posthog:execute-sql` | Existing SQL insights and custom analysis |
| `posthog:read-data-schema` | Events, properties, sample values |
| `posthog:insight-get`, `insight-query`, `insight-create` | Fetch, run, save an insight |
| `posthog:feature-flag-get-all`, `experiment-list`, `annotations-list`, `annotation-create` | Known changes; record a finding |
| `posthog:query-error-tracking-issues-list`, `query-logs` | Errors and logs |
| `posthog:query-session-recordings-list`, `session-recording-get` | Recordings |
| `posthog:cohorts-list`, `cohorts-create` | Cohorts |

## Operation mapping

| Operation | PostHog |
|---|---|
| `series` | `query-trends` |
| `breakdown` | `query-trends` with `breakdownFilter` (note the `breakdown_limit`: a limited result is truncated, so also fetch the aggregate) |
| `compare` | `compareFilter: {"compare": true}` on Trends and Stickiness. Other kinds: run two equal-length date ranges |
| `changes` | `feature-flag-get-all` (`updated_at`), `experiment-list` (`start_date`/`end_date`), `annotations-list` (`date_marker`), `git log` if the repo is reachable |
| `errors`, `logs`, `sessions` | the query tools above |
| `schema` | `read-data-schema` with `kind`: `events`, `event_properties` (+ `event_name`), `entity_properties` (`entity: "person"`), `event_property_values` (+ `event_name`, `property_name`) |

## Query templates

Trends with a breakdown (also run the same query without `breakdownFilter` to get the aggregate for `attribution.py --total`):
```json
posthog:query-trends
{
  "kind": "TrendsQuery",
  "dateRange": { "date_from": "-30d" },
  "interval": "day",
  "series": [{ "kind": "EventsNode", "event": "$pageview", "math": "dau" }],
  "breakdownFilter": { "breakdowns": [{ "property": "plan", "type": "event" }], "breakdown_limit": 10 }
}
```
Related-metrics sweep (one multi-series query):
```json
posthog:query-trends
{ "kind": "TrendsQuery", "dateRange": { "date_from": "-30d" }, "interval": "day",
  "series": [
    { "kind": "EventsNode", "event": "$pageview", "math": "total" },
    { "kind": "EventsNode", "event": "user signed up", "math": "total" } ] }
```
Funnel (run twice with equal-length ranges, for example `-7d` and `-14d` to `-7d`):
```json
posthog:query-funnel
{ "kind": "FunnelsQuery", "dateRange": { "date_from": "-7d" },
  "series": [ { "kind": "EventsNode", "event": "signed up" }, { "kind": "EventsNode", "event": "completed onboarding" } ],
  "funnelsFilter": { "funnelWindowInterval": 7, "funnelWindowIntervalUnit": "day" } }
```
Retention (`totalIntervals` must fit the date range):
```json
posthog:query-retention
{ "kind": "RetentionQuery", "dateRange": { "date_from": "-90d" },
  "retentionFilter": { "targetEntity": { "type": "events", "name": "$pageview" },
    "returningEntity": { "type": "events", "name": "$pageview" },
    "totalIntervals": 8, "period": "Week", "retentionType": "retention_first_time" } }
```
Lifecycle (no breakdown: run once per segment with `properties`, or set `lifecycleFilter.toggledLifecycles`):
```json
posthog:query-lifecycle
{ "kind": "LifecycleQuery", "dateRange": { "date_from": "-30d" }, "interval": "day",
  "series": [ { "kind": "EventsNode", "event": "$pageview" } ] }
```
Paths (no `compareFilter`: run two equal-length ranges):
```json
posthog:query-paths
{ "kind": "PathsQuery", "dateRange": { "date_from": "-7d" },
  "pathsFilter": { "includeEventTypes": ["$pageview"], "startPoint": "/home", "endPoint": "/checkout", "edgeLimit": 50 } }
```
Stickiness (no breakdown: run once per segment):
```json
posthog:query-stickiness
{ "kind": "StickinessQuery", "dateRange": { "date_from": "-30d" }, "interval": "day",
  "series": [ { "kind": "EventsNode", "event": "$pageview" } ] }
```
Actors behind a trend bucket:
```json
posthog:query-trends-actors
{ "kind": "InsightActorsQuery",
  "source": { "kind": "TrendsQuery", "dateRange": { "date_from": "2026-03-10", "date_to": "2026-03-10" },
              "series": [ { "kind": "EventsNode", "event": "$pageview", "math": "dau" } ] },
  "day": "2026-03-10" }
```
Box plot, per-segment quantiles (properties are loosely typed: cast; report `n`):
```sql
SELECT toStartOfDay(timestamp) AS day, properties.plan AS segment,
       quantiles(0.25, 0.5, 0.75, 0.9)(toFloat(properties.order_value)) AS q, count() AS n
FROM events
WHERE event = 'checkout_completed' AND timestamp >= now() - INTERVAL 30 DAY
GROUP BY day, segment
```
Box plot tail actors (`query-trends-actors` can't select by percentile; mirror with `< quantile(0.1)` for the lower tail):
```sql
SELECT distinct_id, max(toFloat(properties.order_value)) AS max_value
FROM events
WHERE event = 'checkout_completed' AND timestamp >= '2026-04-15 00:00:00' AND timestamp < '2026-04-16 00:00:00'
  AND toFloat(properties.order_value) > (
    SELECT quantile(0.9)(toFloat(properties.order_value)) FROM events
    WHERE event = 'checkout_completed' AND timestamp >= '2026-04-15 00:00:00' AND timestamp < '2026-04-16 00:00:00')
GROUP BY distinct_id ORDER BY max_value DESC LIMIT 50
```
Use `execute-sql` only when a typed tool can't express the question (ratios across events, warehouse joins, quantiles, regex).

## Known PostHog limits

- No `breakdownFilter` on box plot, lifecycle, stickiness and paths.
- No `compareFilter` on funnels, paths and retention.
- Actor drilldown only from a trends source. For funnels, take users present at step N-1 and absent at step N by diffing the two actor lists.
- Quality depends on instrumentation (flags, versions, annotations).

## Helper scripts and PostHog output

`scripts/compare_periods.py` and `scripts/attribution.py` read PostHog trend JSON (`results[].days/data`, optionally wrapped as `[{"type":"text","text":"..."}]`). Funnel, retention, paths, lifecycle, stickiness and box plot results are rejected with a clear message. For those, compare two equal-length windows in the playbook.
