# Cause library

Each family lists confirming and disconfirming checks. Rank with [investigation policy](investigation-policy.md).

## Product-side

- **Release / deploy / flag rollout.** Confirm: shift concentrated in one version or flag value; flag breakdown separates exposed from control. Disconfirm: affected and unaffected versions move together. Action: pause or revert; annotate.
- **Marketing / traffic-source shift.** Confirm: source or campaign mix change; overall count can stay stable while conversion moves, so break conversion down by source. Disconfirm: same drop inside every source.
- **Cohort / lifecycle shift.** Confirm: new-user share up, per-cohort behaviour unchanged. Split the metric per lifecycle status.
- **Platform / device / browser / geo.** Confirm: one dimension value carries the delta. Disconfirm: the control platform moved too.
- **Seasonality / calendar.** Confirm: same pattern in prior cycles.

## Measurement-side

- **Tracking regression.** Confirm: users stable, events down; adjacent event stable; SDK or version concentration.
- **Upstream data / pipeline.** Confirm: freshness lag, row-count or schema change at the source. Testable in this playbook (PostHog could only flag it).
- **Metric definition change.** Confirm: definition or filter edited near onset.
- **Bot / automation traffic.** Confirm: share of automation- or bot-classified traffic moved, or its classification or filter changed. Disconfirm: the change persists with that traffic excluded.
- **Identity change.** Confirm: unique users, funnel or retention moved without a matching move in events. Cause: identification scheme, merges or resets changed.
- **Time zone / boundary.** Confirm: the shift matches a DST change or a bucket boundary change.
- **Ingestion delay or outage.** Confirm: gaps or lag across unrelated events.
- **Incomplete history.** Confirm: the baseline period predates the event or the data source.

## Infra / external

- **Rate limit / upstream outage.** Confirm: error surge passing timing, mechanism and overlap checks.
- **Third-party / partner change.** Confirm: partner-specific segment moved while internal systems are clean.
- **Competitor / market event.** Weak by default. Needs external evidence.

## Process / systemic

- **Policy, pricing or rule change** not logged as a release.
- **Config or control-parameter change:** budgets, caps, schedules, thresholds.
- **Ownership or handoff gap:** nobody owned a job, a check or an alert.
- **Control-loop bug:** feedback delay, wrong window, last-interval edge case. Confirm: oscillation, repeating period, errors concentrated at a time boundary. No playbook yet; see `docs/future/control-loop.md`.
- **Detection gap:** cause existed earlier than it was noticed. Record the delay between onset and detection.

## Common traps

- Treating a correlated segment as the cause without the mix vs rate check.
- Ranking by % change on tiny segments.
- Calling an incomplete last bucket a regression.
- Stopping at the first cause that fits when it explains only part of the delta.
- Trusting an A/B result without SRM.
- Reporting an error spike without a mechanism.
- Hiding what wasn't checked.
