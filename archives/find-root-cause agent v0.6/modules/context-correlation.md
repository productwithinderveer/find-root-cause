# Context correlation and validation

## Purpose

Turn company context into testable hypotheses, not conclusions. Run this module only after preflight has confirmed the metric movement and established onset, comparison window, definition and affected population as far as the evidence allows.

## Candidate selection

For each relevant context item assess:

1. **Temporal fit:** Did it begin before or at validated onset? Could the timing plausibly explain the observed shape, including a supported lag? A later change cannot explain initial onset, but may explain later worsening or recovery.
2. **Scope fit:** Does it affect the same product surface, platform, market, channel, plan, provider or user population?
3. **Mechanism fit:** Is there a credible path from the change to the metric component? State the predicted observable pattern before testing.
4. **Source quality:** Is it a direct system record, owner-maintained log, user note or secondary summary? A specific user note remains a lead unless independently corroborated.
5. **Discriminating test:** Is there an available check that could support or weaken the hypothesis and distinguish it from alternatives?

Prioritize no more than 3 context-derived candidates. Do not create a candidate merely because an event is nearby in time. Keep no more than 5 hypotheses total, including context-derived and data-derived candidates.

## Test leading candidates

For each candidate record:
- Context item and source.
- Predicted pattern if causal.
- Observed pattern.
- Contradictory evidence and alternatives.
- Status: Verified, Hypothesis or Unknown.
- Next evidence needed, if unresolved.

Use only tests that can materially change the conclusion and are supported by available data. Examples:

| Context type | Useful discriminating checks |
|---|---|
| Release / feature flag | Compare exposed vs unexposed users, versions, platforms, rollout cohorts; inspect errors and completion states |
| Tracking / schema change | Reconcile emitted events with backend/source-of-truth states; inspect event volume, schema, identity and timestamp changes |
| Campaign / targeting / budget | Compare affected campaign/channel populations, spend, impressions, traffic quality and downstream conversion; separate volume from rate effects |
| Pricing / policy / operations | Compare affected vs unaffected plans, markets, cohorts and effective dates; inspect step-level fallout and operational records |
| Incident / provider / infrastructure | Align incident intervals with latency, errors, availability and affected dependencies; check recovery after resolution |
| Experiment | Verify assignment, exposure, sample balance, eligibility, ramp timing and guardrail metrics before attributing an effect |

## Reject or deprioritize

Deprioritize a candidate when:
- it began after initial onset and no plausible delayed/backdated mechanism exists;
- affected scope does not overlap the metric population;
- its predicted pattern is absent in sufficiently complete, comparable data;
- a stronger competing explanation accounts for the evidence better.

Do not call a candidate ruled out if its predicted pattern could not be tested. Use Unknown or Hypothesis and state the missing evidence.

## Guardrails

- Temporal proximity is not causality.
- A release note proves that a change was recorded, not that it caused the metric movement.
- User-provided context is not independently verified merely because it is specific.
- Verify rollout and exposure; "shipped" does not mean all users received the change.
- Do not let context override contradictory analytics or source-of-truth evidence.
- Preserve initial onset separately from later deterioration/recovery.
- Context changes investigation priority, not the evidence standard or verdict threshold.

## Reporting

Mention only the most decision-relevant context items (normally up to 3). For each, state why it fits or does not fit based on timing, scope and mechanism. Label it under the existing evidence standards. Identify the first diagnostic action that best separates leading explanations. State which context sources were checked and any material coverage gap; do not imply unsearched systems had no relevant changes.
