# Control-loop / oscillation module [NEW]

For metrics driven by a controller or scheduler (budget pacing, rate limiting, autoscaling, bidding) where the metric alternates over and under target. PostHog's playbooks don't cover this.

Status: design for v2. In v1, treat these cases as eval scenarios where the correct output may be "inconclusive, and here is what data would settle it".

## Recognise it

- Alternating over/under target across days or periods.
- A repeating period that does not match business seasonality.
- A drift that corrects itself, then overshoots.

## Steps

1. **Confirm oscillation** with the shape check. See [shape-classification](../../references/shape-classification.md).
2. **Time-of-period zoom.** Step down until the sawtooth is visible (day to hour). Look for behaviour concentrated at a boundary (the last hour, the day rollover).
3. **Controller inputs vs outputs.** What does the controller observe, how often, with what delay, and what does it change?
4. **Config and code history.** Look at changes to the controller, its parameters, its data source and its schedule around the first oscillation.
5. **Feedback delay and window.** Is the controller reacting to stale or partial data? An incomplete last interval is a classic cause.
6. **Boundary and edge cases.** Rollover, timezone, month-end, caps, minimum or maximum values.
7. **Reproduce in a toy model** if the tool allows it: same logic, same delay, same input.

## What the tool can and can't do

- Good at: discovery and scoping (when it started, what period, which entities, which hour), pulling config history, ruling out common causes.
- Not good at: finding a small-window logic bug without access to controller logic or logs. State this in "couldn't check".

## Worked example to add

Multi-day alternating over/under-pacing traced to a last-hour pacing bug. Fill after walking it through the spine.

## Contract

- **Inputs:** the metric series at fine grain, controller schedule and parameters, config history.
- **Preconditions:** fine-grain data (hourly or finer); controller and config change history.
- **Outputs:** oscillation period, boundary concentration, candidate mechanisms, limitations.
- **Stop conditions:** logic or logs needed to confirm the mechanism are unavailable. Return inconclusive and name them.
- **v1 status:** reference only (v2). Use as an eval scenario in v1.
