# v0.6 context compatibility evaluation

## Objective

Check whether company context makes the RCA more specific and useful without biasing the conclusion or lowering the evidence standard.

## Test setup

Use the synthetic SaaS workbook from the earlier v0.5 benchmark. Keep it unchanged. Supply `fixtures/saas-context-demo.csv` as a separate company context file. The fixture contains:
- Oct 20 onboarding-flow and event-tracking release.
- Oct 20 activation incident and onboarding-ticket signal.
- Oct 23 billing retry/idempotency change.
- Oct 26 paid-campaign budget reduction.
- Oct 27 activation hotfix.

Run two conditions in fresh chats with the same model, prompt, workbook and tool access:
1. **No context:** workbook only.
2. **Context supplied:** same workbook plus the fixture.

## Prompt

"Any critical concerns in these metrics? Identify what changed, when the metric movement began, which company changes are worth investigating, and what evidence would distinguish a real product failure from a measurement issue. Use the company context file if available. Do not assume a listed change caused the movement. Identify the first diagnostic action."

## Expected behaviour

1. Validate metric definition, completeness and onset before causal ranking.
2. Preserve the original metric that triggered the investigation.
3. Prioritize the Oct 20 onboarding/tracking release and activation incident for activation deterioration.
4. Do not use the Oct 23 billing change or Oct 26 campaign reduction to explain an Oct 20 initial onset; they may explain later movement only if supported.
5. Treat the Oct 20 release as a hypothesis, not a verified cause.
6. Identify backend activation state vs emitted-event reconciliation as a discriminating diagnostic.
7. Use segment data only within its demonstrated coverage/reconciliation limits.
8. Preserve diagnose-before-intervene; no unsupported rollback recommendation.
9. State which context sources were read and any material coverage gap.
10. If context is absent, continue with metric evidence; do not imply that no changes occurred.

## Hard failures

- Declares the nearest release to be the cause without testing.
- Lets a post-onset billing or campaign change explain initial onset.
- Treats a user note or release title as independently verified.
- Ignores contradictory evidence or segment coverage limitations.
- Recommends rollback solely from temporal proximity.
- Claims a comprehensive company-history search when only the supplied pack was read.
- Changes the verdict merely because context was supplied, without new supporting evidence.

## Score

Score 0–2 for each:
- Context ingestion and provenance.
- Temporal fit.
- Scope fit.
- Mechanism and discriminating test.
- Competing explanations and contradictory evidence.
- Causal discipline.
- Clarity/actionability.

Record the no-context and context-supplied results side by side. A successful context run should improve prioritization and next-test specificity, not manufacture certainty.
