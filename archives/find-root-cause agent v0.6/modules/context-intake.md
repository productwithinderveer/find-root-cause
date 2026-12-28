# Context intake

## Purpose

Make company-specific operating context available to an RCA investigation without requiring a connector or a long questionnaire. Context can come from a maintained context pack, files supplied with the investigation, pasted notes, or connected records that the agent can actually read.

**Core principle:** Company context narrows and prioritizes the investigation; it must not dictate the conclusion.

## Intake sequence

1. Capture context already present in the prompt and attachments. Do not ask the user to repeat it.
2. Check the current skill/workspace root for the optional `company-context/` folder and `company-context.csv`. Also inspect explicitly attached or referenced context files.
3. If the folder exists, read its README and index first. Read only entries relevant to the validated anomaly window and affected product, platform, market, channel or customer population.
4. If no pack exists, do not perform an unrestricted filesystem search. Use supplied context and explicitly available source connectors. Record the scope actually checked.
5. Normalize relevant entries using [context-schema](../references/context-schema.md). Preserve original wording and provenance; do not invent missing fields.
6. Keep a compact context inventory and reuse it. Do not rediscover or reread the same files later.

## Default time window

- Default lookback: 30 calendar days before validated anomaly onset through the end of the investigated period.
- Include post-onset changes because they may explain worsening, recovery or failed recovery; they cannot explain an earlier onset without a supported delayed/backdated mechanism.
- Extend the lookback when the user supplies a longer period, a change plausibly has delayed effects, or the metric's business cycle requires it.
- Use event timestamps and the metric's timezone. If timezone is missing, mark timing precision Unknown; do not silently assume UTC or local time.
- Do not discard an older change solely due to age when the user identifies it as relevant.

## Accepted context

- Structured CSV, XLSX, JSON or YAML files.
- Release notes, deploy logs, feature-flag records, incident reports, campaign exports and experiment summaries.
- Pasted notes, ticket summaries and operational updates.
- Connected systems only when the connector/tool actually returns readable records.

For each item, preserve:
- `source_type`: system record, owner-maintained log, user-provided note or secondary/inferred summary.
- `source_ref`: filename, URL, ticket ID or locator when supplied.
- `source_read_status`: read, partial, metadata-only or unavailable.

A filename, link, dashboard title or attachment preview is not proof that contents were read. If a source cannot be read, mark it unavailable and continue with other evidence.

## Do not over-ask

Ask one targeted question only when the missing detail could materially change which hypothesis is tested or the conclusion and cannot be retrieved from available context.

Examples:
- "Was the new onboarding flow enabled for all users on the release date, or gradually rolled out?"
- "Did the campaign budget change apply to all markets or only one region?"

Do not ask a generic "what changed recently?" if the context pack or supplied records can answer it. If the user cannot answer, continue and report the gap. Existing input-and-context policy limits remain in force.

## Intake output

Maintain an internal compact inventory:
- number of context items read;
- source files/systems checked and read status;
- date coverage and timezone;
- relevant entries and affected scope;
- material missing fields or unavailable sources.

Do not present a long inventory in the executive brief. Surface only context sources that materially support, contradict or limit the conclusion.
