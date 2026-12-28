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


## Recommendations: diagnose before intervening

Keep investigation and remediation separate. A finding that identifies a likely release, provider, segment or failure point does not by itself justify changing production.

Use this action hierarchy:

1. **Verify and localise** — identify the affected metric, step, segment, system or time window. Check whether the evidence supports a behavioural change, a data-quality issue, or both.
2. **Investigate the mechanism** — recommend the smallest diagnostic check that can confirm or disprove the leading hypothesis. Tie the check to the observed evidence.
3. **Mitigate only when justified** — recommend an operational mitigation only when an observed mechanism supports it and the expected benefit outweighs the risk.
4. **Rollback only conditionally** — do not make rollback the default recommendation. Recommend it only when evidence links the change to the failure, the rollback is technically safe, and the expected risk of leaving the change in place exceeds rollback risk.

For every material recommendation, state:
- **Evidence:** the verified finding that motivates the action.
- **Action:** the specific diagnostic or mitigation step.
- **Decision gate:** what result would justify proceeding, and what result would argue against it.
- **Risk or limitation:** any material uncertainty, operational risk or missing evidence.

Do not use a diagnostic action and an intervention as interchangeable alternatives. For example, “diff the release” is an investigation; “roll back the release” is an intervention and requires a higher evidence threshold.

When the cause is not verified, prefer language such as:
- “Compare the release diff with the affected flow and inspect the relevant error traces.”
- “If the diff or traces confirm the suspected mechanism, assess a targeted mitigation.”
- “Do not roll back solely on temporal alignment.”

Avoid unsupported directives such as “roll back or diff the release.” Do not recommend changing product behaviour, budgets, campaigns, provider routing or production configuration unless the evidence supports the mechanism and the recommendation includes an appropriate decision gate.
