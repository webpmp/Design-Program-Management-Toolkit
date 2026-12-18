---
name: smart-framework
description: >-
  Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives (Specific, Measurable, Achievable, Relevant, Time-bound) complete with Baseline, Desired Outcome, and Success Measurement KPIs. Validates goal quality with an automated Python SMART quality linter (validate_smart.py). Generates platform-native outputs for Google Sheets/CSV, Confluence XHTML, Slack mrkdwn, and Email saved to ./smart-outputs/. Use when a DPM runs quarterly planning, project kick-offs, OKR definition, or program goal setting.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# SMART Framework Goal Definition & KPI Builder

Help Design Program Managers and cross-functional teams translate ambiguous aspirations or root-cause countermeasures into crisp, trackable SMART program objectives with clear baselines and success metrics.

## Workflow

1. **Gather Goal Inputs & Context**
   Extract or ask the user for:
   - **Initiative / Goal Title:** (e.g., *"Reduce Design Review Delays"*)
   - **Core Objective:** What operational or product problem is being solved? *(Note: If the user just ran `five-whys`, pull the `Recommended Action` and `Desired Outcome` directly as inputs.)*
   - **Current Baseline:** Where are we starting today? (e.g., *"Current average stakeholder approval time is 5 business days"* — flag `[TBD — Measure Baseline Before Kick-Off]` if unknown rather than inventing numbers).
   - **Target Horizon:** Quarter (`Q1`–`Q4`), sprint count, or specific `YYYY-MM-DD` date.

2. **Draft All 5 SMART Components + Outcome Metrics**
   Read `references/smart-quality-rubric.md` and populate `assets/smart-goal-template.md`:
   - **Objective:** 1-sentence summary of the goal and its delivery impact.
   - **Specific:** Concrete deliverable, process, or system change (who, what, where).
   - **Measurable:** Quantified target (`%` change, days saved, count, or SLA threshold).
   - **Achievable:** Explicit mechanism, resourcing, or operational lever making the target realistic.
   - **Relevant:** Clear tie to broader DesignOps, product delivery, or quarterly business OKRs.
   - **Time-bound:** Target completion date, quarter, and intermediate milestones.
   - **Baseline:** Starting metric prior to intervention.
   - **Desired Outcome:** Quantified end-state target derived from Baseline + Measurable goal.
   - **Success Measurement:** Leading and lagging KPIs tracked before and after implementation.

3. **Run Automated SMART Quality Check**
   When validating a drafted Markdown goal file, execute:
   ```bash
   python3 scripts/validate_smart.py <path-to-goal.md> --json
   ```
   Fix any flagged blockers (e.g., unquantified metrics, missing baseline, or missing deadline) before finalizing.

4. **Generate Collaborative Plan & Multi-Channel Follow-Ups**
   - **Quarterly / Kick-Off Planning Sheet:** Run:
     ```bash
     python3 scripts/generate_smart_plan.py create --program "<Program Name>" --quarter "<Q1 2027>" --out-dir ./smart-outputs
     ```
     to generate an import-ready Google Sheets/Excel `.csv` and `.md` tracker.
   - **Stakeholder Alignment Summary:** Ask which channel(s) the DPM wants to share the finalized SMART goal in (**Confluence**, **Slack**, or **Email**), populate the matching template from `assets/`, save it via `scripts/generate_smart_plan.py save-summary`, and display it inside a fenced copy/paste block.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **No Unquantified "Weasel Words":** Never leave terms like *"improve"*, *"faster"*, *"streamline"*, or *"better"* in the **Measurable** or **Desired Outcome** fields without pairing them with a concrete number, percentage, or SLA.
- **Never Fabricate Baselines:** If the user does not know their starting baseline metric, explicitly insert `[TBD — Measure Baseline Before Kick-Off]` and include baseline capture as Milestone 1.
- **Platform-Native Formatting:** Use Confluence Storage Format XHTML (`<table>`, `<ac:structured-macro>`) for Confluence and strict Slack `mrkdwn` (`*bold*`, `•` bullets) for Slack.
