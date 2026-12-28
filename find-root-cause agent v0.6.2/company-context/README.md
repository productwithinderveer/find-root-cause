# Company context pack

This folder is the optional, reusable operating-history pack for RCA v0.6.

## Quick start

1. Maintain `company-context.csv` as meaningful company changes happen.
2. Add one row per release, feature-flag change, tracking/schema change, campaign edit, incident, experiment, pricing/billing change, infrastructure event or operational change.
3. Use actual timestamps and affected scope where known. Leave unknown optional fields blank.
4. Link the original release note, ticket, campaign report or incident record in `source_ref`.
5. At investigation time, the skill reads relevant entries and tests them against the validated metric movement.

You can place supporting notes or exports in this folder. Keep the CSV as the index and link to supporting material. Curate decision-relevant events rather than dumping entire chat histories.

## What this is not

- It is not a causal ground-truth table.
- It does not replace analytics, logs or source-of-truth data.
- A missing row does not mean nothing changed.
- The skill must not assume a listed event caused a metric movement.

See `../references/context-schema.md` for field definitions and examples. Keep secrets, credentials and unnecessary personal data out of this folder.
