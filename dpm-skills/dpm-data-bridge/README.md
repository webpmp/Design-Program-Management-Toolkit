# `dpm-data-bridge`

![Status: Untested](https://img.shields.io/badge/Status-Untested-yellow)

Converts messy DPM inputs—pasted Slack threads, Markdown tables, raw Jira/Linear CSV exports, local Excel (`.xlsx`) workbooks, or live Google Sheets / Excel 365 URLs—into validated, schema-compliant JSON and CSV files ready for `program-status-rollup`, `brice-prioritizer`, `measure-results`, `intake-triage`, and `retro-board`.

## Supported Input Formats

- **Live MCP Ingestion (Zero-Export Sync)**: Pulls live data directly from **Google Sheets / Google Workspace**, **Microsoft Excel 365 / OneDrive / SharePoint**, **Notion**, and **Jira / Linear** when an active MCP server is connected.
- **Local `.xlsx` / CSV / Markdown Conversion**:
  - **Local Excel Workbooks (`.xlsx`)**: Native OpenXML parsing using Python's standard library (`zipfile` + `xml.etree.ElementTree`)—no `openpyxl` or `pandas` required.
  - **Raw Jira / Linear / Asana CSV Exports**: Normalizes vendor column headers (`Issue Key`, `Summary`, `Assignee`, `Due Date`) to standardized DPM schemas.
  - **Markdown Pipe Tables**: Converts `| col | col |` tables into `.csv` or `.json`.
  - **Interactive CLI Wizards**: Guided terminal prompts for `measure-results`, `brice-prioritizer`, and `intake-triage`.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r dpm-data-bridge ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `dpm-data-bridge` when you ask it to convert an Excel workbook, normalize a Jira/Linear CSV export, or parse a pasted Markdown table for another DPM skill. You can also invoke it directly (for example, `/dpm-data-bridge` in supported clients).

### What to Provide

- **Source input**: A local `.xlsx` workbook, a raw Jira/Linear/Asana CSV export (such as `examples/sample-jira-export.csv`), a Markdown pipe table (`examples/sample-table.md`), or unstructured notes.
- **Target skill**: Which downstream skill you are preparing data for (`program-status-rollup`, `brice-prioritizer`, `measure-results`, `intake-triage`, or `retro-board`).

### Example Prompts

- *"Convert the `Q1 BRICE` tab in `roadmap.xlsx` into a CSV ready for `brice-prioritizer`."*
- *"Normalize `examples/sample-jira-export.csv` so I can run `program-status-rollup` on it."*

### What It Produces

- **Schema-Compliant CSV or JSON**: Clean, validated files written to `./outputs/` matching the target skill's required columns or JSON keys.
- **Worksheet Inspection**: Lists available tabs and row counts when given multi-tab `.xlsx` workbooks.
- **Ready-to-Run Handoff**: Saves the normalized file path so it can be passed directly into the downstream skill.

## Usage Examples

```bash
# --- Option 1: Live MCP Ingestion (Natural-Language Agent Prompts) ---
# Pull a live Google Sheet or Excel 365 tab via MCP and format for BRICE scoring:
# > "Use dpm-data-bridge to read the 'Q1 BRICE' tab from https://docs.google.com/spreadsheets/d/your-sheet-id via MCP and save a normalized CSV to ./outputs/candidates.csv."

# Pull active sprint tickets directly from Jira/Linear via MCP for status rollups:
# > "Use dpm-data-bridge to fetch Sprint 24 design issues from Jira via MCP and save them to ./outputs/sprint-tasks.csv for program-status-rollup."

# --- Option 2: Local CLI Conversion (Zero-Setup Fallback) ---
# List worksheet tabs in a local Excel workbook
python3 scripts/dpm_ingest.py list-sheets roadmap.xlsx

# Extract a specific worksheet tab to CSV or JSON
python3 scripts/dpm_ingest.py from-excel roadmap.xlsx --sheet "Q1 BRICE" --out ./outputs/candidates.csv

# Normalize a raw Jira/Linear CSV export
python3 scripts/dpm_ingest.py normalize-jira examples/sample-jira-export.csv --out ./outputs/sprint-tasks.csv

# Convert a Markdown pipe table to CSV or JSON
python3 scripts/dpm_ingest.py from-md examples/sample-table.md --out ./outputs/converted.csv

# Launch an interactive CLI wizard
python3 scripts/dpm_ingest.py wizard --type measure-results --out ./outputs/metrics.json
```
