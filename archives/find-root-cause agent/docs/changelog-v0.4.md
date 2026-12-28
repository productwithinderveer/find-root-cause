# Changes from v0.3 to v0.4

## Audit findings checked against the files

| Finding | Applies? | Where it is now |
|---|---|---|
| Comparison helper accepts only trend shapes, may be called with other query types | Yes (PostHog's script) | `_common.py` rejects other kinds with a message; tested |
| `RECENT` not applied consistently | Yes (PostHog's script applied it only to week/month/minute) | `--recent` applies to every interval |
| Windows not aligned to the anomaly | Yes (trailing window, baseline included the anomaly) | `--onset/--end`; baseline strictly before onset; unanchored use is flagged; tested |
| Gaps, invalid values, partial buckets, zero baselines | Partly (partial only for the last bucket and below 50% of prior min; invalid values crashed) | Handled and flagged in `compare_periods.py`; tested |
| Breakdown attribution misleading with top-N or truncated results | Yes (short series skipped silently; no aggregate check) | `attribution.py --total`, remainder row, coverage, limit flag, catch-all flag; tested |
| Data-quality checks (definitions, schema, ingestion, identity, time zone, history) | Partly missing | `references/preflight.md` sections A-C; scripts flag time-zone conversion and gaps |
| Control segments must be comparable | Yes | `evidence-standards.md#controls` |
| Failure to isolate means system-wide | Yes, in PostHog's script and playbooks, and **also in v0.3** | Removed everywhere. Reported as Unknown; tested |
| Volume vs users vs conversion | Partly | `preflight.md` A2; trend playbook step 1 |

## Structure

- New: `input-and-context.md`, `preflight.md` (replaces `validity-gate.md`), `investigation-policy.md`, `evidence-standards.md`, `adapters/`, `scripts/`, `evals/`, `docs/`.
- Renamed: `localisation.md` → `analysis-methods.md`.
- Merged away: `capability-and-evidence-contract.md`, `ranking-and-layering.md`, `stop-rules-and-eval.md`, `context-layer.md`, `references/adapters.md`.
- Moved out of the runtime skill: `differences-from-posthog.md`, the `control-loop` playbook (`docs/future/`).
- Removed: `[PH]`/`[NEW]` tags in runtime files.
- Playbooks no longer repeat shared checks; each keeps its metric-specific checks and a Contract block.

## Simplified

- Six-field execution records → a short check log with statuses.
- Confidence-cap table and ACH scoring → qualitative ranking and a three-level confidence rubric.
- Six fixed context triggers → one rule (specific uncertainty, could change the conclusion, can't be retrieved).
- Observed / inferred / untested → Verified / Hypothesis / Unknown.

## Not done / limits

- Scripts are tested on synthetic fixtures. They haven't run on captured PostHog output yet.
- The PostHog adapter's query templates are reproduced from PostHog's playbooks and are untested against a live PostHog project in this build.
- Benchmarks haven't been rerun. See `evals/README.md`.
- Confidence intervals for rates and funnel/retention comparison helpers are not implemented.
- GitHub change-source adapter is planned, not built.
