# Investigation policy

How to run the investigation after [preflight](preflight.md) returns "Regression confirmed". The aim is to test competing explanations with as few calls as it takes, not to sweep every check.

## 1. Loop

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

## 3. Reuse

Keep a short list of queries run: metric, filters, window, grain, breakdown, result summary.
- Before any query, check whether an existing result answers it.
- A breakdown does not replace the aggregate. Check for truncation before summing segments.
- Prefer one multi-series query over several.
- Modules point to shared checks (preflight, analysis methods). Do not repeat them.

## 4. Stop rules

Stop and report when any applies:

| Rule | Result |
|---|---|
| Preflight finds a data-quality issue, no regression, or can't decide | Report that verdict |
| Top hypothesis is Verified, at least one alternative is excluded, and the rest can't explain a material part of the change | Confirmed finding |
| The tests that would separate the remaining hypotheses are unavailable | Unknown, with gaps and what data would settle it |
| Two consecutive tests changed no label and no ranking | Diminishing returns. Report with the current labels |
| Query budget reached (default 12, to be calibrated on the benchmarks) | Report with remaining gaps |

Never stop at "no segment isolates it" and call the cause system-wide. Record localisation as Unknown. Then test the remaining hypotheses (measurement, composition, untested dimensions, deploy, infra, pricing) one at a time.

## 5. Hypotheses as chains

Where it helps, write a hypothesis as a chain: trigger, mechanism, intermediate effect, metric effect. Label each link. A chain with an untested link is a Hypothesis overall. Note secondary effects: what else the cause moved, and whether it feeds back into the metric.

## 6. Ranking

Order by label first (Verified, then Hypothesis, then Unknown), then by the share of the change explained, then by independent supporting signals. Report at most 3 hypotheses in the main report. Others go in the appendix.
