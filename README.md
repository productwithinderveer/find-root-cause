# /find-root-cause

**Move faster from metric anomalies to informed decisions.**

An evidence-first, context-aware root cause analysis (RCA) skill for product teams and analysts.

`v0.6.2` · Built by Inderveer Singh (Veer)

## Why I built this

A dashboard can tell me that conversion dropped. The work starts when I have to figure out whether the drop is real, where it originated, what changed around that time and what we should investigate next.

I wanted to reduce the repetitive work involved in that process without compromising the quality of the analysis. Rather than build another analytics platform, I built a reusable investigation methodology that an AI assistant can execute using the data and business context available to it.

## What is it?

An AI skill is a reusable set of instructions, reference material and supporting scripts that guides an AI assistant through a specific task. `/find-root-cause` gives the assistant a structured approach to investigating metric movements.

It is not a standalone application, a monitoring service or a replacement for an analyst. The assistant provides the reasoning and tool execution; the skill provides the investigation method.

```mermaid
flowchart LR
    A[AI assistant] --> D[find-root-cause]
    B[Analytics / files] --> D
    C[Company context - optional] --> D
    D --> E[Evidence-backed RCA]
```

## How it investigates

| Stage | What the skill does |
| --- | --- |
| Intake | Understand the question and select relevant, accessible evidence. |
| Validate | Check metric definitions, data quality, completeness and comparison windows. |
| Quantify | Establish what changed, when and by how much. |
| Decompose | Identify contributing segments, funnel steps or metric components. |
| Investigate | Prioritise and test competing explanations, including relevant company changes. |
| Report | Deliver a concise verdict, evidence, uncertainties and the next diagnostic action. |

The skill uses metric-specific playbooks for trends, funnels, retention, lifecycle, stickiness, navigation paths, distributions and revenue or ratio metrics. Python scripts handle supported baseline and attribution calculations rather than leaving arithmetic to the model.

## Company context

Analytics data can show where a problem occurred. Company context can help explain what to investigate.

The optional context pack can include product releases, tracking changes, experiments, feature flags, campaign edits, incidents, pricing changes and operational events. Maintain one record per relevant change, with its timestamp, affected scope and source reference where available.

The skill ranks relevant changes by timing, scope, plausible mechanism and evidence quality before testing them against the data.

**Company context should narrow and prioritise the investigation, not dictate the conclusion.** A release that coincides with a drop is a hypothesis, not proof of causality.

## Data sources and portability

The RCA methodology is separate from the data-access layer. It does not require a particular analytics vendor.

| Source | Status |
| --- | --- |
| PostHog via MCP (Model Context Protocol) | Implemented and tested |
| CSV / XLSX | Implemented and tested |
| Amplitude dashboard exports | Evaluated through the manual file workflow |
| Pasted tables, SQL results, logs and context notes | Accepted through the manual adapter |
| Native Amplitude / Mixpanel integrations | Connectivity assessed; dedicated adapters not implemented |
| Live SQL warehouses, GitHub and deployment systems | Potential future adapters |

The skill is designed for skill-compatible AI assistants, including GitHub Copilot in VS Code, Claude Code, OpenAI Codex and Cursor. Project execution has been validated in VS Code with Copilot; the other environments have not been independently validated for this skill.

## Getting started

### 1. Install the skill

Download or clone this repository and open it as a workspace in VS Code with GitHub Copilot Chat and agent skills enabled. The skill folder should be located at:

```text
.github/skills/find-root-cause-v0.6.2/
```

Keep `SKILL.md` and its supporting directories together. For another assistant, follow its agent-skill installation convention and preserve the same relative file structure.

Requirements: a compatible AI assistant with file-reading and tool-execution capabilities; Python 3.9+ for the calculation scripts; a compatible workbook reader for XLSX inputs. For live PostHog investigations, configure and authorise the PostHog MCP server separately.

### 2. Provide evidence

Use a readable CSV/XLSX file, pasted data, or an accessible PostHog insight. Optionally maintain `company-context/company-context.csv` inside the skill folder or supply relevant change logs separately. No MCP connection is required for file-based investigations.

### 3. Ask a question

Invoke the skill in your assistant (where slash-command discovery is supported):

```text
/find-root-cause-v0.6.2 Why did retention drop?
```

Other examples:

- Why did checkout conversion fall?
- Explain the DAU decline.
- Why did acquisition costs increase?
- What changed after launch?

If the command is not listed, check the assistant's skill discovery settings and folder placement, or explicitly ask it to load the skill's `SKILL.md`.

## What the output looks like

The response starts with a verdict, followed by quantified evidence and a practical next step. Findings are separated into **Verified**, **Hypothesis** and **Unknown**.

For example, in an investigation using an Amplitude FinTech dashboard export:

| | Finding |
| --- | --- |
| Verdict | Apparent conversion decline; behavioural regression not confirmed. |
| Verified | Bank-connection-to-transfer conversion fell from 10.95% (23/210) to 5.95% (11/185) across the compared weeks. The later week was marked incomplete. |
| Hypothesis | Incomplete conversion cohorts may account for the apparent decline. |
| Unknown | The conversion window and segment-level breakdown were not available. |
| Next action | Re-evaluate fully matured cohorts using a consistent conversion window. |

This is a condensed example from a file-based evaluation, not a live Amplitude integration. An inconclusive result is valid when the evidence does not support a causal claim.

## Testing and evaluation

The project has been evaluated on four PostHog demo investigations (retention, purchase funnel, DAU and homepage paths), an Amplitude-exported FinTech workbook, and synthetic SaaS activation and checkout datasets.

Evaluation focuses on analytical correctness, data-quality awareness, causal discipline, actionability, execution effort and reporting clarity. PostHog's native `investigate-metric` skill was used as a reference benchmark.

**31/31 Python script tests passed** in v0.6.2. These are unit tests, not 31 end-to-end RCA investigations.

One recorded retention investigation across versions illustrates the execution-efficiency work:

| Version | Recorded steps | Elapsed time |
| --- | ---: | ---: |
| v0.4 | 106 | 15 min |
| v0.5 | 61 | 5 min |
| v0.6.2 | 21 | 2 min |

These are individual observed runs, not a controlled benchmark. Data snapshots, session context and execution conditions may differ. Step counts are not API-call counts or monetary cost. The figures do not establish a general speedup or superiority over another skill.

To run the script tests from the skill directory:

```bash
python3 -m unittest discover -s scripts/tests
```

## Architecture

```text
.github/skills/find-root-cause-v0.6.2/
├── SKILL.md           # Entry point and investigation policy
├── references/        # Shared methods and evidence standards
├── modules/           # Metric-specific and context playbooks
├── adapters/          # Manual and PostHog data access
├── company-context/   # Optional operating-history template
├── scripts/           # Deterministic calculations and tests
├── evals/             # Evaluation methodology and fixtures
└── docs/              # Design notes and version history
```

## Version evolution

| Version | Main focus |
| --- | --- |
| v0.4 | Core RCA methodology and metric playbooks |
| v0.5 | Investigation discipline, data-quality gates and stop rules |
| v0.6 | Company-context intake and correlation |
| v0.6.1 | Evidence reuse and more efficient workbook processing |
| v0.6.2 | Platform-independent source selection |

## Limitations and next steps

The quality of the investigation depends on the available evidence, metric definitions, assistant capabilities and data permissions. Aggregate exports may not support actor-level or segment-level diagnostics. The skill cannot establish causality from correlation alone.

Next priorities are controlled repeatability benchmarks, more reliable execution telemetry, further reduction of redundant tool calls, validation across AI assistants and additional data-source adapters.

## Attribution and licence

This project adapts parts of the structure, analytical playbooks and ideas from [PostHog](https://github.com/PostHog/posthog)'s open-source `investigate-metric` skill. Credit to the PostHog team for the original work.

See the repository's licence and third-party notices for applicable terms. The upstream copyright and permission notices must be retained for adapted material.

---

Built by **Inderveer Singh (Veer)** — a project at the intersection of product analytics, decision science and agentic AI.
