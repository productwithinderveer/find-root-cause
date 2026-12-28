# Step 2: Classify the shape

The shape decides which module and which suspects come first.

| Shape | How to recognise | Typical suspects | First move |
|---|---|---|---|
| Step change | Instant and sustained | Deploy, flag, tracking change, pricing or policy change | Known changes, then version/flag breakdown |
| Spike or dip, then recovery | Short, returns to baseline | Incident, outage, one-off campaign | Zoom one grain down, errors/logs |
| Gradual drift | Slow monotonic move | Mix shift, product decay, saturation, competitor | Mix vs rate decomposition |
| Oscillation | Alternating over/under, repeating period | Control-loop or scheduler bug (pacing), batch timing | no playbook yet (see `docs/future/control-loop.md`); time-of-period zoom |
| One-segment level shift | Aggregate barely moves, one slice does | Platform, browser, geo, partner issue | Segment localisation |

## Interval zoom

A one-hour cliff points to an incident or deploy. A sustained shift points to something broader. Step down one grain at a time. If the shape changes at a finer grain (a smooth day turns out to be hourly sawtooth), reclassify.
