# Preflight: is there a real, measurable change?

Run once, before looking for causes. Run only the checks that apply to this metric and that the available evidence supports. Log each as `ran`, `not available`, or `skipped (reason)`. A check that didn't run is never reported as passed.

## A. Metric and definition

1. **State the definition.** Event or events, numerator and denominator, filters, unique vs total, time zone, attribution or conversion window.
2. **Semantics.** Say which of these the metric is, and do not switch mid-investigation: event volume, unique users, sessions, conversion rate, retention, revenue or a ratio. A change in volume can coexist with a flat user count (frequency changed) or flat conversion.
3. **Definition mismatch.** Compare the user's description, the saved insight or query, and any data supplied. A mismatch (different event, filter, window, or "users" vs "events") is a finding, not a detail.

## B. Completeness and timing

4. **Incomplete bucket or immature cohort.** Latest bucket is younger than the conversion or retention lag. Tells: a uniform drop across segments, stable first-step volume, prior bucket on baseline. Fix: end the range one lag earlier. `compare_periods.py` excludes a bucket that has not finished.
5. **History.** Enough comparable periods before the onset? When did data collection or the event itself start? Too little history means "insufficient history", not "normal".
6. **Gaps and delays.** Missing or irregular intervals, late-arriving data, an ingestion outage (a gap across unrelated events).
7. **Time zone and boundaries.** Bucket boundaries in the source's project time zone vs the data's. DST shifts. Inputs with offsets are converted to UTC and flagged.

## C. Measurement changes

8. **Schema and tracking.** Event renamed or deprecated, property changed, filter edited, SDK or app version change. Tells: events fell but unique users are stable; an adjacent event stayed stable while the target fell; the drop is concentrated in one version.
9. **Identity.** Changes in how users are identified (anonymous to identified, merges or resets, new ID scheme). They change unique-user counts, funnels and retention without any behaviour change.
10. **Traffic classification.** Bot or automation traffic (and filters that classify it), internal or test traffic. Check whether the share of such traffic moved and whether the metric includes it.
11. **Pipeline.** For warehouse-backed metrics: freshness, row counts, schema or view changes, duplicates.
12. **Experiments.** If an A/B test is involved, check sample ratio mismatch before trusting results.

## D. Confirm and quantify the change

13. **Baseline aligned to the anomaly.** Use comparable periods strictly before the onset (same weekday or hour). Do not let the anomaly period contaminate the baseline. Run `scripts/compare_periods.py --onset ...`.
14. **Variance and seasonality.** Is the movement outside what history predicts? Report the method, the baseline periods used, and any fallback.
15. **Quantify.** Baseline, current, absolute change, % change (not defined for a zero baseline), start of the window.

## Verdict

Choose one. It leads the report.

| Verdict | Means | Then |
|---|---|---|
| **Data-quality issue** | A measurement problem explains or may explain the movement | Report it. Investigate behaviour only if the user wants and the issue doesn't invalidate the data |
| **No regression detected** | Within the range history predicts, at the sensitivity available | Report it with the sensitivity caveat. Stop |
| **Regression confirmed** | Outside the range, and no data-quality issue found | Continue to the investigation loop |
| **Inconclusive** | Not enough or not comparable data to decide | State what would settle it. Ask only if the answer could change the verdict |

"No regression detected" is not proof that nothing changed. History limits sensitivity.

## Reuse

The series used here feeds decomposition and segmentation. Don't re-query it.
