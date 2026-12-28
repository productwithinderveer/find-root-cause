# Box plot / distribution playbook

For a numeric property per bucket (latency, order value) where the metric is a distribution. Run [preflight](../references/preflight.md) first. Box plots can't take a breakdown in PostHog, so segmenting goes through parallel series or SQL (see the adapter).

1. **Which statistic moved.**
   - Median moved: behaviour change in the middle of the population.
   - IQR widened: a new slow or fast segment appeared.
   - IQR narrowed: a tail was removed (feature gate, rate limit, outage).
   - Outliers changed: toggle outlier exclusion. If the shift disappears it is tail-driven. If it persists, the bulk moved.
   - Mean and median diverge: skew changed.
2. **Segment** with per-segment quantiles. Report `n` with every quantile. Quartiles on small `n` are noisy.
3. **Measurement vs composition.** Before concluding, compare the segment with its pre-anomaly baseline and split mix from rate ([analysis methods](../references/analysis-methods.md)). If two dimensions are elevated, cross-tab.
4. **Tail drilldown.** Pull the actors above the p90 (or below the p10) for the window. Look at sessions for UI-shaped shifts.
5. **Truncated distribution.** Did a failure mode cut a tail (timeouts removing the slow tail, a validation error blocking large orders)? Apply the timing, mechanism and overlap test.
6. **Composition.** A mix change (more free-tier users) can lower p75 with no behaviour change. Check lifecycle.

Traps: properties are loosely typed (cast before computing); tail-driven and bulk shifts need different next steps.

## Contract
- **Inputs:** per-bucket quantiles (min, p25, median, mean, p75, max) and `n`.
- **Needs:** `n` per cell; quantiles with and without outliers if available; user-level values for step 4.
- **Outputs:** which statistic moved, tail vs bulk, segment and composition finding, limitations.
- **Stop:** the shift is within quantile uncertainty at the observed `n`.
- **Sources:** Optional PostHog adapter: `query-trends` (BoxPlot display) + `execute-sql`; manual quantile exports (step 4 `not available`).
