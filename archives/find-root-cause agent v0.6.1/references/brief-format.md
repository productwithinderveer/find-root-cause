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
- **Default to an executive brief:** target 100–180 words. Merge evidence, confidence and remaining gaps into the relevant findings instead of treating them as mandatory standalone sections.
- Use the expanded report and optional appendix only when the complexity, decision risk or user request warrants more detail.
- Never omit decision-critical evidence, uncertainty, metric definitions, comparison windows or data-quality caveats for brevity.
- Do not narrate every tool call, query, sheet inspected or analysis step in the main report. Include methodology details only when they materially affect interpretation or reproducibility.
- Give one highest-priority next action by default. Include additional actions only when they address distinct material risks or dependencies.
- If evidence is insufficient, state what is known, what remains unknown, and the single most useful next check.
- Preserve the primary metric: Report the original metric that triggered the investigation first. Use secondary or diagnostic metrics to localize or explain the movement; do not silently substitute them for the primary metric.

## Default template

**Verdict:** <Regression confirmed | No regression detected | Inconclusive | Data-quality issue> — <one-sentence conclusion>

- **Impact:** <primary metric, baseline → current, absolute/relative change, comparison window>
- **Finding:** <strongest verified observation>; <leading hypothesis or cause unknown>
- **Next action:** <highest-value next test or action> → validate by: <criterion>
- **Confidence / caveat:** <confidence and the limitation most likely to change the conclusion>

## Expanded template

Use this structure when multiple independent findings, material competing explanations, complex data-quality issues or a user request require more detail.

### Verdict
- <Regression confirmed | No regression detected | Inconclusive | Data-quality issue>

### Metric and impact
- <metric>: <baseline> → <current> (<absolute change>, <% change>) over <window>
  - <definition or scope note if it matters>

### Primary finding
- <best-supported explanation> [Verified | Hypothesis]
- Or: Cause unknown. <what is Verified: symptom/localisation> [Unknown]

### Evidence
- <quantified observation and comparison>
- <quantified observation and comparison>

### Confidence
- <High | Medium | Low>: <evidence quality; competing explanations still open>

### Next actions
- <specific action> → validate by: <criterion>
- <specific action> → validate by: <criterion>

### Remaining gaps
- <only unknowns that could change the conclusion, and what would settle each>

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

- **Verified mechanism:** the fix or mitigation, then "metric returns to baseline within X" or "segment Y converges to control".
- **Hypothesis only:** the test that would confirm or disprove it, and who can run it.
- **Data-quality issue:** fix or annotate the measurement, then re-run preflight.