# Trend / count playbook

For "DAU dropped", "revenue spiked", "clicks fell after the release". Run [preflight](../references/preflight.md) first, then the investigation loop. These are the trend-specific checks.

1. **Events vs unique users vs frequency.** Stable users with falling events means per-user frequency or the fire condition changed. Falling users with stable events means a smaller, more active group. State which one the metric is.
2. **Decompose** the series: which part moved ([decomposition](../references/decomposition.md))?
3. **Localise.** Break down by the dimensions the hypotheses point to ([analysis methods](../references/analysis-methods.md)). Pull the aggregate alongside to check completeness. If nothing isolates the change, localisation is Unknown.
4. **Pipeline neighbours.** If the event sits in a pipeline, sweep parent and sibling events in one query.
5. **Affected users.** Take the actors behind the anomalous bucket or the moved segment. For UI-shaped drops, look at a few recordings from that segment.
6. **User mix.** Check lifecycle (new, returning, resurrecting, dormant). If the change sits in one status (new users didn't arrive, dormant users didn't resurrect), the user mix changed rather than per-user behaviour.

Traps: a weekend dip read as a regression; % change on a small segment; a count that fell because the population changed.

## Contract
- **Inputs:** metric series, grain, dimension columns, definition.
- **Needs:** enough comparable periods for a baseline (otherwise `insufficient history`); dimension columns for step 3; user-level data for steps 5-6.
- **Outputs:** labelled findings, limitations, next actions.
- **Stop:** preflight says no regression or data-quality issue; or the remaining hypotheses can't be tested with the data available.
- **Sources:** Optional PostHog adapter: `query-trends` (+ actors, lifecycle); manual CSV with dimension columns (steps 5-6 `not available`).
