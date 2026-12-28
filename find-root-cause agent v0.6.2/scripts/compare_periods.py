#!/usr/bin/env python3
"""Compare an anomaly window with a baseline built from comparable earlier periods.

Replaces PostHog's compare_to_prior_periods.py. Differences:
  * Accepts only time-series shapes and says so clearly for anything else.
  * The anomaly window is anchored to --onset/--end. Baseline = comparable periods strictly BEFORE onset.
    Without --onset the window is the trailing --recent points and the output is flagged as unaligned.
  * --recent is applied for every interval.
  * Invalid values are dropped and counted. Gaps are reported (or zero-filled with --missing zero).
  * Partial last bucket: excluded when its end is after --now; a heuristic flags "possible partial".
  * Zero baselines: no percentage is reported.
  * Method falls back: robust z -> std -> Poisson (counts) -> min/max band (2-3 periods) -> insufficient history.

Usage:
    python3 scripts/compare_periods.py data.json --onset 2026-10-14 [--end 2026-10-20] [--interval day]
    python3 scripts/compare_periods.py data.csv --value-col signups --onset 2026-10-14 --metric-kind count
Add --json for machine-readable output.
Output states whether the movement is outside the history-based range. It never states a cause.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta
from statistics import median, stdev

from _common import STEP_SECONDS, InputError, infer_interval, load_series, parse_dt, read_input

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DEFAULT_RECENT = {"minute": 60, "hour": 24, "day": 7, "week": 4, "month": 3}


def cycle_key(dt, interval):
    if interval == "day":
        return dt.weekday()
    if interval == "hour":
        return (dt.weekday(), dt.hour)
    return None


def evaluate_point(x, base, metric_kind, min_periods_z, z_flag, tolerance, sparse_below):
    n = len(base)
    if n < 2:
        return {"method": "none", "status": "insufficient history", "expected": None, "z": None, "n_base": n}
    m = median(base)
    if n < min_periods_z:
        lo, hi = min(base), max(base)
        lo_b, hi_b = lo - tolerance * abs(lo), hi + tolerance * abs(hi)
        status = "within" if lo_b <= x <= hi_b else ("above" if x > hi_b else "below")
        return {"method": "min/max band", "status": status, "expected": m, "z": None, "n_base": n,
                "band": [lo_b, hi_b]}
    scale, method = None, "robust z (MAD)"
    if metric_kind == "count" and m < sparse_below:
        scale, method = max(m, 1.0) ** 0.5, "poisson (sparse counts)"
    else:
        mad = median(abs(v - m) for v in base)
        if mad > 0:
            scale = 1.4826 * mad
        else:
            sd = stdev(base)
            if sd > 0:
                scale, method = sd, "std (MAD=0)"
            elif metric_kind == "count" and m > 0:
                scale, method = m ** 0.5, "poisson (MAD=0, std=0)"
    if scale is None or scale == 0:
        status = "within" if x == m else "differs (no variance history)"
        return {"method": "no variance history", "status": status, "expected": m, "z": None, "n_base": n}
    z = (x - m) / scale
    return {"method": method, "status": "outside" if abs(z) >= z_flag else "within",
            "expected": m, "z": z, "n_base": n, "soft": abs(z) >= 2}


def analyze(points, *, onset=None, end=None, interval=None, metric_kind="count", baseline_periods=8,
            min_periods_z=4, z_flag=3.0, tolerance=0.10, recent=None, now=None, missing="exclude",
            sparse_below=5.0, partial_ratio=0.5, invalid_values=0, duplicates=0, tz_converted=False):
    pts = sorted(points)
    if len(pts) < 2:
        raise InputError("need at least 2 valid points")
    interval = interval or infer_interval([d for d, _ in pts])
    step = STEP_SECONDS[interval]
    flags = []
    if invalid_values:
        flags.append(f"{invalid_values} invalid/non-numeric values dropped")
    if duplicates:
        flags.append(f"{duplicates} duplicate timestamps (last value kept)")
    if tz_converted:
        flags.append("timestamps had UTC offsets and were converted to UTC; bucket boundaries from the source tool's project time zone may differ")

    # gaps
    gaps = []
    if interval != "month":
        for (a, _), (b, _) in zip(pts, pts[1:]):
            if (b - a).total_seconds() > 1.5 * step:
                gaps.append((a, b))
    missing_buckets = sum(int(((b - a).total_seconds() / step) - 1 + 0.5) for a, b in gaps)
    if gaps:
        if missing == "zero":
            have = dict(pts)
            t = pts[0][0]
            filled = []
            while t <= pts[-1][0]:
                filled.append((t, have.get(t, 0.0)))
                t += timedelta(seconds=step)
            pts = filled
            flags.append(f"{missing_buckets} missing buckets filled with zero (--missing zero)")
        else:
            flags.append(f"{missing_buckets} missing buckets (irregular intervals); not treated as zero")

    # partial last bucket (time based)
    now = now or datetime.utcnow()
    last_end = pts[-1][0] + timedelta(seconds=step)
    partial_time = now < last_end
    usable = pts[:-1] if partial_time else pts
    if partial_time:
        flags.append(f"last bucket ({pts[-1][0]}) not complete yet at {now:%Y-%m-%d %H:%M} UTC; excluded")

    # window
    if onset is not None:
        window = [p for p in usable if p[0] >= onset and (end is None or p[0] <= end)]
        baseline_all = [p for p in usable if p[0] < onset]
        window_source = "anchored to onset"
    else:
        n = recent or DEFAULT_RECENT[interval]
        window = usable[-n:]
        baseline_all = [p for p in usable if p[0] < window[0][0]] if window else []
        window_source = "trailing points (NOT anchored to an anomaly start)"
        flags.append("window not anchored to an anomaly start: baseline may contain anomalous points. Pass --onset")
    if not window:
        raise InputError("no complete points inside the anomaly window")

    rows = []
    for dt, x in window:
        key = cycle_key(dt, interval)
        pool = [v for d, v in baseline_all if cycle_key(d, interval) == key] if key is not None else [v for _, v in baseline_all]
        base = pool[-baseline_periods:]
        r = evaluate_point(x, base, metric_kind, min_periods_z, z_flag, tolerance, sparse_below)
        r.update({"dt": dt.isoformat(sep=" "), "value": x})
        if r["expected"] is not None:
            r["delta"] = x - r["expected"]
            r["pct"] = None if r["expected"] == 0 else r["delta"] / abs(r["expected"]) * 100
            if r["expected"] == 0:
                r["zero_baseline"] = True
        # heuristic partial for the final bucket in the window
        if (dt == pts[-1][0] and base and min(base) > 0 and x < partial_ratio * min(base)
                and not partial_time):
            r["possible_partial"] = True
        rows.append(r)

    if any(r.get("zero_baseline") for r in rows):
        flags.append("zero baseline: percentage change undefined; use absolute change")
    if any(r["method"].startswith("poisson") and "sparse" in r["method"] for r in rows):
        flags.append("sparse counts: consider a coarser interval")
    if any(r.get("possible_partial") for r in rows):
        flags.append("final bucket far below baseline: possibly partial (heuristic); re-check when complete")

    evaluated = [r for r in rows if r["status"] != "insufficient history"]
    if not evaluated:
        verdict = "insufficient history"
    else:
        sig = [r for r in evaluated if r["status"] in ("outside", "above", "below", "differs (no variance history)")]
        soft_run = any(a.get("soft") and b.get("soft") and (a["z"] > 0) == (b["z"] > 0)
                       for a, b in zip(evaluated, evaluated[1:]) if a.get("z") is not None and b.get("z") is not None)
        if sig or soft_run:
            dirs = {("up" if (r.get("delta") or 0) > 0 else "down") for r in (sig or evaluated)}
            verdict = "outside normal range" + (" (mixed direction)" if len(dirs) > 1 else f" ({dirs.pop()})")
        else:
            verdict = "within normal range"
    exp = [r["expected"] for r in rows if r["expected"] is not None]
    total_actual = sum(r["value"] for r in rows if r["expected"] is not None)
    total_exp = sum(exp)
    return {
        "verdict": verdict,
        "window_source": window_source,
        "interval": interval,
        "window": [rows[0]["dt"], rows[-1]["dt"]],
        "baseline_points_available": len(baseline_all),
        "actual_total": total_actual if exp else None,
        "expected_total": total_exp if exp else None,
        "delta": (total_actual - total_exp) if exp else None,
        "pct": None if (not exp or total_exp == 0) else (total_actual - total_exp) / abs(total_exp) * 100,
        "flags": flags,
        "caveat": "Within range does not prove nothing changed: sensitivity is limited by the history available. "
                  "Outside range does not identify a cause.",
        "points": rows,
    }


def render(res, label):
    L = [f"# Window vs baseline: {label}", ""]
    L.append(f"- Verdict: **{res['verdict']}**")
    L.append(f"- Window: {res['window'][0]} to {res['window'][1]} ({res['interval']}, {res['window_source']})")
    if res["delta"] is not None:
        pct = "n/a (zero baseline)" if res["pct"] is None else f"{res['pct']:+.1f}%"
        L.append(f"- Actual {res['actual_total']:,.2f} vs expected {res['expected_total']:,.2f}: {res['delta']:+,.2f} ({pct})")
    L.append(f"- Baseline points available before window: {res['baseline_points_available']}")
    for f in res["flags"]:
        L.append(f"- Flag: {f}")
    L += ["", "| Time | Value | Expected | Delta | Method | n | Status |", "| --- | ---: | ---: | ---: | --- | ---: | --- |"]
    for r in res["points"]:
        exp = "-" if r["expected"] is None else f"{r['expected']:,.2f}"
        d = "-" if r.get("delta") is None else f"{r['delta']:+,.2f}"
        L.append(f"| {r['dt']} | {r['value']:,.2f} | {exp} | {d} | {r['method']} | {r['n_base']} | {r['status']} |")
    L += ["", res["caveat"]]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--onset"); ap.add_argument("--end")
    ap.add_argument("--interval", choices=list(STEP_SECONDS))
    ap.add_argument("--metric-kind", choices=["count", "rate", "sum"], default="count")
    ap.add_argument("--baseline-periods", type=int, default=8)
    ap.add_argument("--min-periods-z", type=int, default=4)
    ap.add_argument("--z-flag", type=float, default=3.0)
    ap.add_argument("--tolerance", type=float, default=0.10)
    ap.add_argument("--recent", type=int)
    ap.add_argument("--now")
    ap.add_argument("--missing", choices=["exclude", "zero"], default="exclude")
    ap.add_argument("--series", help="series index or label (default 0)")
    ap.add_argument("--date-col"); ap.add_argument("--value-col"); ap.add_argument("--segment-col")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        series, meta = load_series(read_input(a.file), a.date_col, a.value_col, a.segment_col)
        sel = series[0]
        if a.series is not None:
            sel = next((s for i, s in enumerate(series) if a.series in (str(i), s["label"])), None)
            if sel is None:
                raise InputError(f"series '{a.series}' not found; have {[s['label'] for s in series]}")
        elif len(series) > 1:
            print(f"note: {len(series)} series found; using '{sel['label']}'. Use --series to choose.", file=sys.stderr)
        res = analyze(sel["points"], onset=parse_dt(a.onset) if a.onset else None,
                      end=parse_dt(a.end) if a.end else None, interval=a.interval, metric_kind=a.metric_kind,
                      baseline_periods=a.baseline_periods, min_periods_z=a.min_periods_z, z_flag=a.z_flag,
                      tolerance=a.tolerance, recent=a.recent, now=parse_dt(a.now) if a.now else None,
                      missing=a.missing, invalid_values=sel["invalid_values"], duplicates=sel["duplicates"],
                      tz_converted=meta["tz_converted"])
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2, default=str) if a.json else render(res, sel["label"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
