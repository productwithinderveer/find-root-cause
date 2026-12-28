# Analysis methods

Reusable methods that the investigation loop and the metric playbooks call. Arithmetic runs in `scripts/`. Read the output; don't recompute it.

## Segment contribution

Run `scripts/attribution.py` with an explicit window and the aggregate series.
- Rank by **signed contribution**, not %. Percent changes on tiny segments mislead.
- **Check completeness first.** A top-N or truncated breakdown covers only part of the total. The script reports coverage against the aggregate and adds a "(not in breakdown)" row. If coverage is incomplete or unknown, shares are of the listed segments only. Say that.
- A catch-all bucket ("Other", null, unspecified) hides its own composition.
- Segments with missing buckets are flagged, not dropped.
- Offsetting moves (aggregate flat, segments opposite): analyse the largest movers individually.
- Dimensions worth trying first, chosen by the hypothesis: flag value, app or SDK version, platform (browser, OS, device, geography), user state (new vs returning, plan), source or campaign, custom properties.

**Not isolated is not system-wide.** If no tested dimension isolates the change, localisation is Unknown. Possible reasons: an untested dimension, composition change, measurement change, or a cross-cutting cause. Test those as hypotheses ([investigation-policy](investigation-policy.md)).

## Mix vs rate

For ratios and averages, split a segment's contribution into a **rate effect** (the segment's own value changed) and a **mix effect** (its share of volume changed). A segment may always have been elevated while its share grew. That needs a different fix.
- Run `scripts/attribution.py --num-col ... --den-col ...`. It uses the midpoint method and checks that the parts add up to the total.
- New and vanished segments have no defined rate change. The script reports them separately.
- Compare the segment to its own pre-anomaly baseline.

## Controls

Choose a control that should be affected by the suspected cause but isn't, or the reverse. It must be comparable ([evidence-standards](evidence-standards.md#controls)). Check pre-period parity, not just the window. If no comparable control exists, say so. Use a difference-in-differences comparison only when parallel pre-trends are visible, and label the result weaker.

## Cross-tab

When two dimensions both look elevated (for example host and version), group by both to see whether one is carrying the change. Compare the aggregate with the segments to catch Simpson's-paradox reversals.

## Related-metrics sweep

Run the same window on 2-3 adjacent metrics (upstream steps, sibling events, total volume) in one multi-series query. If all moved together, the cause is above this metric (ingestion, cohort, tracking). If only the target moved, the scope is right.

## Interval zoom

Step down one grain at a time until the shape stops changing. A one-hour cliff points to an incident or deploy. A sustained shift points to something broader.

## Actors and recordings

For UI-shaped changes, look at a handful of affected users or sessions in the isolated segment. Often faster than more queries.

## Errors and logs

A correlated error is a Hypothesis. For it to count, all three must hold:
1. **Timing:** error volume aligns with the metric move.
2. **Mechanism:** the error actually affects this metric's surface.
3. **User overlap:** affected users overlap with users hitting the error.
If any fails, treat the error as coincidental.
