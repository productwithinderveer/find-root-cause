# Context intake

## Purpose

Use company context to identify and prioritize plausible explanations for a metric movement. Context is an investigation lead, not proof of causality. The investigation must proceed if no context is supplied or accessible.

## Where to look

1. Use context files explicitly supplied or referenced by the user first.
2. Check `company-context/company-context.csv` relative to this skill's folder, when that folder is available in the active workspace.
3. If the standard file is absent, empty, unreadable, or contains only headers, continue without it. Do not repeatedly search unrelated folders for context.
4. Accept other readable context files or pasted timelines when the user explicitly supplies them. Do not assume they follow the CSV schema; inspect their structure and preserve their source.
5. Do not require an analytics-platform connection to obtain company context.

Report which context source was actually read. A folder's presence is not evidence that its files were read.

## Standard CSV format

The reusable file is `company-context/company-context.csv`, with one row per event or change.

| Column | Meaning |
|---|---|
| `context_id` | Unique event identifier |
| `event_type` | Release, campaign, incident, experiment, tracking change, pricing change, operations, or another descriptive type |
| `title` | Short event name |
| `start_at` | Start date/time |
| `end_at` | End date/time; blank if unknown or ongoing |
| `timezone` | Timezone for supplied timestamps |
| `scope` | Affected users, platform, geography, product area, service, or other scope |
| `description` | What changed |
| `intended_impact` | Expected effect |
| `status` | Planned, active, completed, cancelled, or another supplied status |
| `owner` | Responsible person/team |
| `source_ref` | Link or reference to supporting material |
| `source_type` | Origin of the information |
| `actual_outcome` | Observed outcome, if known |
| `tracking_changed` | Whether instrumentation/tracking changed: true, false, or unknown/blank |

Treat `context_id`, `event_type`, `title`, `start_at`, `timezone`, and `description` as the most useful fields, not as a completeness gate. Other fields may be blank. Do not infer missing values.

## Intake and validation

- Inspect the header and rows once; summarize the number of usable entries and their date range.
- Check timestamp formats and timezone. Preserve date-only values as date-only; do not invent a time.
- If timezone is missing, mark it Unknown and avoid precise ordering when the difference could matter.
- Identify blank or malformed dates, duplicate IDs, and rows with insufficient descriptions. Use usable rows and report material limitations.
- Preserve original wording and source references. Do not silently rewrite an event description into a causal claim.
- Distinguish planned, active and completed events where status is supplied. A planned event is not evidence that it occurred.
- For user-supplied files, label the source as user-provided unless independently verified.

## Correlating context with the metric

For each potentially relevant entry, compare:

1. **Timing:** Did it begin before or at the observed onset? An event that starts after onset cannot explain the initial movement unless a supported delayed or backdated mechanism exists.
2. **Scope:** Does it affect the users, platform, geography, product area or system represented by the metric?
3. **Mechanism:** Is there a plausible path from the change to the metric? State what should move if the explanation is correct.
4. **Evidence:** Can the predicted pattern be tested using available metric data, segments, logs, incidents, experiments or other evidence?
5. **Alternatives:** What competing explanation or control could distinguish this candidate?

Keep no more than three highest-value context candidates in the concise report. Do not list every row if most are irrelevant.

## Evidence labels and reporting

- **Verified:** The predicted pattern was tested and supported under the evidence standards. A date match alone is insufficient.
- **Hypothesis:** Timing, scope or a user-supplied report makes the event plausible, but the mechanism is untested or not isolated.
- **Unknown:** The available data cannot determine whether the event contributed.

State when a context entry is too late, out of scope, or unsupported by a test. Do not force a cause. Context may help prioritize the next diagnostic check, but it must not override contradictory metric evidence or data-quality findings.

## Missing or unusable context

If the standard file is missing, empty, header-only or unreadable:
- Continue the RCA using available evidence.
- Do not treat missing context as a blocker or as evidence that no company changes occurred.
- Ask one targeted question only if a specific missing context item could materially change the conclusion and cannot reasonably be retrieved.
- Record the context source as unavailable or not supplied; do not claim it was checked.

## Output discipline

In the check log, record the context source and status (`read`, `empty`, `unreadable`, `not supplied`, or `not available`). In the report, mention only context that materially affects the diagnosis, with its evidence label and timing/scope caveat.
