# Funnel playbook

For "conversion fell", "drop-off increased at step X". Run [preflight](../references/preflight.md) first. Use the funnel's conversion window as the lag when checking for an incomplete bucket, and check for step-definition changes (an event renamed within a step).

1. **Which step regressed.** Compare the funnel over two equal-length windows, step by step. Most tools can't compare funnels directly.
2. **Entries or completions.** Steady entries with falling completions point to that step. Falling entries point upstream. Check conversion at the step as completions ÷ entries. Did the numerator or the denominator move?
3. **Localise** the regressed step by segment, with mix vs rate ([analysis methods](../references/analysis-methods.md)). A traffic-mix change can lower overall conversion while each source's conversion is unchanged.
4. **Who dropped off.** Take users present at step N-1 and absent at step N.
5. **What they do instead.** Paths from step N-1 to anywhere other than step N show where users go.
6. **Errors on that surface.** Filter errors and logs to the surface where step N lives. Apply the timing, mechanism and overlap test.

Traps: changing the funnel definition between windows; reading an incomplete latest bucket as a regression.

## Contract
- **Inputs:** per-step counts for two equal-length windows; conversion window.
- **Needs:** step-level counts; segment columns for step 3; user-level data for steps 4-5.
- **Outputs:** the regressed step, entries-vs-completions finding, segment attribution, limitations.
- **Stop:** no step moved beyond what history predicts. If a bucket is incomplete, exclude it from like-for-like comparisons or label it explicitly. Continue only with a bounded check of valid complete periods or relevant completeness metadata when that check could materially change the verdict; otherwise stop behavioral attribution for the invalid window and report the limitation.
- **Sources:** Optional PostHog adapter: `query-funnel` (+ actors diff, paths); manual per-step counts (steps 4-5 `not available`).
