---
name: find-root-cause-v0.6.2
description: Investigate why a product, growth, revenue, operations or engineering metric moved. Starts from a plain description, an analytics URL, CSV/XLSX, SQL results, alerts, logs and company operating context. Validates the measurement before explaining the movement, correlates relevant company changes with testable mechanisms, labels evidence Verified / Hypothesis / Unknown, and reports concisely. "Inconclusive" and "cause unknown" are valid results. The investigation method is platform-independent. Use only an available, relevant adapter; manual evidence and context files work without an analytics integration.
---

# Find the root cause of a metric movement (RCA skill v0.6.2)

Use when there is an observed change to explain ("why did X drop?", an alert, an unexpected spike). Don't use for plain "what is X?" questions.

## How it works

1. **Intake and source selection.** Take whatever the user supplied and build a problem statement. Select evidence sources from supplied inputs and actually available, relevant adapters. Do not probe for or require a particular analytics platform when the user supplied usable evidence or did not ask for that platform. A link or attachment counts as readable only after a read succeeds. Capture company context already supplied. → [input-and-context](references/input-and-context.md), [adapter contract](adapters/contract.md), [context-intake](modules/context-intake.md)
2. **Preflight.** Validate the metric definition and source-specific data quality, then confirm the change against an aligned baseline. Apply the shared stop/continue gate before broad cause analysis. → [preflight](references/preflight.md), [thresholds](references/thresholds.md), [investigation-policy](references/investigation-policy.md)
3. **Quantify and decompose.** Preserve the metric that triggered the investigation; say what moved, by how much, and which component. → [decomposition](references/decomposition.md), [shape-classification](references/shape-classification.md)
4. **Load relevant company context.** Check the optional `company-context/` pack, explicitly supplied context files/notes and genuinely accessible connected records. Use the default 30-day lookback around validated onset unless the metric, user or context warrants a different window. Record what was and was not readable. → [context-intake](modules/context-intake.md), [context-schema](references/context-schema.md)
5. **Correlate context after validating the movement.** Rank no more than 3 decision-relevant context candidates by temporal fit, scope fit, mechanism fit and source quality. State what each predicts, then test it against analytics/operational evidence and alternatives. Context narrows and prioritizes the investigation; it must not dictate the conclusion. → [context-correlation](modules/context-correlation.md)
6. **Investigate hypotheses.** List at most 5 total hypotheses, including context-derived and data-derived candidates. Test the highest-value one first, reuse valid results, and run only checks that can distinguish plausible explanations. If a confirmed data-quality issue invalidates behavioral interpretation, stop broad cause hunting but continue targeted diagnostics of that issue. → [investigation-policy](references/investigation-policy.md), [analysis-methods](references/analysis-methods.md), [cause-library](references/cause-library.md), plus the metric playbook below
7. **Judge and report.** Label findings, apply the causal standard and confidence rules. Report verdict first, include only material context evidence/gaps, and recommend diagnosis before intervention. → [evidence-standards](references/evidence-standards.md), [brief-format](references/brief-format.md)

## Principles

- Validate the measurement before explaining the movement.
- Preserve the original trigger metric. Use secondary metrics to diagnose it; never silently substitute a different metric.
- Company context narrows and prioritizes the investigation; it must not dictate the conclusion.
- A context event's timestamp is a lead, not proof. Test temporal fit, affected scope, predicted mechanism and competing explanations.
- A change after the initial onset cannot explain that onset, though it may explain later worsening or recovery.
- Treat user-provided context as a lead with provenance, not independent verification.
- Report which context sources were actually checked. An empty or unavailable context pack does not prove that no changes occurred.
- The RCA method, verdicts, evidence standards and report format are platform-independent. Adapters retrieve evidence; they do not define the investigation method.
- Select sources from user-supplied evidence, explicit source preference and available adapter capabilities. Do not make a background connection check to a preferred vendor.
- Never require PostHog or any other single platform. Do not mention an unrequested platform unless its availability or absence materially affects the investigation.
- Use a platform-specific adapter only when its tools are actually available, relevant to the metric and authorized for the task. If unavailable or unsuitable, continue with other readable evidence.
- Do not imply that Amplitude, Mixpanel, SQL warehouses or other platforms are supported until a corresponding adapter is implemented and tested. The architecture is extensible; current support is listed in `adapters/contract.md`.
- A stop condition limits only conclusions and checks invalidated by the issue; continue useful diagnosis of the issue itself.
- Reuse stable setup metadata within a run, but independently validate each investigation and refresh analytical data whenever freshness is required.
- Investigate with what is available, name material gaps, and don't force a cause.
- A check that didn't run is never "passed". A stable control alone proves nothing.
- Failing to isolate a segment is Unknown, not "system-wide".
- Recommend actions only as far as the demonstrated mechanism supports. Diagnose before intervening; rollback requires a higher evidence threshold.
- For manual CSV/XLSX inputs, build one compact evidence bundle and reuse it across all checks; do not reopen or reparse the same source without a specific unresolved question.
- Select an available file reader before parsing. If a tool omits captured output, retrieve the existing output before rerunning extraction.
- Arithmetic runs in `scripts/`. Read the output; don't recompute it.

## Metric playbooks

Pick by metric type, or by the shape of the data when the metric comes from SQL. If a question spans several types, run them in sequence and share one check log. Shared checks live in `references/`, not in the playbooks.

| Symptom | Playbook | Needs | Connected analytics adapter | Manual |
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
| `references/` | Reusable methods, evidence standards, report format and context schema |
| `modules/` | Metric playbooks and context intake/correlation |
| `adapters/` | Retrieving evidence through implemented platform adapters and manual inputs; context files use the manual adapter |
| `scripts/` | Deterministic baselines, attribution, mix vs rate |
| `evals/` | Benchmark cases, rubric, run records and context evaluation (not loaded during investigations) |
| `docs/` | Design notes and changelog (not loaded during investigations) |

Details: [module-contract](references/module-contract.md). Adapter rules: [adapters/contract](adapters/contract.md).

## Folder map

```
SKILL.md
references/   input-and-context, context-schema, preflight, thresholds, decomposition,
              shape-classification, investigation-policy, analysis-methods, cause-library,
              evidence-standards, brief-format, module-contract
modules/      context-intake, context-correlation, metric playbooks
adapters/     contract, posthog (optional), manual
company-context/ README.md, company-context.csv (optional user-maintained context pack)
scripts/      compare_periods.py, attribution.py, _common.py, tests/
evals/        benchmark cases, rubric, context-compatibility, fixtures, run log
docs/         design notes, changelogs, future ideas (not loaded during investigations)
```

Derived in part from PostHog's open-source `investigate-metric` skill. See `docs/differences-from-posthog.md` for the changes and attribution note.
