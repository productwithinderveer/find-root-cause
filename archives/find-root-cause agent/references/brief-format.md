# Report format

Concise, quantified and immediately usable by a PM, analyst, engineer or founder.

## Rules

- Hierarchical bullets, **at most two levels**. No long paragraphs.
- Every number has its comparison (vs what, over what period) and a unit.
- State each finding once. Don't repeat evidence between sections.
- Main report: at most 3 hypotheses and the evidence that matters. Put the rest in the appendix.
- Label findings Verified / Hypothesis / Unknown ([evidence-standards](evidence-standards.md)).
- Don't force a root cause. If only a symptom, a localisation, or a correlation is supported, say the cause is unknown.
- Recommendations depend on the demonstrated mechanism. Don't recommend a rollback, a campaign change or a product change without a Verified mechanism. Without one, recommend the next test.

## Template

```
## Verdict
- Regression confirmed | No regression detected | Inconclusive | Data-quality issue

## Metric and impact
- <metric>: <baseline> → <current> (<abs change>, <% change>) over <window>
  - <definition or scope note if it matters>

## Primary finding
- <best-supported explanation> [Verified | Hypothesis]
- or: Cause unknown. <what is Verified: symptom/localisation> [Unknown]

## Evidence
- <quantified observation and comparison>
- <quantified observation and comparison>

## Confidence
- <High | Medium | Low>: <evidence quality; competing explanations still open>

## Next actions
- <specific action> → validate by: <criterion>
- <specific action> → validate by: <criterion>

## Remaining gaps
- <only unknowns that could change the conclusion, and what would settle each>
```

## Appendix (optional, only when useful)

- Check log: what ran, what didn't, and why
- Queries and script outputs used
- Other hypotheses and why they were excluded or remain open
- Context items considered: date, offset from onset, scope match, status
- Data-quality notes and assumptions

## Verdict wording

- **Regression confirmed:** outside the history-based range with no data-quality issue found. It says nothing about cause.
- **No regression detected:** within range at the available sensitivity.
- **Data-quality issue:** the measurement explains or may explain the movement.
- **Inconclusive:** not enough or not comparable data.

## Next actions

Each action ties to a finding and has a validation criterion.
- Verified mechanism: the fix or mitigation, then "metric returns to baseline within X" or "segment Y converges to control".
- Hypothesis only: the test that would confirm or disprove it, and who can run it.
- Data-quality issue: fix or annotate the measurement, then re-run preflight.
