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

## Attachment-first file intake

When the user attaches a file to the current request, treat that attachment as the primary source. This applies to CSV, XLSX, JSON, PDF, and other supported evidence files.

1. **Resolve the current attachment first.** Use the attachment reference, file handle, or exact mounted path exposed by the current chat or execution environment. Do not infer a local path from the displayed filename.
2. **Check whether the attachment is readable through the available interface.** A filename shown in chat does not prove that a terminal process can access a local path. Conversely, the absence of a terminal-visible path does not mean the attachment is unavailable if a chat or file-reading interface can inspect it.
3. **Do not search elsewhere when the attachment is accessible.** Do not search the workspace, home directory, Downloads, Google Drive, or other locations for another copy. In particular, do not run broad commands such as `find ~` merely because the attachment has no known local path.
4. **Use fallback discovery only when necessary.** If the attachment cannot be read through any available interface, state the specific access limitation. Then check the current workspace or an explicitly supplied path. Search broader locations only if the user has asked for it or approved it.
5. **Do not silently substitute a duplicate.** If a same-named file exists elsewhere, do not assume it is the attached version. Switch to it only when its identity can be established reliably (for example, by matching a content hash) or the user explicitly approves the substitution.
6. **Record source identity.** Record whether the evidence came from the current chat attachment, an explicit path, or a workspace file. Preserve the filename and, where available, file size, modified time, or content hash. Do not claim to have read the attachment if only a similarly named local file was read.
7. **Do not request unrelated permissions.** Access to media libraries or cloud-drive folders is not required merely because a file is attached. Request additional access only when the chosen source actually requires it and the user has approved that access.

## Efficient inspection and one-pass evidence extraction

For CSV/XLSX/manual evidence, create one compact evidence bundle before running metric playbooks. The bundle is the shared input for preflight, trend/funnel analysis, context correlation and reporting.

### Reader selection (before parsing)

1. Resolve the exact source and record its identity as described above.
2. For XLSX, check available readers once in the active Python environment. Prefer an already-installed reader that can read formulas/cached values as needed. Do not assume `openpyxl` or install packages during an investigation.
3. If no suitable reader is available, use one standard-library ZIP/XML fallback if supported by the environment. Otherwise request a CSV export of only the required sheets.
4. Do not attempt a reader, discover it is missing, switch environments, retry the same import, and then start another parser without a new reason.

### One-pass extraction

Inspect workbook sheet names, dimensions, headers and relevant definitions once. Then extract the relevant populated ranges in the same pass. For a broad operational RCA, include only the relevant fields/sheets for: primary KPI series and definitions; funnel/cohort denominators and maturity; provider or platform breakdowns; release/deploy/incident records; support or operational signals; and data dictionary/readme caveats. Narrow the extraction to the metric and candidate mechanisms when the workbook is smaller or more focused.

Return a compact, structured evidence bundle with:
- source identity and reader used;
- sheet name, date range, row count and extracted fields for each included sheet;
- metric names, exact numerator/denominator or aggregation, filters/population, grain and timezone when documented;
- relevant dated observations and context records;
- missing dates, duplicates, nulls, partial/incomplete flags and reconciliation checks;
- explicit `not documented` / `not available` markers for unresolved definitions.

Do not dump entire worksheets or large XML payloads into chat. If the host does not display a command's captured output, first check whether the output was written to a file or returned in a separate tool result. Do not rerun the full workbook parser merely because a summary was omitted; retrieve the existing output or rerun only the narrow extraction whose output was lost.

### Evidence reuse

Pass the same evidence bundle to preflight and all relevant playbooks. Do not reopen, rescan, reparse or independently recalculate the same worksheet for trend, funnel, provider and context analysis. A later read is justified only when a specific unresolved question requires fields not extracted initially, or when fresh data is required. Record the additional fields and reason.

Reuse is valid only while source identity, metric definition, population, filters, window, grain and source freshness match. If any of these differ, explicitly create a separate evidence slice rather than silently mixing results. Keep one check log and reference the bundle's sheet/field provenance in findings.

If reading or parsing fails, change the method based on the observed error before retrying. Ask for a CSV export only when no suitable reader is available or the supplied file cannot otherwise be read reliably. Do not treat a parser or terminal-path limitation as proof that the attachment itself is inaccessible; check the other supported attachment-reading mechanisms first.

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




## Attachment accessibility and intake failure

A conversation attachment is not necessarily accessible to the skill's execution environment.

### Step 1 — Resolve the attachment

Check whether the current environment exposes the attachment as:
- A readable file path.
- A supported file handle or attachment reference.
- Actual file contents through an available tool.

A filename, preview, metadata or partial binary header does not establish readability.

If the attachment is readable, use it directly. Do not search for another copy.

### Step 2 — Local filesystem fallback

If the attachment is visible but its contents are inaccessible:

1. Search the known workspace roots once for an exact filename match.
2. If not found, check these likely user file locations:
   - `~/Downloads`
   - `~/Documents`
   - The explicitly configured project data folder.
3. Do not perform unrestricted recursive searches across the entire filesystem.
4. Match candidates using filename and, where available, file size.

### Step 3 — Select the source

- Exactly one matching candidate: inspect that file.
- Multiple matching candidates: ask the user which file to use.
- No matching candidate: request a workspace-accessible file path or a supported export.

When using a local fallback, explicitly report that the source was read from the local filesystem, not from the conversation attachment.

Never silently substitute a different file or assume two files are identical based only on their names.

### Step 4 — Verify readability

For XLSX:
- Open the workbook with an available spreadsheet reader.
- Confirm that worksheet names and populated cells can be accessed.
- Do not treat ZIP headers or partial binary previews as workbook contents.

For CSV:
- Read the actual rows and headers.
- Confirm encoding and delimiter where necessary.

If no supported reader is available, request a compatible export.

### Stop condition

Once attachment access has failed and the bounded local search has been completed, stop discovery.

Do not repeat searches or inspect unrelated directories.

Record the intake status:
- `readable_attachment`
- `readable_local_file`
- `visible_but_inaccessible`
- `not_available`

Do not begin metric analysis until the source is readable.

## Company context pack

An optional pack may be maintained at `company-context/`. If present:
1. Read `company-context/README.md` and `company-context/company-context.csv` once.
2. Filter entries by the validated anomaly window and affected scope; default to the 30 calendar days before onset through the investigation end.
3. Read linked supporting files only when a relevant entry needs verification or a discriminating test.
4. Preserve source identity and read status. A row, link or filename is not proof that linked evidence was read.
5. Reuse the compact context inventory; do not repeatedly scan the folder.

Other readable context files, exports and pasted notes are accepted. Do not perform unrestricted filesystem searches to find company context. Follow [context-intake](../modules/context-intake.md) and [context-schema](../references/context-schema.md). Context entries are hypotheses to test, not causes.
