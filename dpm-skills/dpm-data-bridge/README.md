# `dpm-data-bridge`

![Status: Untested](https://img.shields.io/badge/Status-Untested-yellow)

Converts messy DPM inputs—pasted Slack threads, Markdown tables, raw Jira/Linear CSV exports, local Excel (`.xlsx`) workbooks, or live Google Sheets / Excel 365 URLs—into validated, schema-compliant JSON and CSV files ready for `program-status-rollup`, `brice-prioritizer`, `measure-results`, `intake-triage`, and `retro-board`.

## Supported Input Formats

- **Local Excel Workbooks (`.xlsx`)**: Native OpenXML parsing using Python's standard library (`zipfile` + `xml.etree.ElementTree`)—no `openpyxl` or `pandas` required.
- **Raw Jira / Linear / Asana CSV Exports**: Normalizes vendor column headers (`Issue Key`, `Summary`, `Assignee`, `Due Date`) to standardized DPM schemas.
- **Markdown Pipe Tables**: Converts `| col | col |` tables into `.csv` or `.json`.
- **Interactive CLI Wizards**: Guided terminal prompts for `measure-results`, `brice-prioritizer`, and `intake-triage`.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r dpm-data-bridge ~/.claude/skills/
```

## Usage Examples

```bash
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
