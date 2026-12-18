---
name: program-status-rollup
description: >-
  Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. Detects schedule slippage, overdue handoffs, and scope creep across active workstreams. Highlights blockers requiring leadership intervention. Use when a DPM prepares weekly program updates, leadership readouts, or cross-functional health summaries.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Automated Design Ops Status & Risk Synthesizer

Transform noisy cross-functional task lists and team updates into a crisp, decision-oriented executive readout focused on schedule health, handoff readiness, and leadership escalations.

## Workflow

1. **Ingest & Analyze Sprint Data (If CSV Provided)**
   If the user provides a CSV export from Jira, Linear, or Asana, run:
   `python3 scripts/parse_sprint_velocity.py <path-to-tasks.csv> --as-of YYYY-MM-DD --json`
   Capture the calculated RAG status, completion rate, overdue tasks, blocked items, and mid-sprint scope additions.

2. **Apply RAG Health Criteria**
   Read `references/rag-status-criteria.md` to verify the overall program status (**GREEN**, **AMBER**, or **RED**) across both quantitative metrics and qualitative signals (e.g., unresolved engineering dependencies or stakeholder churn).

3. **Distill Signal from Noise**
   Review any pasted Slack threads, meeting notes, or Figma updates alongside the script output:
   - Separate **Completed Wins** (shipped specs, signed-off prototypes) from **In-Progress Noise**.
   - Isolate **Blockers** that require an explicit decision or unblocking action from leadership.
   - Flag **Scope Creep** (tasks added after sprint start) and note its impact on committed handoff dates.

4. **Generate Executive Readout**
   Populate `assets/exec-summary-template.md` with:
   - A 2-sentence executive TL;DR justifying the RAG rating.
   - Specific blockers with named owners and target resolution dates.
   - Upcoming design-to-engineering handoffs for the next 7–14 days.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Lead with Risks, Not Activity:** Executives do not need a list of every Figma frame updated. Highlight milestone outcomes, schedule variances, and decisions needed.
- **No Unexplained Red/Amber:** Every **AMBER** or **RED** status must include a concrete path-to-green mitigation plan and owner.
- **Preserve Accountability:** Always attach a specific DRI (Directly Responsible Individual) and target date to every listed risk or blocker.
