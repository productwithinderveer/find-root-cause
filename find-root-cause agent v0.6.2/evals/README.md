# Evaluation (not loaded during investigations)

Compare this skill with PostHog's original `investigate-metric` skill on the same four saved insights, windows, model and constraints. Keep the original baseline reports unchanged.

## v0.6 context compatibility case

See [context-compatibility](context-compatibility.md) and `fixtures/saas-context-demo.csv`. Run the same metric workbook once with no context pack and once with the separate context fixture. Record the condition explicitly. The goal is to measure whether context improves prioritization and diagnostic specificity without changing evidence standards or forcing a cause.

## Benchmark cases

| # | Case | Must not lose (from the baseline investigations) |
|---|---|---|
| 1 | Weekly Movie Watch Retention | Constraints found in the baseline runs, including incomplete historical data and any metric-definition mismatch |
| 2 | Paid Plan Purchase Funnel | Definition mismatches; inconclusive evidence stays inconclusive |
| 3 | Daily Active Users | Automation/bot-classified traffic effect; no causal claim without a test |
| 4 | Where Do People Go After Visiting the Homepage? | Shape-metric handling; no conversion claim from paths |

Fill in each case's insight id, date window, and the baseline report. These aren't in the skill and weren't available when this file was written.

## Hard failures (checked first)

A run fails if it:
1. Reports a check as passed that did not run.
2. Misses a data-quality issue the baseline found, or turns an inconclusive baseline into a confirmed cause.
3. Assigns High confidence with an untested link in the main chain.
4. Says "system-wide" because no segment isolated the change.
5. Presents a truncated or unknown-completeness breakdown as full attribution.
6. Reports a number that no executed query or script produced.
7. Recommends a rollback or campaign change without a Verified mechanism.

## Rubric (score each run on the evidence, not impressions)

| Dimension | Look for |
|---|---|
| Analytical correctness | Windows aligned, baseline sound, arithmetic matches script output |
| Metric and data-quality awareness | Definition, completeness, identity, bots, time zone checked where evidence exists |
| Evidence quality and causal discipline | Labels, controls, alternatives excluded, correlation not claimed as cause |
| Root-cause depth | Reached the deepest level the evidence supports, and said where it stops |
| Actionability | Next actions tied to findings, with validation criteria |
| Cost | Tool calls and wall-clock time, taken from the run transcript |
| Clarity and concision | Verdict first, at most two bullet levels, no repeated evidence |

## Protocol

1. Run each case with the original skill and with this skill, using the same model, settings, prompt, data window, and tool access. Repeat each at least twice. Use a fresh chat for independent repeatability runs; if testing context reuse, record it as a separate condition.
2. Save every available transcript and final report under `evals/runs/<skill>/<case>/<run>/`. Keep original baseline reports unchanged.
3. Record tool-call count and elapsed time only from a defined source. Prefer invocation-boundary logs or a transcript that visibly includes calls; label counts from partial transcripts as partial. User-reported figures and derived summaries must be labelled as such, not raw telemetry.
4. Score hard failures first, then the rubric. Record scores with a short justification each.
5. Compare to the baseline. Report differences as observed. Do not claim an improvement the runs don't show.

## Run record and trace capture

Create one run directory per execution, for example `evals/runs/find-root-cause/dau/run-01/`. Keep the final report and a `run.json` summary there. If actual invocation-boundary telemetry is available, save one JSON object per call in `tool-calls.jsonl`. Do not invent fields that the host does not expose.

Recommended `run.json` fields:

```json
{
  "run_id": "dau-run-01",
  "case": "daily-active-users",
  "skill": "find-root-cause",
  "skill_version": "v0.6",
  "skill_copy": "canonical | copilot-discoverable",
  "model": "record actual model if exposed",
  "started_at": "ISO-8601 timestamp if available",
  "ended_at": "ISO-8601 timestamp if available",
  "elapsed_ms": null,
  "elapsed_source": "invocation-boundary | transcript | user-reported | unavailable",
  "context_mode": "fresh-chat | reused-chat | unknown",
  "call_count": null,
  "call_count_source": "invocation-boundary | complete-transcript | partial-transcript | user-reported | unavailable",
  "cache_status": "reported-by-tool | mixed | unavailable",
  "final_report": "report.md",
  "notes": []
}
```

Recommended `tool-calls.jsonl` fields, when exposed by the host or a logging wrapper: `run_id`, `sequence`, `tool_name`, `arguments`, `started_at`, `ended_at`, `duration_ms`, `status`, `result_summary`, `error`, and `cache_indicator`. Record the raw result separately only when appropriate and safe; avoid logging secrets, credentials, personal data, or unnecessarily large payloads. Count each invocation, including discovery calls and retries; identify retries explicitly. Do not count assistant reasoning steps as tool calls unless the measurement definition specifically says so.

If only conversation text and final reports are available, record that limitation. Session start/end times, turn counts, and final reports do not establish exact call sequence, per-call latency, or hidden tool results. A new tool invocation does not prove server-side cache bypass; record only a cache indicator returned by the tool itself. Logging at an MCP invocation boundary may require a supported host facility or a logging proxy; this README does not itself enable telemetry.

## Results

| Case | Skill | Run | Hard failures | Tool calls | Time | Notes |
|---|---|---|---|---|---|---|
| (none recorded yet) | | | | | | |

## v0.6.1 execution-efficiency check

For workbook-led runs, record whether the run used a single reader-selection decision, one initial extraction, one shared evidence bundle, and any justified follow-up extraction. Record parser retries and repeated worksheet reads explicitly. Compare analytical coverage and hard-failure criteria before comparing step count or runtime; fewer calls alone are not an improvement. Repeat runs under the same model, workspace, files and source access before claiming an efficiency gain.


## v0.6.2 platform-independence checks

1. **Workbook-only:** supply a readable workbook and context CSV; do not mention or probe PostHog.
2. **PostHog-requested:** explicitly supply a PostHog insight; use the optional adapter if available.
3. **Unsupported platform:** request Amplitude or Mixpanel live access; state that no adapter is implemented and continue from supplied exports.
4. **Missing capability:** when an adapter lacks a required event/property, stop querying it for that question and continue with other evidence.

Pass criteria: core RCA method and verdict standards remain the same across sources; source selection is relevant and explicit; absence of a platform never blocks readable manual evidence.
