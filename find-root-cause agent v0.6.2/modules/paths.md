# Paths playbook

For "the path from X to Y changed" or "a different dominant path emerged". Paths are shape metrics: the question is how navigation patterns changed, not just whether an edge count moved. Run [preflight](../references/preflight.md) first and apply the shared stop/continue gate.

1. **Validate the path definition.** Confirm source/start point, end points or grouping, event definition, filters, window, timezone, and whether the query actually constrains the path to the claimed entry point. Do not infer a homepage start if none is configured.
2. **Compare valid windows.** Use equal-length, comparable windows with complete coverage. If a project-wide event cutoff or incomplete period is confirmed, stop behavioral attribution for the affected window; continue only checks that can diagnose the cutoff.
3. **Quantify edges and denominators.** Compare gained/lost edge counts. Check endpoint/source volume when an edge changes or when needed to interpret the movement. Report edge counts as counts unless a valid source-entrant denominator for the same population and window is available; do not call edge-count changes conversion or path-share changes.
4. **Check traffic validity.** Where supported and relevant, determine whether the available sample is human, automation/bot, internal, or test traffic. If only automation-classified paths are available, do not infer human navigation; continue only if a valid human slice can be isolated or the question concerns automation.
5. **Segment conditionally.** Segment only if the aggregate path change is interpretable and a plausible hypothesis predicts a specific segment difference. Skip segmentation when data coverage is invalid or the only sample is irrelevant to the target behavior.
6. **Recordings and errors conditionally.** Inspect recordings or page errors only when valid human traffic exists, an edge or endpoint is localized, and a UI/error mechanism could explain it. Skip these checks when no relevant sessions/events exist or when they cannot distinguish a hypothesis.
7. **Context and instrumentation.** Check releases, flags, experiments, or referrer instrumentation only when timing or a specific hypothesis makes them informative. Timing alone is not causality; do not repeatedly check unrelated context sources.

Traps: reading edge volume as behavior when entry volume changed; interpreting bot-only traffic as customer navigation; comparing a partial event cutoff window with a complete window; inferring conversion from path edges without an entrant denominator; assuming the saved insight's title accurately describes its configured start point.

## Contract
- **Inputs:** edge counts per window for the same start and end points, plus source-entrant counts if rates/shares are required.
- **Needs:** valid comparable windows and an explicit path definition; endpoint/source volume when it affects interpretation.
- **Outputs:** edges that gained or lost volume, denominator-aware interpretation, data-quality limitations, and checks skipped with reasons.
- **Stop:** if the question is really conversion, hand off to the [funnel](funnel.md) playbook. If a confirmed data-quality issue invalidates behavior interpretation, stop broad path attribution and report the issue; run only targeted diagnostics that can explain it.
- **Sources:** Optional PostHog adapter: `query-paths` (+ recordings/errors only when relevant); manual edge exports (limited); equivalent source-specific path data where available.
