# Lifecycle playbook

For "new users fell", "returning users crashed", "resurrecting stopped coming back". Run [preflight](../references/preflight.md) first.

1. **Which status moved:** new, returning, resurrecting or dormant.
2. **Segment** per status. Where the tool has no breakdown, run once per segment.
3. **Diagnose by status:**
   - **New-user drop:** find the first-session or signup event, then check where onboarding loses people (paths) and whether the acquisition-source mix changed.
   - **Returning-user drop:** the engagement events for that cohort. Zoom into a specific day if one stands out.
   - **Resurrecting drop:** usually external. Check re-engagement campaigns, email events and annotations.
4. **Identity.** A change in how users are identified moves new vs returning with no behaviour change.

Traps: reading a new-user surge as a retention problem.

## Contract
- **Inputs:** counts for each status per period.
- **Needs:** status counts; segment columns; acquisition-source data for the new-user check.
- **Outputs:** which status moved, status-specific diagnosis, limitations.
- **Stop:** only the new-user share moved and per-cohort behaviour is flat (composition; test as a hypothesis).
- **Sources:** Optional PostHog adapter: `query-lifecycle` (+ paths); manual status counts.
