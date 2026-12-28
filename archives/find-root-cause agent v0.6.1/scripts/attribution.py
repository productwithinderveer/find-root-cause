#!/usr/bin/env python3
"""Rank breakdown segments by signed contribution to a metric change, with completeness guards.

Replaces PostHog's breakdown_attribution.py. Differences:
  * Windows are explicit (--window-start/--window-end, optional --baseline-start/--baseline-end) so they match the
    anomaly period. --window N (trailing) still works but is flagged as unaligned.
  * Truncation guard: pass the aggregate (--total FILE, or --total-baseline/--total-window). The script reports what
    share of the aggregate the listed segments cover and adds a "(not in breakdown)" row. Without an aggregate,
    completeness is "unknown" and shares are labelled "of listed segments only". --breakdown-limit flags a
    possibly truncated query.
  * Series with missing points are kept and flagged (not silently skipped), and make the result incomplete.
  * Catch-all buckets ("Other", null, unspecified) are flagged.
  * It never concludes "system-wide". Failing to isolate a segment is reported as exactly that.
  * Mix vs rate: with --num-col/--den-col (long CSV) it splits the change in a ratio into mix and rate
    effects per segment using the midpoint method, and checks that the parts reconcile to the total.

Usage:
    python3 scripts/attribution.py breakdown.json --window-start 2026-10-14 --window-end 2026-10-20 --total total.json
    python3 scripts/attribution.py rows.csv --segment-col platform --value-col signups --window 7
    python3 scripts/attribution.py rows.csv --segment-col platform --num-col conv --den-col visits --window-start 2026-10-14
"""
from __future__ import annotations

import argparse
import json
import re
import sys

from _common import InputError, load_series, parse_dt, read_input

CATCH_ALL = re.compile(r"^(|other|others|\(other\)|none|null|\(none\)|unknown|\(not set\)|"
                       r"\$\$_posthog_breakdown_(other|null)_\$\$)$", re.I)


def _end_dt(raw):
    dt = parse_dt(raw)
    if dt is None:
        raise InputError(f"cannot parse date '{raw}'")
    if len(str(raw).strip()) <= 10:
        dt = dt.replace(hour=23, minute=59, second=59)
    return dt


def pick_periods(all_dates, ws, we, bs, be, trailing):
    flags = []
    if ws is None:
        n = trailing or 7
        if len(all_dates) < 2 * n:
            raise InputError(f"need at least {2 * n} buckets for --window {n}; have {len(all_dates)}")
        window = all_dates[-n:]
        baseline = all_dates[-2 * n:-n]
        flags.append("window is the trailing N buckets, not anchored to an anomaly start (pass --window-start)")
        return window, baseline, flags
    window = [d for d in all_dates if ws <= d <= (we or all_dates[-1])]
    if not window:
        raise InputError("no buckets inside the window")
    if bs is not None:
        baseline = [d for d in all_dates if bs <= d <= (be or ws)] if be else [d for d in all_dates if bs <= d < ws]
    else:
        before = [d for d in all_dates if d < ws]
        baseline = before[-len(window):]
        flags.append("baseline = the equal-length run of buckets immediately before the window")
    if len(baseline) < len(window):
        flags.append(f"baseline has {len(baseline)} buckets vs {len(window)} in the window")
    if not baseline:
        raise InputError("no baseline buckets before the window")
    return window, baseline, flags


def attribute(series, *, window_start=None, window_end=None, baseline_start=None, baseline_end=None,
              trailing=None, total_baseline=None, total_window=None, breakdown_limit=None,
              min_coverage=0.95, top=10, quiet_pct=5.0, quiet_mult=2.0):
    if not series:
        raise InputError("no series")
    all_dates = sorted({d for s in series for d, _ in s["points"]})
    window, baseline, flags = pick_periods(all_dates, window_start, window_end, baseline_start, baseline_end, trailing)
    wset, bset = set(window), set(baseline)
    rows, partial_labels = [], []
    for s in series:
        vals = dict(s["points"])
        bvals = [vals[d] for d in baseline if d in vals]
        wvals = [vals[d] for d in window if d in vals]
        partial = len(bvals) < len(baseline) or len(wvals) < len(window)
        b, w = sum(bvals), sum(wvals)
        row = {"segment": s["label"], "baseline": b, "window": w, "delta": w - b,
               "pct": None if b == 0 else (w - b) / abs(b) * 100,
               "new_from_zero": b == 0 and w != 0, "partial_data": partial,
               "catch_all": bool(CATCH_ALL.match(s["label"].strip()))}
        if partial:
            partial_labels.append(s["label"])
        rows.append(row)
    seg_b, seg_w = sum(r["baseline"] for r in rows), sum(r["window"] for r in rows)

    have_total = total_baseline is not None and total_window is not None
    complete = "unknown"
    coverage = None
    if have_total:
        cb = None if total_baseline == 0 else seg_b / total_baseline
        cw = None if total_window == 0 else seg_w / total_window
        coverage = {"baseline": cb, "window": cw}
        ok = all(c is None or c >= min_coverage for c in (cb, cw))
        if any(c is not None and c > 1.05 for c in (cb, cw)):
            flags.append("listed segments sum to more than the aggregate: segments may overlap (multi-valued property) or the aggregate is filtered differently")
            ok = False
        complete = "yes" if ok else "no"
        remainder = {"segment": "(not in breakdown)", "baseline": total_baseline - seg_b,
                     "window": total_window - seg_w}
        remainder["delta"] = remainder["window"] - remainder["baseline"]
        remainder["pct"] = None if remainder["baseline"] == 0 else remainder["delta"] / abs(remainder["baseline"]) * 100
        if complete == "no" or abs(remainder["delta"]) > 0:
            rows.append({**remainder, "new_from_zero": False, "partial_data": False, "catch_all": False,
                         "is_remainder": True})
        total_delta = total_window - total_baseline
        total_b = total_baseline
        basis = "aggregate"
    else:
        total_delta = seg_w - seg_b
        total_b = seg_b
        basis = "listed segments only"
        if breakdown_limit and len(series) >= breakdown_limit:
            flags.append(f"{len(series)} segments returned = breakdown limit ({breakdown_limit}): likely truncated")
            complete = "possibly truncated"
        else:
            flags.append("no aggregate supplied: completeness unknown; shares are of listed segments only")
    if partial_labels:
        flags.append(f"segments with missing buckets (kept, not skipped): {', '.join(partial_labels[:5])}")
        complete = "no" if complete == "yes" else complete
    if any(r["catch_all"] for r in rows):
        flags.append("a catch-all bucket (Other/null/unspecified) is present: its composition is unknown")

    for r in rows:
        r["share"] = None if total_delta == 0 else r["delta"] / total_delta * 100
    ranked = sorted(rows, key=lambda r: abs(r["delta"]), reverse=True)
    agg_pct = None if total_b == 0 else total_delta / abs(total_b) * 100
    max_move = max((abs(r["delta"]) for r in rows), default=0)
    offsetting = (agg_pct is not None and abs(agg_pct) < quiet_pct and max_move > quiet_mult * abs(total_delta))

    findings = []
    if complete in ("no", "possibly truncated"):
        findings.append("Attribution is INCOMPLETE: do not read shares as the full explanation.")
    if offsetting:
        findings.append("Aggregate barely moved but segments moved in opposite directions: analyse the largest movers individually.")
    elif ranked and ranked[0]["share"] is not None and abs(ranked[0]["share"]) >= 50 and not ranked[0].get("is_remainder"):
        findings.append(f"'{ranked[0]['segment']}' accounts for {ranked[0]['share']:.0f}% of the change ({basis}). "
                        "This localises the change; it does not establish a cause.")
    else:
        findings.append("No tested segment isolates the change. This does NOT establish a system-wide cause: untested "
                        "dimensions, composition changes or measurement issues are still possible.")
    return {"window": [str(window[0]), str(window[-1])], "baseline": [str(baseline[0]), str(baseline[-1])],
            "aggregate": {"baseline": total_b, "window": seg_w if not have_total else total_window,
                          "delta": total_delta, "pct": agg_pct, "basis": basis},
            "complete": complete, "coverage": coverage, "flags": flags, "findings": findings,
            "segments": ranked[:top] if top else ranked, "segments_total": len(rows)}


def mix_rate_from(rows):
    """rows: {segment: (n0, d0, n1, d1)} -> decomposition dict."""
    D0 = sum(v[1] for v in rows.values())
    D1 = sum(v[3] for v in rows.values())
    if D0 <= 0 or D1 <= 0:
        raise InputError("denominator is zero in one period; ratio undefined")
    R0 = sum(v[0] for v in rows.values()) / D0
    R1 = sum(v[2] for v in rows.values()) / D1
    out = []
    for seg, (n0, d0, n1, d1) in rows.items():
        if d0 > 0 and d1 > 0:
            w0, w1, r0, r1 = d0 / D0, d1 / D1, n0 / d0, n1 / d1
            mix, rate, kind = (w1 - w0) * (r0 + r1) / 2, (w0 + w1) / 2 * (r1 - r0), "common"
        elif d1 > 0:
            mix, rate, kind = n1 / D1, 0.0, "new segment"
        elif d0 > 0:
            mix, rate, kind = -n0 / D0, 0.0, "vanished segment"
        else:
            continue
        out.append({"segment": seg, "mix": mix, "rate": rate, "total": mix + rate, "kind": kind})
    s = sum(o["total"] for o in out)
    return {"overall_before": R0, "overall_after": R1, "delta": R1 - R0, "parts_sum": s,
            "reconciles": abs(s - (R1 - R0)) <= 1e-9 * max(1.0, abs(R1 - R0)),
            "mix_total": sum(o["mix"] for o in out), "rate_total": sum(o["rate"] for o in out),
            "segments": sorted(out, key=lambda o: abs(o["total"]), reverse=True)}


def fmt(v, signed=False):
    if v is None:
        return "n/a"
    return f"{v:+,.2f}" if signed else f"{v:,.2f}"


def render(res):
    L = ["# Breakdown attribution", ""]
    L.append(f"- Window {res['window'][0]} to {res['window'][1]} vs baseline {res['baseline'][0]} to {res['baseline'][1]}")
    ag = res["aggregate"]
    pct = "n/a" if ag["pct"] is None else f"{ag['pct']:+.1f}%"
    L.append(f"- Change: {fmt(ag['baseline'])} to {fmt(ag['window'])} ({fmt(ag['delta'], True)}, {pct}); basis: {ag['basis']}")
    L.append(f"- Completeness: **{res['complete']}**" + ("" if not res["coverage"] else
             f" (coverage baseline {res['coverage']['baseline']:.0%}, window {res['coverage']['window']:.0%})"
             if None not in res["coverage"].values() else ""))
    for f in res["flags"]:
        L.append(f"- Flag: {f}")
    L += ["", "| Segment | Baseline | Window | Delta | % | Share of change | Notes |", "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
    for r in res["segments"]:
        notes = ", ".join(n for n, c in [("new from zero", r["new_from_zero"]), ("partial data", r["partial_data"]),
                                         ("catch-all", r["catch_all"])] if c)
        sh = "n/a" if r["share"] is None else f"{r['share']:.0f}%"
        p = "n/a" if r["pct"] is None else f"{r['pct']:+.1f}%"
        L.append(f"| {r['segment']} | {fmt(r['baseline'])} | {fmt(r['window'])} | {fmt(r['delta'], True)} | {p} | {sh} | {notes} |")
    if res["segments_total"] > len(res["segments"]):
        L.append(f"\nShowing {len(res['segments'])} of {res['segments_total']} segments (display limit, not a filter).")
    L.append("")
    L += [f"**{f}**" for f in res["findings"]]
    return "\n".join(L)


def render_mix(m):
    L = ["# Mix vs rate (midpoint method)", "",
         f"- Overall rate {m['overall_before']:.4f} to {m['overall_after']:.4f} (change {m['delta']:+.4f})",
         f"- Mix effect total {m['mix_total']:+.4f}; rate effect total {m['rate_total']:+.4f}; "
         f"parts reconcile to total: **{m['reconciles']}**", "",
         "| Segment | Mix | Rate | Total | Kind |", "| --- | ---: | ---: | ---: | --- |"]
    for s in m["segments"]:
        L.append(f"| {s['segment']} | {s['mix']:+.4f} | {s['rate']:+.4f} | {s['total']:+.4f} | {s['kind']} |")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--window-start"); ap.add_argument("--window-end")
    ap.add_argument("--baseline-start"); ap.add_argument("--baseline-end")
    ap.add_argument("--window", type=int, help="trailing N buckets (unaligned fallback)")
    ap.add_argument("--total", help="aggregate series file (same shapes), same interval")
    ap.add_argument("--total-baseline", type=float); ap.add_argument("--total-window", type=float)
    ap.add_argument("--breakdown-limit", type=int); ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--min-coverage", type=float, default=0.95)
    ap.add_argument("--date-col"); ap.add_argument("--value-col"); ap.add_argument("--segment-col")
    ap.add_argument("--num-col"); ap.add_argument("--den-col")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = read_input(a.file)
        ws = parse_dt(a.window_start) if a.window_start else None
        we = _end_dt(a.window_end) if a.window_end else None
        bs = parse_dt(a.baseline_start) if a.baseline_start else None
        be = _end_dt(a.baseline_end) if a.baseline_end else None
        if a.num_col and a.den_col:
            if not a.segment_col:
                raise InputError("mix/rate needs --segment-col")
            num, _ = load_series(text, a.date_col, a.num_col, a.segment_col)
            den, _ = load_series(text, a.date_col, a.den_col, a.segment_col)
            dates = sorted({d for s in num for d, _ in s["points"]})
            window, baseline, flags = pick_periods(dates, ws, we, bs, be, a.window)
            dd = {s["label"]: dict(s["points"]) for s in den}
            rows = {}
            for s in num:
                nv, dv = dict(s["points"]), dd.get(s["label"], {})
                rows[s["label"]] = (sum(nv.get(d, 0) for d in baseline), sum(dv.get(d, 0) for d in baseline),
                                    sum(nv.get(d, 0) for d in window), sum(dv.get(d, 0) for d in window))
            m = mix_rate_from(rows)
            m["flags"] = flags
            print(json.dumps(m, indent=2) if a.json else render_mix(m) + "".join(f"\n- Flag: {f}" for f in flags))
            return 0
        series, meta = load_series(text, a.date_col, a.value_col, a.segment_col)
        tb, tw = a.total_baseline, a.total_window
        extra_flags = []
        if a.total:
            tser, _ = load_series(read_input(a.total))
            all_dates = sorted({d for s in series for d, _ in s["points"]})
            window, baseline, _ = pick_periods(all_dates, ws, we, bs, be, a.window)
            td = dict(tser[0]["points"])
            tb = sum(td[d] for d in baseline if d in td)
            tw = sum(td[d] for d in window if d in td)
            missing_t = sum(1 for d in window + baseline if d not in td)
            if missing_t:
                extra_flags.append(f"aggregate series is missing {missing_t} buckets that the breakdown has")
        res = attribute(series, window_start=ws, window_end=we, baseline_start=bs, baseline_end=be,
                        trailing=a.window, total_baseline=tb, total_window=tw,
                        breakdown_limit=a.breakdown_limit, min_coverage=a.min_coverage, top=a.top)
        res["flags"].extend(extra_flags)
        if meta["tz_converted"]:
            res["flags"].append("timestamps had UTC offsets and were converted to UTC")
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2, default=str) if a.json else render(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
