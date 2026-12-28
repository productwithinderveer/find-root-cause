---
name: find-root-cause-v0.5
description: Investigate why a product, growth, revenue, operations or engineering metric moved. Starts from a plain description, an analytics URL, a CSV/XLSX, SQL results, an alert or logs. Validates the data and confirms the change before looking for causes, tests a few competing hypotheses, labels evidence Verified / Hypothesis / Unknown, and reports concisely. "Inconclusive" and "cause unknown" are valid results. PostHog is the first supported integration; works without it.
---

# Find the root cause of a metric movement (RCA skill v0.5)

Use when there is an observed change to explain ("why did X drop?", an alert, an unexpected spike). Don't use for plain "what is X?" questions.

## How it works

1. **Intake.** Take whatever was given and build a problem statement. No PostHog URL, file or form is required. A link counts as readable only after a read succeeds. → [input-and-context](references/input-and-context.md)
2. **Preflight.** Validate the metric definition and source-specific data quality, then confirm the change against an aligned baseline. Apply the shared stop/continue gate before broad cause analysis. → [preflight](references/preflight.md), [thresholds](references/thresholds.md), [investigation policy](references/investigation-policy.md)
3. **Quantify and decompose.** Say what moved, by how much, and which component. → [decomposition](references/decomposition.md), [shape-classification](references/shape-classification.md)
4. **Investigate hypotheses.** List at most 5, test the highest-value one first, reuse valid results, and run only checks that can distinguish plausible explanations. If a confirmed data-quality issue invalidates behavioral interpretation, stop broad cause hunting but continue checks that can diagnose that issue. → [investigation-policy](references/investigation-policy.md), [analysis-methods](references/analysis-methods.md), [cause-library](references/cause-library.md), plus the metric playbook below
5. **Context, progressively.** Use releases, campaigns and incidents if supplied or retrievable. Ask a targeted question only when the answer could change the conclusion. Context is a lead to test, not proof. → [input-and-context](references/input-and-context.md#5-context-optional-progressive)
6. **Judge the evidence.** Label findings, apply the causal standard, set confidence. → [evidence-standards](references/evidence-standards.md)
7. **Report.** Verdict first, concise bullets, conditional next actions. → [brief-format](references/brief-format.md)

## Principles

- Validate the measurement before explaining the movement.
- Keep shared gates platform-agnostic; use source-specific adapters and metric modules for the actual checks. A PostHog event-stream rule must not be applied to unrelated CSV, SQL, log, or warehouse inputs.
- A stop condition limits only conclusions and checks invalidated by the issue; continue useful diagnosis of the issue itself.
- Reuse stable setup metadata within a run where appropriate, but independently validate each investigation and refresh analytical data whenever freshness is required.
- Investigate with what is available, name the material gaps, and don't force a cause.
- A check that didn't run is never "passed". A stable control alone proves nothing.
- Timing, correlation and context are Hypotheses until tested. Failing to isolate a segment is Unknown, not "system-wide".
- Recommend actions only as far as the demonstrated mechanism supports.
- Arithmetic runs in `scripts/`. Read the output; don't recompute it.

## Metric playbooks

Pick by metric type, or by the shape of the data when the metric comes from SQL. If a question spans several types, run them in sequence and share one check log. Shared checks live in `references/`, not in the playbooks.

| Symptom | Playbook | Needs | PostHog | Manual |
|---|---|---|---|---|
| Count or rate over time moved | [trend](modules/trend.md) | series, dimensions | `query-trends` | CSV |
| Revenue, cost, ROAS, DRR, any ratio | [revenue-ratio](modules/revenue-ratio.md) | component series | `execute-sql` / insights | CSV, SQL results |
| Conversion fell at a step | [funnel](modules/funnel.md) | per-step counts, windows | `query-funnel` | step counts |
| A numeric distribution moved | [box-plot](modules/box-plot.md) | quantiles, `n` | BoxPlot trends + SQL | quantile export |
| Cohort isn't coming back | [retention](modules/retention.md) | cohort matrix | `query-retention` | matrix |
| New / returning / resurrecting moved | [lifecycle](modules/lifecycle.md) | status counts | `query-lifecycle` | counts |
| Navigation path changed | [paths](modules/paths.md) | edge counts | `query-paths` | limited |
| Engagement or DAU/MAU decayed | [stickiness](modules/stickiness.md) | active-days distribution | `query-stickiness` | distribution |

## Layers

| Layer | Owns |
|---|---|
| `SKILL.md` | Orchestration, routing, shared policy |
| `references/` | Reusable methods, evidence standards, report format |
| `modules/` | Metric-specific checks and interpretation |
| `references/input-and-context.md` | Problem statement and optional context |
| `adapters/` | Retrieving evidence (PostHog, manual). Contract for new ones |
| `scripts/` | Baselines, attribution, mix vs rate. Tested |
| `references/brief-format.md` | The report |

Details and the playbook shape: [module-contract](references/module-contract.md). Adapter rules: [adapters/contract](adapters/contract.md).

## Folder map

```
SKILL.md
references/   input-and-context, preflight, thresholds, decomposition, shape-classification,
              investigation-policy, analysis-methods, cause-library, evidence-standards,
              brief-format, module-contract
modules/      metric playbooks (trend, funnel, retention, stickiness, lifecycle, paths, box-plot, revenue-ratio)
adapters/     contract, posthog, manual
scripts/      compare_periods.py, attribution.py, _common.py, tests/
evals/        benchmark cases, rubric, run log        (not loaded during investigations)
docs/         design notes, changes from PostHog, future ideas (not loaded during investigations)
```

Derived in part from PostHog's open-source `investigate-metric` skill. See `docs/differences-from-posthog.md` for the changes and the attribution note.
