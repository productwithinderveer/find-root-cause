# Scripts

Deterministic arithmetic for the RCA skill. The model reads their output and doesn't recompute it. Python 3.9+, standard library only.

| Script | Does |
|---|---|
| `compare_periods.py` | Compares an anomaly window with a baseline of comparable periods before the onset. Handles partial buckets, gaps, invalid values, zero baselines, sparse counts and short history |
| `attribution.py` | Ranks breakdown segments by signed contribution, checks completeness against the aggregate, flags catch-all buckets, and (with `--num-col/--den-col`) splits a ratio change into mix and rate |
| `_common.py` | Shared loader: PostHog trend JSON (also text-wrapped), generic JSON, CSV. Rejects other shapes with a clear message |

## Usage

```bash
python3 scripts/compare_periods.py data.json --onset 2026-10-14 [--end 2026-10-20] [--interval day] [--metric-kind count|rate|sum]
python3 scripts/attribution.py breakdown.json --window-start 2026-10-14 --window-end 2026-10-20 --total aggregate.json
python3 scripts/attribution.py rows.csv --segment-col platform --num-col purchases --den-col visits --window-start 2026-10-14
```

Add `--json` for machine-readable output. Tunable values (baseline periods, z threshold, tolerance, minimum coverage) are flags; see `--help` and [thresholds](../references/thresholds.md).

## Input shapes

- PostHog `TrendsQuery` results: `{"results": [{"days": [...], "data": [...], "label"/"breakdown_value": ...}]}`
- Generic JSON: `{"days": [...], "data": [...]}` or `{"series": [...]}`
- CSV: date column + value columns (wide), or date + segment + value (long)

Funnel, retention, paths, lifecycle, stickiness and box plot results are rejected, not misread as a trend.

## Behaviour to rely on

- The window is anchored to `--onset`. Without it the output says the window is not anchored.
- A bucket that hasn't finished is excluded. Gaps are reported, not zero-filled by default.
- A breakdown is "incomplete" or "unknown" unless it was checked against an aggregate.
- Failing to isolate a segment is reported as exactly that, never as a system-wide cause.

## Tests

```bash
python3 -m unittest discover -s scripts/tests
```

The tests use synthetic fixtures. Add captured real tool output as fixtures when available.

## Not implemented

Confidence intervals for rates, minimum detectable change, trend-adjusted baselines, and funnel/retention comparison helpers.

## Manual workbook workflow

The scripts consume normalized CSV/JSON evidence; they are not workbook readers. For XLSX, follow the manual adapter's reader-selection and one-pass extraction procedure, then feed the resulting normalized series to these scripts. Extract once and reuse the same normalized evidence across applicable checks. Do not repeatedly parse worksheets to obtain separate trend, funnel or provider summaries.
