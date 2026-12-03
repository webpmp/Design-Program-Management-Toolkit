---
name: dpm-data-bridge
description: >-
  Converts messy DPM inputs—pasted Slack threads, Markdown tables, raw Jira/Linear CSV
  exports, local Excel (.xlsx) workbooks, or live Google Sheets / Excel 365 URLs—into
  validated, schema-compliant JSON and CSV files ready for program-status-rollup,
  brice-prioritizer, measure-results, intake-triage, and retro-board. Includes a
  zero-dependency Python converter (dpm_ingest.py) with native .xlsx sheet extraction
  and interactive CLI wizards. Use when a DPM wants to prepare data for another skill
  without manually formatting CSV or JSON files.
license: Apache-2.0
metadata:
  author: design-ops
  version: "1.0"
---

# DPM Data Bridge: Zero-Friction File & Spreadsheet Ingestion

Eliminate manual CSV and JSON formatting across the DPM Skills suite by extracting, normalizing, and converting everyday workplace artifacts into skill-ready payloads.

## Supported Input Sources

1. **Local Excel Workbooks (`.xlsx`):** Reads any worksheet tab natively using Python's standard library (no third-party packages required) and exports clean `.csv` or `.json`.
2. **Live Cloud Spreadsheets (Microsoft Excel 365 / OneDrive & Google Sheets):**
   - If Microsoft 365 / Excel MCP or Google Workspace MCP is active, reads the target workbook/sheet directly.
   - If unconfigured, guides the user via `references/excel-connection-guide.md` or processes an exported `.xlsx`/`.csv` file locally.
3. **Raw Jira / Linear / Asana CSV Exports:** Automatically maps vendor column headers (`Issue Key`, `Summary`, `Assignee`, `Due Date`) to standardized DPM skill schemas (`references/schema-mappings.md`).
4. **Pasted Markdown Tables or Unstructured Notes:** Parses pipe tables (`| col | col |`) or raw bulleted notes into structured `.csv` or `.json`.
5. **Interactive CLI Wizard (`wizard`):** Prompts the user step-by-step in the terminal to generate valid JSON/CSV files without touching raw syntax.

## Workflow

1. **Identify Source Input & Target Skill**
   Determine what the user has (e.g., an `.xlsx` file, a Jira CSV export, a pasted table, or raw notes) and which downstream skill needs the data (`program-status-rollup`, `brice-prioritizer`, `measure-results`, `intake-triage`, or `retro-board`).

2. **Convert & Normalize Data**
   Read `references/schema-mappings.md` to confirm the target schema, then execute the matching command:
   - **From Excel (`.xlsx`):**
     `python3 scripts/dpm_ingest.py from-excel <workbook.xlsx> --sheet "<SheetName>" --out ./outputs/data.csv`
   - **From Raw Jira / Linear CSV:**
     `python3 scripts/dpm_ingest.py normalize-jira <export.csv> --out ./outputs/sprint-tasks.csv`
   - **From Markdown Table:**
     `python3 scripts/dpm_ingest.py from-md <notes.md> --out ./outputs/converted.csv`
   - **Interactive Terminal Wizard:**
     `python3 scripts/dpm_ingest.py wizard --type <measure-results|brice-prioritizer|intake-triage> --out ./outputs/payload.json`

3. **Hand Off to Target Skill**
   Confirm the saved file path in `./outputs/` and immediately pass it into the downstream skill's script or workflow.

## Guardrails

- **Zero External Dependencies:** Rely strictly on `scripts/dpm_ingest.py` (Python stdlib `zipfile` + `xml.etree.ElementTree` for `.xlsx`) so the skill runs out-of-the-box on any machine without `pip install`.
- **Inspect Sheets First:** When given an `.xlsx` workbook with multiple tabs, run `python3 scripts/dpm_ingest.py list-sheets <workbook.xlsx>` first if the target tab name is ambiguous.
- **Never Overwrite Source Files:** Always write normalized outputs into `./outputs/` (or `/tmp/`) rather than modifying the user's original `.xlsx` or Jira export.
