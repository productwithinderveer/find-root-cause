"""Shared loading and cleaning for the RCA helper scripts.

Accepted inputs (auto-detected):
  * PostHog TrendsQuery-style JSON: {"results": [{"days": [...], "data": [...], "label"/"breakdown_value": ...}]}
    (also when wrapped as [{"type": "text", "text": "<json>"}])
  * Generic JSON: {"days": [...], "data": [...]}, {"series": [...]}, or {"points": [{"date":..,"value":..}]}
  * CSV: a date column plus value column(s) (wide) or date + segment + value columns (long)

Anything else (funnel, retention, paths, lifecycle, stickiness, box plot results) is rejected with a clear
message instead of being misread as a trend.
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
from datetime import datetime, timezone

UNSUPPORTED_KINDS = {
    "FunnelsQuery": "funnel results are step counts, not a time series",
    "RetentionQuery": "retention results are a cohort matrix",
    "PathsQuery": "paths results are edge counts",
    "LifecycleQuery": "lifecycle results are status counts per period; export one status at a time as a series",
    "StickinessQuery": "stickiness results are a distribution of active days",
}

STEP_SECONDS = {"minute": 60, "hour": 3600, "day": 86400, "week": 7 * 86400, "month": 31 * 86400}


class InputError(Exception):
    """Raised for input we cannot safely interpret."""


def read_input(path: str | None) -> str:
    if path and path != "-":
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    return sys.stdin.read()


def to_float(v):
    """Return a finite float or None. Never raises."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        x = float(v)
    else:
        s = str(v).strip().replace(",", "")
        if not s:
            return None
        try:
            x = float(s)
        except ValueError:
            return None
    return x if math.isfinite(x) else None


def parse_dt(s, meta: dict | None = None):
    """Parse ISO-like timestamps. Aware values are converted to UTC and dropped to naive.

    Returns None if unparseable. Ambiguous formats (dd/mm vs mm/dd) are deliberately rejected.
    """
    if isinstance(s, datetime):
        dt = s
    else:
        txt = str(s).strip().replace("Z", "+00:00")
        dt = None
        try:
            dt = datetime.fromisoformat(txt)
        except ValueError:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(txt, fmt)
                    break
                except ValueError:
                    continue
        if dt is None:
            return None
    if dt.tzinfo is not None:
        if meta is not None:
            meta["tz_converted"] = True
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _parse_payload(text: str):
    t = text.lstrip()
    if not t:
        raise InputError("empty input")
    if t[0] in "[{":
        try:
            obj = json.loads(t)
        except json.JSONDecodeError as e:
            raise InputError(f"invalid JSON: {e}")
        if isinstance(obj, list) and obj and isinstance(obj[0], dict) and obj[0].get("type") == "text" and "text" in obj[0]:
            try:
                obj = json.loads(obj[0]["text"])
            except Exception:
                raise InputError("text wrapper does not contain valid JSON")
        return "json", obj
    return "csv", text


def _label(r: dict, i: int) -> str:
    bv = r.get("breakdown_value")
    if bv is None or bv == "":
        bv = r.get("label") or r.get("custom_name") or r.get("name")
    if isinstance(bv, list):
        bv = " / ".join(str(x) for x in bv)
    return str(bv) if bv not in (None, "") else f"series_{i}"


def _series_from_json(obj, meta):
    kind = None
    if isinstance(obj, dict):
        kind = obj.get("kind") or (obj.get("query") or {}).get("kind")
    if kind in UNSUPPORTED_KINDS:
        raise InputError(f"unsupported input: {kind} ({UNSUPPORTED_KINDS[kind]}). "
                         "These scripts accept time-series (TrendsQuery-shaped) data only.")
    results = None
    if isinstance(obj, dict):
        if "days" in obj and "data" in obj:
            results = [obj]
        elif isinstance(obj.get("points"), list):
            pts = obj["points"]
            results = [{"label": obj.get("label", "series_0"),
                        "days": [p.get("date") for p in pts if isinstance(p, dict)],
                        "data": [p.get("value") for p in pts if isinstance(p, dict)]}]
        else:
            for key in ("results", "result", "series"):
                if isinstance(obj.get(key), list):
                    results = obj[key]
                    break
    elif isinstance(obj, list):
        results = obj
    if not results:
        raise InputError("no series found: expected 'results', 'series', or top-level 'days'/'data'")
    out = []
    for i, r in enumerate(results):
        if not isinstance(r, dict) or "days" not in r or "data" not in r:
            keys = sorted(r.keys()) if isinstance(r, dict) else type(r).__name__
            hint = " (box plot results are not supported)" if isinstance(r, dict) and "boxplot_data" in r else ""
            raise InputError(f"series {i} has no 'days'/'data' (found {keys}){hint}; not a time-series shape")
        days, data = r["days"], r["data"]
        if not isinstance(days, list) or not isinstance(data, list) or len(days) != len(data):
            raise InputError(f"series {i}: days/data missing or length mismatch")
        out.append({"label": _label(r, i), "raw": list(zip(days, data))})
    return out


_DATE_NAMES = ("date", "day", "timestamp", "time", "ds", "hour", "week", "month")


def _series_from_csv(text, date_col, value_col, segment_col):
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows:
        raise InputError("CSV has no data rows")
    cols = list(rows[0].keys())
    dcol = date_col or next((c for c in cols if c and c.strip().lower() in _DATE_NAMES), cols[0])
    if dcol not in cols:
        raise InputError(f"date column '{dcol}' not found; columns: {cols}")
    if segment_col:
        if segment_col not in cols or not value_col or value_col not in cols:
            raise InputError("long CSV needs --segment-col and --value-col that exist in the header")
        groups: dict = {}
        for r in rows:
            groups.setdefault(r[segment_col], []).append((r[dcol], r[value_col]))
        return [{"label": str(k), "raw": v} for k, v in groups.items()]
    vcols = [value_col] if value_col else [c for c in cols if c != dcol]
    for c in vcols:
        if c not in cols:
            raise InputError(f"value column '{c}' not found; columns: {cols}")
    if not vcols:
        raise InputError("CSV has no value columns")
    return [{"label": c, "raw": [(r[dcol], r[c]) for r in rows]} for c in vcols]


def load_series(text: str, date_col=None, value_col=None, segment_col=None):
    """Return (list of series dicts with cleaned points, meta)."""
    meta: dict = {"tz_converted": False}
    kind, obj = _parse_payload(text)
    series = _series_from_json(obj, meta) if kind == "json" else _series_from_csv(obj, date_col, value_col, segment_col)
    result = []
    for s in series:
        pts, invalid, bad_dates, dup = {}, 0, 0, 0
        for d, v in s["raw"]:
            dt = parse_dt(d, meta)
            if dt is None:
                bad_dates += 1
                continue
            x = to_float(v)
            if x is None:
                invalid += 1
                continue
            if dt in pts:
                dup += 1
            pts[dt] = x
        if s["raw"] and bad_dates == len(s["raw"]):
            raise InputError(f"series '{s['label']}': no parseable dates (use ISO dates such as 2026-10-14)")
        result.append({"label": s["label"], "points": sorted(pts.items()),
                       "invalid_values": invalid, "bad_dates": bad_dates, "duplicates": dup})
    return result, meta


def infer_interval(dts) -> str:
    if len(dts) < 2:
        return "day"
    gaps = sorted((b - a).total_seconds() for a, b in zip(dts, dts[1:]))
    g = gaps[len(gaps) // 2]
    if g < 120:
        return "minute"
    if g < 7200:
        return "hour"
    if g < 36 * 3600:
        return "day"
    if g < 10 * 86400:
        return "week"
    return "month"
