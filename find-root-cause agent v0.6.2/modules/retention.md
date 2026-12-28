# Retention playbook

For "week-1 retention regressed", "March cohort isn't coming back". Run [preflight](../references/preflight.md) first. For retention it matters most that the number of intervals fits the date range, and that the newest cohort has not had its full window. Mark it partial, not regressed.

1. **Isolate the cohort.** Compare the affected cohort or cohorts with prior baselines, using the same definition.
2. **Event or users.** Is the activity event itself down, or is the cohort doing less of it? Run the activity event for the affected cohort.
3. **Split the dropout.** Never retained (new users who didn't return) vs lost later (returning users who churned).
4. **Cohort composition.** Did the acquisition mix change (source, plan, geography, identification)? A mix shift can lower retention without a behaviour change ([analysis methods](../references/analysis-methods.md)).
5. **Segment and control.** Use the shared methods.

Traps: comparing cohorts defined by different "first event" rules; reading an immature cohort as a regression; identity changes that make returning users look new.

## Contract
- **Inputs:** cohort retention matrix, period, cohort definition.
- **Needs:** matrix covering the compared cohorts; acquisition attributes for step 4.
- **Outputs:** affected cohorts, partial vs real, dropout split, composition finding.
- **Stop:** the affected cohort is immature.
- **Sources:** Optional PostHog adapter: `query-retention` (+ cohorts, lifecycle); manual cohort matrix (event-level splits `not available`).
