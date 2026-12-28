# Stickiness playbook

For "DAU/MAU dropped", "sessions per week fell", "engagement decayed". Run [preflight](../references/preflight.md) first.

1. **Segment.** Compare stickiness per segment side by side.
2. **Low-stickiness segment.** Look at its key engagement event, then its actors, then a few sessions.
3. **What sticky users do.** Compare candidate core events between a sticky and a non-sticky cohort. Events where they diverge drive stickiness.
4. **Cohort mix.** Did a growing low-intent cohort lower the average? Compare each cohort with its own history, not only with the aggregate.

Traps: averaging stickiness across cohorts with very different tenure.

## Contract
- **Inputs:** distribution of users by active days, per segment and period.
- **Needs:** per-segment distributions; sticky and non-sticky cohorts for step 3.
- **Outputs:** low-stickiness segment, divergent behaviours, cohort-mix finding.
- **Stop:** the average moved only because cohort mix changed.
- **Sources:** Optional PostHog adapter: `query-stickiness` (+ trends, actors, cohorts); manual distribution exports.
