# Preflight: is there a real, measurable change?

Run once, before broad cause analysis. Validate the metric and the source-specific data needed to interpret it; then apply the stop/continue gate below. Run only checks that apply to this metric and that the available evidence supports. Log each as `ran`, `not available`, or `skipped (reason)`. A check that did not run is never reported as passed. Shared rules here are platform-agnostic; use the source adapter for implementation details.

## A. Metric and definition

1. **State the definition.** Event or events, numerator and denominator, filters, unique vs total, time zone, attribution or conversion window.
2. **Semantics.** Say which of these the metric is, and do not switch mid-investigation: event volume, unique users, sessions, conversion rate, retention, revenue or a ratio. A change in volume can coexist with a flat user count (frequency changed) or flat conversion.
3. **Definition mismatch.** Compare the user's description, the saved insight or query, and any data supplied. A mismatch (different event, filter, window, or "users" vs "events") is a finding, not a detail.

## B. Completeness and timing

4. **Incomplete bucket or immature cohort.** Latest bucket is younger than the conversion or retention lag. Tells: a uniform drop across segments, stable first-step volume, prior bucket on baseline. Fix: end the range one lag earlier. `compare_periods.py` excludes a bucket that has not finished.
5. **History.** Enough comparable periods before the onset? When did data collection or the event itself start? Too little history means "insufficient history", not "normal".
6. **Gaps and delays.** Missing or irregular intervals, late-arriving data, or a source-wide data cutoff. For event analytics, a gap across unrelated event types can indicate a collection/ingestion issue; for files, SQL, and warehouses, use the equivalent source-specific coverage and freshness checks. Do not assume that zero rows means zero real-world activity.
7. **Time zone and boundaries.** Bucket boundaries in the source's project time zone vs the data's. DST shifts. Inputs with offsets are converted to UTC and flagged.

## C. Measurement changes

8. **Schema and tracking.** Event renamed or deprecated, property changed, filter edited, SDK or app version change. Tells: events fell but unique users are stable; an adjacent event stayed stable while the target fell; the drop is concentrated in one version.
9. **Identity.** Changes in how users are identified (anonymous to identified, merges or resets, new ID scheme). They change unique-user counts, funnels and retention without any behaviour change.
10. **Traffic classification.** Bot or automation traffic (and filters that classify it), internal or test traffic. Check whether the share of such traffic moved and whether the metric includes it.
11. **Pipeline and source integrity.** For warehouse-backed metrics: freshness, row counts, schema or view changes, duplicates. For CSV/XLSX: date coverage, missing values, duplicate rows, schema consistency, and whether the supplied extract covers the intended period. For logs or alerts: source coverage and timestamp continuity. Select only checks relevant to the source and question.
12. **Experiments.** If an A/B test is involved, check sample ratio mismatch before trusting results.

## D. Confirm and quantify the change

13. **Baseline aligned to the anomaly.** Use comparable periods strictly before the onset (same weekday or hour). Do not let the anomaly period contaminate the baseline. Run `scripts/compare_periods.py --onset ...`.
14. **Variance and seasonality.** Is the movement outside what history predicts? Report the method, the baseline periods used, and any fallback.
15. **Quantify.** Baseline, current, absolute change, % change (not defined for a zero baseline), start of the window.

## Stop/continue gate

Apply the rule to the specific conclusion being investigated; do not treat it as a global shutdown.

- **Suspected source-wide cutoff or freshness gap:** perform one bounded independent confirmation using a different event/type/query or source check where available. If confirmed, stop broad behavioral attribution because the observed zeros do not establish zero real-world activity. Continue only checks that can diagnose the cutoff (for example, source-side delivery, ingestion, pipeline freshness, file extract completeness, or query coverage). If independent confirmation is unavailable, label the cutoff Unknown rather than confirmed.
- **Incomplete or immature window:** exclude it from a like-for-like comparison or label it explicitly; do not compare it as a complete period.
- **Automation-only or bot-classified sample:** do not infer human behavior from that sample. Continue only if a valid human-traffic slice can be established or the question is specifically about automation traffic.
- **Missing or invalid denominator:** report supported counts, but do not report conversion rates, path shares, or normalized rates without a valid denominator matching the population and window.
- **Other source types:** apply equivalent checks only when the issue is supported by the source and would invalidate the conclusion. Do not apply PostHog-specific event, bot, or ingestion assumptions to unrelated data.

If a gate invalidates one line of interpretation, preserve any other analysis that remains valid. Record the gate result and why broader checks were continued or skipped.

## Verdict

Choose one. It leads the report.

| Verdict | Means | Then |
|---|---|---|
| **Data-quality issue** | A measurement problem explains or may explain the movement | Report it. Investigate behaviour only if the user wants and the issue doesn't invalidate the data |
| **No regression detected** | Within the range history predicts, at the sensitivity available | Report it with the sensitivity caveat. Stop |
| **Regression confirmed** | Outside the range, and no data-quality issue found | Continue to the investigation loop |
| **Inconclusive** | Not enough or not comparable data to decide | State what would settle it. Ask only if the answer could change the verdict |

"No regression detected" is not proof that nothing changed. History limits sensitivity.

## Reuse and freshness

The series used here feeds decomposition and segmentation; reuse it instead of re-querying the same metric, filters, window, grain, and breakdown. Run a new analytical query only when the existing result cannot answer the question, the required slice differs, or freshness is explicitly required. Re-fetching unchanged schemas or project metadata is not a substitute for refreshing analytical data, and a fresh tool invocation does not prove server-side caching was bypassed. Reuse stable metadata within the run when appropriate, but independently verify the metric definition and data coverage for each investigation.
