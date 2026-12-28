# Company context schema

## Starter format

Use one CSV file at `company-context/company-context.csv`. Each row is one change, event or operational update. This is optional; Markdown notes, release exports, ticket reports and other readable files are also accepted.

Keep one row per event. If a campaign or rollout has multiple material edits, create separate rows or describe the edit history clearly. Do not combine unrelated changes into one row.

## Fields

| Field | Required | Meaning / example |
|---|---|---|
| `context_id` | Recommended | Stable ID, e.g. `REL-042` |
| `event_type` | Yes | `product_release`, `feature_flag`, `tracking_change`, `campaign_change`, `incident`, `pricing_change`, `billing_change`, `experiment`, `operations_change`, `infrastructure_change`, `other` |
| `title` | Yes | Short human-readable name |
| `start_at` | Yes | ISO 8601 timestamp, e.g. `2026-10-20T09:00:00+05:30` |
| `end_at` | No | End/resolution time where applicable |
| `timezone` | Recommended | IANA timezone or explicit UTC offset |
| `scope` | Recommended | Affected scope, e.g. `web; new signups; India` |
| `description` | Yes | What changed or happened; preserve factual wording |
| `intended_impact` | No | What the change was meant to do |
| `status` | No | `planned`, `in_progress`, `shipped`, `resolved`, `rolled_back`, `unknown` |
| `owner` | No | Team or role |
| `source_ref` | Recommended | Link, ticket ID, filename, dashboard or release reference |
| `source_type` | Recommended | `system_record`, `owner_log`, `user_note`, `secondary_summary` |
| `actual_outcome` | No | Known measured result; not expectation |
| `tracking_changed` | No | `true`, `false`, `unknown`, where relevant |

Missing optional fields are acceptable. Never fabricate timestamps, scope, owners, impact or outcomes. Leave unknown fields blank or write `unknown`.

## Example

```csv
context_id,event_type,title,start_at,end_at,timezone,scope,description,intended_impact,status,owner,source_ref,source_type,actual_outcome,tracking_changed
REL-042,product_release,New onboarding flow,2026-10-20T09:00:00+05:30,,Asia/Kolkata,"web; new signups; India",Replaced the previous activation flow,Improve activation,shipped,Product Engineering,release-042,owner_log,,true
MKT-018,campaign_change,Paid Search budget reduction,2026-10-26T00:00:00+05:30,,Asia/Kolkata,"paid_search; India",Reduced daily budget by 30%,Reduce acquisition spend,shipped,Growth,campaign-018,owner_log,,
INC-011,incident,Activation spinner stalls,2026-10-20T09:12:00+05:30,2026-10-21T16:00:00+05:30,Asia/Kolkata,"web; new signups",Users report activation flow does not complete,Restore activation flow,resolved,Product Engineering,incident-011,system_record,,
```

## Data hygiene

- Record actual rollout/start time, not only planned date.
- Record rollout scope/ramp where known.
- Record incident start and resolution separately.
- Separate intended impact from measured outcome.
- Preserve source references.
- Update the pack as changes occur. A stale pack is not evidence that no changes happened.

## Privacy

Do not include secrets, credentials, customer personal data or unnecessary employee personal details. Team/role ownership is usually sufficient.
