# Thresholds and methods

What `scripts/compare_periods.py` and `scripts/attribution.py` implement, and the values they use. All defaults are starting points, not statistical rules. **Until calibrated against the benchmarks, a threshold may flag something but must not decide the verdict alone.**

## Anomaly detection (`compare_periods.py`)

| Situation | Method |
|---|---|
| >= 4 comparable baseline periods, MAD > 0 | Robust z: `(x - median) / (1.4826 * MAD)`. Outside at `\|z\| >= 3`; two consecutive points at `\|z\| >= 2` in the same direction also count |
| MAD = 0 | Standard deviation; if also 0, Poisson (counts) |
| Sparse counts (median < 5) | Poisson |
| 2 to 3 periods | Min/max band with 10% tolerance (PostHog's method) |
| < 2 periods | `insufficient history`. No verdict |
| Constant rate series | `no variance history`: a difference is reported but not called significant |
| Baseline median = 0 | No percentage. Absolute change only |

- **Baseline:** comparable periods (same weekday, or weekday-hour for hourly) strictly before `--onset`, last 8 by default.
- **Window:** `--onset` to `--end`. Without `--onset` the window is the trailing `--recent` points and the output says it is not anchored.
- **Partial bucket:** excluded when its end is later than `--now` (UTC). A final bucket far below baseline is flagged "possibly partial".
- **Gaps:** reported, not treated as zero unless `--missing zero`.
- **Invalid values:** dropped and counted.

## Attribution (`attribution.py`)

- Rank by signed contribution (change in the segment), not %. Display limit only, no cutoff.
- Completeness needs an aggregate (`--total`). Below 95% coverage the result is marked incomplete. Without an aggregate it is `unknown`.
- Offsetting check (PostHog's heuristic): aggregate change under 5% while the largest segment move is over 2x the aggregate change.
- Mix vs rate uses the midpoint method and verifies the parts sum to the total change.

## Not implemented

Confidence intervals for rates, minimum-detectable-change, and trend-adjusted baselines. For rates, use the actual numerator and denominator of each period (for example in SQL) and state the method. An interval that spans zero means "not distinguishable at this sensitivity", not "no change".

## Wording

- "Within range" does not prove nothing changed.
- "Outside range" does not identify a cause.
- Report absolute numbers next to percentages, and the method and fallbacks used.
