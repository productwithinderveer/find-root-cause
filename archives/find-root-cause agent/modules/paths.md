# Paths playbook

For "the path from X to Y changed", "a different dominant path emerged". Paths are shape metrics: the change is a shift in navigation, not one number. Run [preflight](../references/preflight.md) first.

1. **What changed.** Compare two equal-length windows and see which edges gained or lost volume.
2. **Endpoint volume.** A drop in A→B is often a drop in A or B alone. Check each endpoint as a trend first.
3. **Wrong tool?** If the question is conversion rate, use the [funnel](funnel.md) playbook.
4. **Segment.** Re-run per segment. A shape that differs sharply by browser, country or plan points to a segment-specific change.
5. **Recordings and errors.** Watch sessions on the new dominant edge. Check errors on the page where users diverge.

Traps: reading edge volume as behaviour when entry volume changed.

## Contract
- **Inputs:** edge counts per window for the same start and end points.
- **Needs:** two equal-length windows; endpoint volumes.
- **Outputs:** edges that gained or lost volume, endpoint-volume finding, limitations.
- **Stop:** the question is really conversion (hand to funnel).
- **Sources:** PostHog `query-paths` (+ recordings, errors); manual edge exports (limited).
