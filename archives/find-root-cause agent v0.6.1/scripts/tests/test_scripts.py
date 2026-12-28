import json
import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import attribution as attr  # noqa: E402
import compare_periods as cp  # noqa: E402
from _common import InputError, load_series, to_float  # noqa: E402

OLD_NOW = datetime(2030, 1, 1)


def daily(start, values):
    d0 = datetime.fromisoformat(start)
    return [(d0 + timedelta(days=i), v) for i, v in enumerate(values)]


def posthog_json(days, data, label="x", bv=None):
    r = {"days": [d.strftime("%Y-%m-%d") for d in days], "data": data, "label": label}
    if bv is not None:
        r["breakdown_value"] = bv
    return r


class LoaderTests(unittest.TestCase):
    def test_posthog_shape_and_text_wrapper(self):
        pts = daily("2026-01-01", [1, 2, 3])
        payload = {"results": [posthog_json([d for d, _ in pts], [v for _, v in pts])]}
        s, _ = load_series(json.dumps(payload))
        self.assertEqual(len(s[0]["points"]), 3)
        wrapped = json.dumps([{"type": "text", "text": json.dumps(payload)}])
        s2, _ = load_series(wrapped)
        self.assertEqual(len(s2[0]["points"]), 3)

    def test_rejects_funnel_shape_with_clear_message(self):
        with self.assertRaises(InputError) as cm:
            load_series(json.dumps({"kind": "FunnelsQuery", "results": [[{"count": 10}]]}))
        self.assertIn("FunnelsQuery", str(cm.exception))

    def test_rejects_results_without_days_data(self):
        with self.assertRaises(InputError):
            load_series(json.dumps({"results": [{"count": 5, "name": "step"}]}))

    def test_rejects_box_plot_shape(self):
        with self.assertRaises(InputError) as cm:
            load_series(json.dumps({"results": [{"boxplot_data": [1, 2]}]}))
        self.assertIn("box plot", str(cm.exception))

    def test_invalid_values_counted_not_crashing(self):
        payload = {"days": ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04"], "data": [1, None, "abc", "4"]}
        s, _ = load_series(json.dumps(payload))
        self.assertEqual(s[0]["invalid_values"], 2)
        self.assertEqual(len(s[0]["points"]), 2)

    def test_csv_wide_and_long(self):
        wide = "date,a,b\n2026-01-01,1,2\n2026-01-02,3,4\n"
        s, _ = load_series(wide)
        self.assertEqual({x["label"] for x in s}, {"a", "b"})
        long_ = "date,seg,v\n2026-01-01,a,1\n2026-01-01,b,2\n"
        s, _ = load_series(long_, segment_col="seg", value_col="v")
        self.assertEqual({x["label"] for x in s}, {"a", "b"})

    def test_ambiguous_dates_rejected(self):
        with self.assertRaises(InputError):
            load_series("date,v\n03/04/2026,1\n04/04/2026,2\n")

    def test_tz_offsets_converted_and_flagged(self):
        payload = {"days": ["2026-01-01T00:00:00+05:00", "2026-01-02T00:00:00+05:00"], "data": [1, 2]}
        _, meta = load_series(json.dumps(payload))
        self.assertTrue(meta["tz_converted"])

    def test_to_float(self):
        self.assertEqual(to_float("1,234"), 1234.0)
        self.assertIsNone(to_float("nan"))
        self.assertIsNone(to_float(True))


class CompareTests(unittest.TestCase):
    def base(self, n=42, level=100):
        return daily("2026-01-01", [level + (i % 7) for i in range(n)])  # 6 weeks, weekly pattern

    def test_onset_anchoring_excludes_anomaly_from_baseline(self):
        # 2 normal weeks, then a 4-week anomaly (50% lower)
        pts = [(d, v * 0.5 if i >= 14 else v) for i, (d, v) in enumerate(self.base())]
        anchored = cp.analyze(pts, onset=pts[14][0], now=OLD_NOW, interval="day")
        self.assertEqual(anchored["verdict"], "outside normal range (down)")
        # trailing window: baseline now contains the anomaly itself, so the drop is invisible
        unanchored = cp.analyze(pts, recent=7, now=OLD_NOW, interval="day")
        self.assertEqual(unanchored["verdict"], "within normal range")
        self.assertTrue(any("not anchored" in f for f in unanchored["flags"]))

    def test_recent_applies_to_day_interval(self):
        res = cp.analyze(self.base(), recent=3, now=OLD_NOW, interval="day")
        self.assertEqual(len(res["points"]), 3)

    def test_within_normal(self):
        res = cp.analyze(self.base(), onset=datetime(2026, 2, 5), now=OLD_NOW, interval="day")
        self.assertEqual(res["verdict"], "within normal range")

    def test_zero_baseline_no_percentage(self):
        pts = daily("2026-01-01", [0] * 28 + [5, 6, 7])
        res = cp.analyze(pts, onset=datetime(2026, 1, 29), now=OLD_NOW, interval="day")
        self.assertIsNone(res["pct"])
        self.assertTrue(any("zero baseline" in f for f in res["flags"]))
        self.assertTrue(res["verdict"].startswith("outside") or "differs" in " ".join(p["status"] for p in res["points"]))

    def test_partial_last_bucket_excluded_by_time(self):
        pts = self.base(35)
        now = pts[-1][0] + timedelta(hours=3)
        res = cp.analyze(pts, recent=5, now=now, interval="day")
        self.assertTrue(any("not complete" in f for f in res["flags"]))
        self.assertNotIn(pts[-1][0].isoformat(sep=" "), [p["dt"] for p in res["points"]])

    def test_insufficient_history(self):
        pts = daily("2026-01-01", [10, 11, 12, 13, 14, 15, 16, 17])
        res = cp.analyze(pts, onset=datetime(2026, 1, 8), now=OLD_NOW, interval="day")
        self.assertEqual(res["verdict"], "insufficient history")

    def test_two_cycles_use_band_method(self):
        pts = self.base(21)  # 3 weeks: baseline has 2 per weekday
        res = cp.analyze(pts, onset=datetime(2026, 1, 15), now=OLD_NOW, interval="day")
        self.assertTrue(all(p["method"] == "min/max band" for p in res["points"]))

    def test_mad_zero_falls_back(self):
        pts = daily("2026-01-01", [100] * 35 + [160])
        res = cp.analyze(pts, onset=datetime(2026, 2, 5), now=OLD_NOW, interval="day", metric_kind="count")
        self.assertIn("poisson", res["points"][0]["method"])
        self.assertTrue(res["verdict"].startswith("outside"))

    def test_constant_rate_series_no_variance_history(self):
        pts = daily("2026-01-01", [0.5] * 35 + [0.6])
        res = cp.analyze(pts, onset=datetime(2026, 2, 5), now=OLD_NOW, interval="day", metric_kind="rate")
        self.assertEqual(res["points"][0]["method"], "no variance history")

    def test_irregular_gaps_reported_not_zero(self):
        pts = [p for i, p in enumerate(self.base(42)) if i not in (10, 11)]
        res = cp.analyze(pts, recent=3, now=OLD_NOW, interval="day")
        self.assertTrue(any("missing buckets" in f for f in res["flags"]))
        res0 = cp.analyze(pts, recent=3, now=OLD_NOW, interval="day", missing="zero")
        self.assertTrue(any("filled with zero" in f for f in res0["flags"]))

    def test_cli_rejects_funnel(self):
        import io
        import tempfile
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        f.write(json.dumps({"kind": "FunnelsQuery", "results": []}))
        f.close()
        err = io.StringIO()
        old = sys.stderr
        sys.stderr = err
        try:
            rc = cp.main([f.name, "--onset", "2026-01-01"])
        finally:
            sys.stderr = old
            os.unlink(f.name)
        self.assertEqual(rc, 2)
        self.assertIn("unsupported", err.getvalue())


def series_set(values_by_seg, start="2026-01-01"):
    out = []
    for seg, vals in values_by_seg.items():
        out.append({"label": seg, "points": daily(start, vals), "invalid_values": 0, "bad_dates": 0, "duplicates": 0})
    return out


class AttributionTests(unittest.TestCase):
    def setUp(self):
        self.ws = datetime(2026, 1, 8)

    def test_complete_with_aggregate(self):
        s = series_set({"ios": [10] * 7 + [4] * 7, "android": [10] * 14})
        r = attr.attribute(s, window_start=self.ws, total_baseline=140, total_window=98)
        self.assertEqual(r["complete"], "yes")
        self.assertEqual(r["segments"][0]["segment"], "ios")
        self.assertAlmostEqual(r["segments"][0]["share"], 100.0)
        self.assertIn("localises", r["findings"][0])

    def test_truncated_breakdown_adds_remainder_and_warns(self):
        s = series_set({"ios": [10] * 7 + [4] * 7})
        r = attr.attribute(s, window_start=self.ws, total_baseline=140, total_window=70)
        self.assertEqual(r["complete"], "no")
        self.assertTrue(any(x["segment"] == "(not in breakdown)" for x in r["segments"]))
        self.assertIn("INCOMPLETE", r["findings"][0])

    def test_no_aggregate_is_unknown_and_limit_flagged(self):
        s = series_set({f"s{i}": [1] * 14 for i in range(10)})
        r = attr.attribute(s, window_start=self.ws, breakdown_limit=10)
        self.assertEqual(r["complete"], "possibly truncated")
        r2 = attr.attribute(s[:3], window_start=self.ws)
        self.assertEqual(r2["complete"], "unknown")

    def test_not_isolated_never_says_system_wide_cause(self):
        s = series_set({f"s{i}": [10] * 7 + [8] * 7 for i in range(5)})
        r = attr.attribute(s, window_start=self.ws, total_baseline=350, total_window=280)
        text = " ".join(r["findings"])
        self.assertIn("does NOT establish a system-wide cause", text)

    def test_offsetting_detected(self):
        s = series_set({"a": [10] * 7 + [19] * 7, "b": [10] * 7 + [1] * 7})
        r = attr.attribute(s, window_start=self.ws, total_baseline=140, total_window=140)
        self.assertTrue(any("opposite directions" in f for f in r["findings"]))

    def test_short_series_kept_and_flagged(self):
        s = series_set({"a": [10] * 14, "b": [10] * 10})
        r = attr.attribute(s, window_start=self.ws, total_baseline=140, total_window=140)
        flagged = [x for x in r["segments"] if x["segment"] == "b"][0]
        self.assertTrue(flagged["partial_data"])
        self.assertNotEqual(r["complete"], "yes")

    def test_catch_all_and_new_from_zero(self):
        s = series_set({"Other": [5] * 14, "new": [0] * 7 + [3] * 7})
        r = attr.attribute(s, window_start=self.ws)
        by = {x["segment"]: x for x in r["segments"]}
        self.assertTrue(by["Other"]["catch_all"])
        self.assertTrue(by["new"]["new_from_zero"])
        self.assertIsNone(by["new"]["pct"])

    def test_trailing_window_flagged_unaligned(self):
        s = series_set({"a": [1] * 14})
        r = attr.attribute(s, trailing=7)
        self.assertTrue(any("not anchored" in f for f in r["flags"]))

    def test_mix_rate_reconciles_with_new_and_vanished(self):
        rows = {"a": (10, 100, 12, 100), "b": (30, 100, 20, 200), "gone": (5, 50, 0, 0), "new": (0, 0, 9, 30)}
        m = attr.mix_rate_from(rows)
        self.assertTrue(m["reconciles"])
        kinds = {s["segment"]: s["kind"] for s in m["segments"]}
        self.assertEqual(kinds["gone"], "vanished segment")
        self.assertEqual(kinds["new"], "new segment")

    def test_mix_only_change(self):
        # same per-segment rates, share shifts to the lower-rate segment
        rows = {"hi": (50, 100, 25, 50), "lo": (10, 100, 20, 200)}
        m = attr.mix_rate_from(rows)
        self.assertAlmostEqual(m["rate_total"], 0.0, places=9)
        self.assertLess(m["mix_total"], 0)

    def test_end_date_is_inclusive_of_day(self):
        self.assertEqual(attr._end_dt("2026-01-14").hour, 23)


if __name__ == "__main__":
    unittest.main(verbosity=1)
