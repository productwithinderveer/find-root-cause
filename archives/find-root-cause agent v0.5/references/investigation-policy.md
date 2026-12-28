# Investigation policy

How to investigate after [preflight](preflight.md). The aim is to test competing explanations with as few calls as it takes, not to sweep every check. Preflight gates take precedence: if data quality invalidates a behavioral interpretation, stop broad cause hunting and continue only checks that can diagnose the data-quality issue or answer a still-valid question.

## 1. Loop

Follow this order: (a) validate the metric definition and source coverage; (b) confirm the change and window validity; (c) apply the preflight stop/continue gate; (d) test prioritized hypotheses only if the target behavior is interpretable; (e) report supported findings and gaps. The gates are shared policy, while the actual checks must match the source adapter and metric module.

1. **Quantify and decompose** the metric ([decomposition](decomposition.md)) and classify the shape ([shape-classification](shape-classification.md)). Reuse the preflight series.
2. **List at most 5 hypotheses.** Sources: the shape, the decomposition, context leads, the [cause library](cause-library.md). For each:
   - statement and label (Hypothesis at first),
   - *if true:* the specific pattern expected (where, when, how large),
   - *if false:* what would disprove it,
   - the test, and its cost (queries, access needed).
3. **Pick the next test.** Prefer the test with the highest `impact × information gain ÷ cost`.
   - Impact: how much of the change the hypothesis could explain.
   - Information gain: how well the test separates it from the other hypotheses.
   - Cost: queries, time, access.
   Rank qualitatively. Ties go to the cheaper test.
4. **Run it.** Update labels. Log the check. Re-rank. If a test needs context that can't be retrieved, apply the targeted-question rule ([input-and-context](input-and-context.md)) or mark it Unknown.
5. Repeat until a stop rule applies.

## 2. Conditional checks

| Check | Run when | Skip when |
|---|---|---|
| Segment breakdown | A component moved and a hypothesis predicts concentration | The change is already explained or excluded by a cheaper test |
| Related-metrics sweep | The metric sits in a pipeline, tracking is suspected, or the onset is unclear | The metric is standalone and measurement is clean |
| Known changes (flags, releases, history) | Step change near onset, or a segment points to a version or platform | Gradual drift with no discrete trigger |
| Interval zoom | The shape is unclear | The shape is already classified |
| Actors and recordings | A UI-shaped hypothesis survives and a segment is isolated | Volume or tracking explanations remain |
| Errors and logs | A hypothesis predicts a failure with a mechanism | No mechanism links an error to this metric |
| Lifecycle / cohort mix | Engagement or volume changed and a user-mix change is plausible | The change is within one stable cohort |

## 3. Reuse and call efficiency

Keep a short check ledger: question, source, metric/filters, window, grain, breakdown, result summary, status, and whether the result is fresh or reused.
- Before any query or discovery call, check whether an existing result or documented tool contract answers the need.
- Reuse stable schemas, project metadata, and tool instructions within a run when they remain valid. Re-fetch them only when access, configuration, version, or query construction makes them material.
- Reuse analytical results only when source, metric definition, population, filters, window, grain, and breakdown match and freshness requirements are satisfied. A different question, mismatched scope, or required fresh result warrants a new query.
- Batch independent calculations or measures when the adapter or script supports it and the inputs share the required scope. Keep each result separately labelled; do not combine unlike populations, windows, filters, definitions, or denominators. Preserve separate queries when a tool requires them or batching would lose needed detail.
- A breakdown does not replace the aggregate. Check for truncation before summing segments.
- Prefer one multi-series query over several when it returns the same required evidence reliably.
- Modules point to shared checks (preflight, analysis methods). Do not repeat them.
- Distinguish a fresh tool invocation from a verified cache bypass; do not claim cache bypass unless the tool reports it.
- If a call fails, retry only after identifying a changed parameter, corrected input, or plausible transient failure; do not repeat an identical failed call without a reason.

## 4. Stop rules

Stop and report when any applies:

| Rule | Result |
|---|---|
| Preflight finds no regression or cannot decide | Report that verdict and stop broad cause hunting |
| A source-wide cutoff or freshness gap is independently confirmed and invalidates behavioral interpretation | Report the data-quality verdict; continue only targeted diagnostics of the cutoff, not broad behavior attribution |
| The only available sample is automation/bot-classified and the question concerns human behavior | Report human behavior as Unknown; continue only if a valid human slice or a directly relevant data-quality diagnosis is available |
| A required denominator is missing or invalid | Report counts only; skip rates/shares and checks that depend on an invalid rate |
| Top hypothesis is Verified, at least one alternative is excluded, and the rest can't explain a material part of the change | Confirmed finding |
| The tests that would separate the remaining hypotheses are unavailable | Unknown, with gaps and what data would settle it |
| Two consecutive tests changed no label and no ranking | Diminishing returns. Report with the current labels |
| Query budget reached (default 12, to be calibrated on the benchmarks) | Report with remaining gaps |

Never stop at "no segment isolates it" and call the cause system-wide. Record localisation as Unknown. When data is valid and the behavior signal is interpretable, test the highest-value remaining hypotheses (measurement, composition, untested dimensions, deploy, infra, pricing) one at a time. Do not run broad segmentation, recordings, error, flag, or experiment checks after an invalidating gate unless a specific check can diagnose that issue or test a still-valid hypothesis.

## 5. Hypotheses as chains

Where it helps, write a hypothesis as a chain: trigger, mechanism, intermediate effect, metric effect. Label each link. A chain with an untested link is a Hypothesis overall. Note secondary effects: what else the cause moved, and whether it feeds back into the metric.

## 6. Ranking

Order by label first (Verified, then Hypothesis, then Unknown), then by the share of the change explained, then by independent supporting signals. Report at most 3 hypotheses in the main report. Others go in the appendix.
