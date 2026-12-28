# Differences from PostHog's playbook (for the write-up)

| Area | PostHog | This playbook |
|---|---|---|
| Organisation | By query type | By spine plus swappable modules, each with a contract |
| Capability handling | Implicit; "Data gaps" in the findings | Step 0 inventory, execution record, enforcement rules |
| Thresholds | Fixed in scripts and prose | Configurable, with fallbacks, uncalibrated values can't conclude |
| Uncertainty | Min/max band; absolute counts | Intervals from numerator and denominator; "not distinguishable" wording |
| Segment attribution | Absolute delta ranking | Signed contribution with support and uncertainty, no hard cutoff, small-but-consequential diagnostic |
| Mix vs rate | Pre-anomaly baseline check | Defined decomposition that reconciles to the total |
| Ranking | Evidence count | Weighted, with disconfirmation (ACH-style), independent signals only |
| Causes | Flat list | Chains with observed/inferred tags |
| Known changes | Flags, experiments, annotations, git log; looked up and listed | Context file (optional upfront), coverage header, Changes-in-window table, targeted request after localisation only when a rule fires, causes cite the logged change |
| Control check | Step 4 cross-check | Same, but "not executed" is never "clean" |
| Validity checks | Variance check plus scattered checks | One gate, run first, with early stop |
| Ratio / revenue metrics | Not covered | Driver-tree-first module |
| Oscillation / control loops | Not covered | Own shape and module |
| Process / systemic causes | Not covered | Own family |
| Outcome | Hypotheses with confidence | Hypotheses, or inconclusive with missing data named |
| Evaluation | None | Scenario set, scorecard, hard-failure gates |
| Tool coupling | PostHog MCP | Tool-agnostic with adapters and `capabilities()` |

## Adopted from PostHog

- Variance check before any deep dive, with early stop.
- Git log and code history as the highest-signal known-change source.
- "Ruled out" list and "Data gaps" in the findings.
- Confidence tied to independent corroborating signals.
- Routing SQL insights by data shape, and running several modules in sequence.
- Scripts for the arithmetic so the model doesn't do it.
- Asking for the metric or insight instead of guessing.

## Note

The stickiness playbook appeared twice in the folder shared for review. `modules/trend.md` is now adapted from PostHog's actual trend playbook.

## Attribution note

This skill adapts structure and ideas from PostHog's open-source `investigate-metric` skill (playbooks, cause taxonomy, shared patterns, helper-script concepts). Before publishing derived text, check PostHog's license and add the required notice.
