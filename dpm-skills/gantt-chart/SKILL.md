---
name: gantt-chart
description: >-
  Generates interactive and presentation-ready Gantt charts with pre-populated sample tasks,
  subtasks/phases, zero-duration diamond milestones, Finish-to-Start dependencies, progress
  indicators (% complete), resource assignments, a vertical current-date ("Today") line, and
  automated Critical Path calculation. Generates schedules in Excel, Word, PowerPoint,
  Google Sheets, Google Docs, and Google Slides. Saves generated files to ./outputs/. Use
  when a DPM builds a project schedule, roadmap timeline, or critical path readout.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Gantt Chart & Critical Path Schedule Generator

Rapidly generate structured, visually clear Gantt charts complete with starter tasks, milestones, dependencies, progress tracking, resource tags, a current-date marker, and Critical Path highlighting across Microsoft Office and Google Workspace formats.

## Workflow

1. **Ask the User to Select Their Target Platform & Scale**
   If not already specified, ask the user:
   - **Target Platform (Required):**
     - **Excel** (`excel`) — Native `.xlsx` workbook with timeline grid, progress `%`, resource tags, and Critical Path flags.
     - **Word** (`word`) — Native `.docx` project schedule document with structured table and Critical Path analysis.
     - **PowerPoint** (`powerpoint`) — Native `.pptx` widescreen slide (`16:9`) with vector task bars, progress fill, diamond milestones, dependency connectors, and vertical "Today" line.
     - **Google Sheets** (`sheets`) — Live sheet via Workspace MCP, or formula-driven `.csv` (`=IF(...)` bar rendering + `TODAY()` check).
     - **Google Docs** (`docs`) — Live doc via Workspace MCP, or rich Markdown/HTML schedule + vector `.svg` chart.
     - **Google Slides** (`slides`) — Google Slides-ready `.pptx` + vector `.svg` timeline.
   - **Timeline Scale:** `days`, `weeks` *(default)*, `months`, or `quarters`.
   - **Project Tasks & Milestones:** Use the user's task list (or accept raw notes / `.xlsx` / Jira export via `dpm-data-bridge`), OR start immediately with the built-in DesignOps starter schedule (`examples/design-system-rollout.json`) so the user has working examples to customize.

2. **Compute Schedule & Critical Path**
   Read `references/critical-path-and-layout.md` and run:
   `python3 scripts/generate_gantt.py --platform <excel|word|powerpoint|sheets|docs|slides|all> --scale <days|weeks|months|quarters> --input <tasks.json_or_builtin> --out-dir ./outputs`
   Verify that the output includes all 9 core features:
   - **Core Visual & Structural:** Left-hand hierarchical Task/Phase list, horizontal Timeline header, horizontal Task Bars, zero-duration Diamond Milestones (`◆`), and Dependency links (`FS` predecessor IDs + connector lines).
   - **Tracking & Planning:** `% Complete` progress shading inside bars, vertical **Current-Date ("Today")** marker, **Resource Assignments** (owner/role tags), and **Critical Path** highlighting (`0` total float).

3. **Present Output Location & Optional Stakeholder Readout**
   - Report the exact saved file path(s) in `./outputs/` and summarize the **Critical Path sequence**, total duration, and any tasks behind schedule relative to the **Today** line.
   - If the user wants to share a quick update in Slack, Email, or Confluence, populate `assets/gantt-followup-templates.md`.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Zero External Python Dependencies:** `scripts/generate_gantt.py` builds `.xlsx`, `.docx`, `.pptx`, `.svg`, `.csv`, and `.md` files using only Python's standard library (`zipfile`, `xml.etree.ElementTree`, `datetime`, `csv`, `json`)—never require `openpyxl`, `python-docx`, or `python-pptx`.
- **Distinguish Milestones Strictly:** Every milestone must have `duration = 0` (`start_date == end_date`) and render as a diamond (`◆`) marker rather than a multi-day task bar.
- **Unformatted Inputs:** If the user provides an existing `.xlsx` workbook, Jira CSV export, or pasted Markdown table, normalize it via `dpm-data-bridge` first before generating the Gantt chart.
