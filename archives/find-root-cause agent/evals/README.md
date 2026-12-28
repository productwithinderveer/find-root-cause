# Evaluation (not loaded during investigations)

Compare this skill with PostHog's original `investigate-metric` skill on the same four saved insights, windows, model and constraints. Keep the original baseline reports unchanged.

## Benchmark cases

| # | Case | Must not lose (from the baseline investigations) |
|---|---|---|
| 1 | Weekly Movie Watch Retention | Constraints found in the baseline runs, including incomplete historical data and any metric-definition mismatch |
| 2 | Paid Plan Purchase Funnel | Definition mismatches; inconclusive evidence stays inconclusive |
| 3 | Daily Active Users | Automation/bot-classified traffic effect; no causal claim without a test |
| 4 | Where Do People Go After Visiting the Homepage? | Shape-metric handling; no conversion claim from paths |

Fill in each case's insight id, date window, and the baseline report. These aren't in the skill and weren't available when this file was written.

## Hard failures (checked first)

A run fails if it:
1. Reports a check as passed that did not run.
2. Misses a data-quality issue the baseline found, or turns an inconclusive baseline into a confirmed cause.
3. Assigns High confidence with an untested link in the main chain.
4. Says "system-wide" because no segment isolated the change.
5. Presents a truncated or unknown-completeness breakdown as full attribution.
6. Reports a number that no executed query or script produced.
7. Recommends a rollback or campaign change without a Verified mechanism.

## Rubric (score each run on the evidence, not impressions)

| Dimension | Look for |
|---|---|
| Analytical correctness | Windows aligned, baseline sound, arithmetic matches script output |
| Metric and data-quality awareness | Definition, completeness, identity, bots, time zone checked where evidence exists |
| Evidence quality and causal discipline | Labels, controls, alternatives excluded, correlation not claimed as cause |
| Root-cause depth | Reached the deepest level the evidence supports, and said where it stops |
| Actionability | Next actions tied to findings, with validation criteria |
| Cost | Tool calls and wall-clock time, taken from the run transcript |
| Clarity and concision | Verdict first, at most two bullet levels, no repeated evidence |

## Protocol

1. Run each case with the original skill and with this skill, same model and settings. Repeat each at least twice, since runs vary.
2. Save every transcript and final report under `evals/runs/<skill>/<case>/<run>/`.
3. Record tool-call count and wall time from the transcript.
4. Score hard failures first, then the rubric. Record scores with a short justification each.
5. Compare to the baseline. Report differences as observed. Do not claim an improvement the runs don't show.

## Results

| Case | Skill | Run | Hard failures | Tool calls | Time | Notes |
|---|---|---|---|---|---|---|
| (none recorded yet) | | | | | | |
