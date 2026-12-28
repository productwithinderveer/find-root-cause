# Manual adapter (files, pasted data, SQL results, text)

For startups with a spreadsheet, a SQL query, or partial evidence. It needs no integration.

## What it accepts

| Evidence | How to use it |
|---|---|
| CSV | Run the scripts directly. Date column first, then one column per series (wide), or `date, segment, value` (long, with `--segment-col` and `--value-col`) |
| XLSX | Needs a reader. If none is available, ask for a CSV export of the relevant sheet. Don't claim to have read the file |
| Pasted table or numbers | Convert to CSV and run the scripts. Note it is user-provided |
| SQL query + results | Take the metric definition from the SQL (events, filters, grouping, time zone). Use the results as the series |
| Dashboard screenshot | Read the visible numbers and label them "read from image". Ask for an export if precision matters |
| Alert, error, log text | Extract the onset time, affected surface and error signature. These are leads (see [input-and-context](../references/input-and-context.md)) |
| Release notes, deploy or campaign list | Context leads. Date and description are enough |

## Running the scripts

```bash
python3 scripts/compare_periods.py data.csv --value-col signups --onset 2026-10-14 --metric-kind count
python3 scripts/attribution.py rows.csv --segment-col platform --value-col signups \
    --window-start 2026-10-14 --total total.csv
python3 scripts/attribution.py rows.csv --segment-col platform --num-col purchases --den-col visits \
    --window-start 2026-10-14
```

Pass the **aggregate** (`--total`) whenever a breakdown comes from a query that could have been truncated or filtered.

## Limits

- No user-level drilldown, recordings or error data unless the user supplies them.
- Only as complete as the export. Check the date range, filters and whether the export was truncated.
- Mark every check that needs unavailable data as `not available`, and list it under Remaining gaps.
