# Evidence standards

## Labels

Every finding, hypothesis and chain link carries one label.

| Label | Means |
|---|---|
| **Verified** | Tested against data in this investigation, with the comparison executed. The segment or timing fits, a mechanism is observed or a comparable control behaves as predicted, and at least one alternative is excluded |
| **Hypothesis** | Plausible but untested, or supported only by timing, correlation or a user-supplied report |
| **Unknown** | Can't be determined with the evidence available. Say what is missing |

## Causality

- Timing or correlation alone is a Hypothesis.
- Context (a release, campaign, incident) is a lead. It becomes Verified only after its predicted pattern is tested.
- A plausible explanation is not a root cause. If only a symptom or a localisation is Verified, report that, and say the cause is unknown.
- Failing to isolate a segment is Unknown for localisation. It does not point to a system-wide cause.
- State what evidence would confirm and what would disprove every important hypothesis.

## Controls

A stable control is useful only if it is comparable:
- similar level, trend and seasonality before the onset (check the pre-period, not only the window),
- not exposed to the suspected mechanism,
- same definition, time window and data completeness,
- enough volume to detect a change.

A control that was not run, or is not comparable, is not evidence that the cause is real. A stable control alone doesn't prove causality.

## Check log

Keep a short list of what was done: check, status (`ran`, `empty`, `failed`, `not available`, `skipped (reason)`), and the key result.
- A check that didn't run is never "passed" or "ruled out".
- `empty` (ran, nothing returned) is not "no effect". Say which.
- Report numbers from scripts and queries as returned. Don't recompute them from memory.
- Independent signals count once each. Two readings from the same query are one signal.

## Confidence

| Level | When |
|---|---|
| **High** | Primary finding Verified with an observed mechanism or a comparable-control test, alternatives excluded, data quality clean |
| **Medium** | Verified localisation or timing with a plausible but unconfirmed mechanism, or minor gaps. Also the cap when a control wasn't run or isn't comparable, or an applicable preflight check couldn't run |
| **Low** | Hypothesis only, or correlation without a test |

If no hypothesis survives or the data is missing, the verdict is Inconclusive. Don't force a confidence level.
