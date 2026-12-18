---
name: dpm-data-bridge
description: >-
  Converts messy DPM inputs into validated, schema-compliant JSON and CSV files ready for program-status-rollup, brice-prioritizer, measure-results, intake-triage, and retro-board. Ingests live Google Sheets, Microsoft Excel 365, Notion, or Jira/Linear via MCP servers, plus local Excel (.xlsx) workbooks, CSV exports, and Markdown tables. Includes a zero-dependency Python converter (dpm_ingest.py) with native .xlsx sheet extraction and interactive CLI wizards. Use when a DPM wants to pull or prepare data for another skill without manually formatting CSV or JSON files.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.1"
---

# DPM Data Bridge: MCP & Zero-Friction File Ingestion

Eliminate manual CSV and JSON formatting across the DPM Skills suite by pulling data directly from connected MCP servers or normalizing local Excel workbooks, Jira exports, and pasted tables into skill-ready payloads.

## Ingestion Priority: Live MCP First, Local Script Fallback

1. **Check for Active MCP Servers First (Zero-Export Mode)**
   Before asking the user to export or download a file, check whether any of these MCP integrations are active in the current session:
   - **Google Workspace / Sheets MCP:** Read rows directly from a shared Google Sheets URL or sheet ID.
   - **Microsoft 365 / Excel MCP:** Read worksheet tabs directly from a OneDrive or SharePoint `.xlsx` workbook.
   - **Notion MCP:** Query a Notion database or page table directly.
   - **Jira / Linear MCP:** Fetch sprint issues, statuses, assignees, and due dates directly from the active project/sprint without exporting a CSV.
   If a matching MCP tool is available, extract the records in memory, normalize them to the target schema in `references/schema-mappings.md`, and save the clean `.csv` or `.json` to `./bridge-outputs/` for the downstream skill.

2. **Guided MCP & Excel Setup (If Cloud URL Provided Without Active MCP)**
   If the user provides a cloud URL (Google Sheets, Excel 365, Notion, or Jira) and no matching MCP server is connected:
   - Read `references/mcp-and-excel-setup.md` to walk them step-by-step through connecting the relevant MCP server in their client (Claude Code, Cursor, Gemini CLI, VS Code), OR
   - Offer the immediate zero-setup fallback: download/export as `.xlsx` or `.csv` and run `scripts/dpm_ingest.py`.

3. **Local File & CLI Conversion (`scripts/dpm_ingest.py`)**
   When working with local files or pasted text, read `references/schema-mappings.md` and run the matching command:
   - **List tabs in an `.xlsx` workbook:**
     `python3 scripts/dpm_ingest.py list-sheets <workbook.xlsx>`
   - **Extract an `.xlsx` tab to CSV or JSON:**
     `python3 scripts/dpm_ingest.py from-excel <workbook.xlsx> --sheet "<SheetName>" --out ./bridge-outputs/data.csv`
   - **Normalize a raw Jira / Linear CSV export:**
     `python3 scripts/dpm_ingest.py normalize-jira <export.csv> --out ./bridge-outputs/sprint-tasks.csv`
   - **Convert a pasted Markdown table:**
     `python3 scripts/dpm_ingest.py from-md <notes.md> --out ./bridge-outputs/converted.csv`
   - **Interactive CLI Wizard:**
     `python3 scripts/dpm_ingest.py wizard --type <measure-results|brice-prioritizer|intake-triage> --out ./bridge-outputs/payload.json`

4. **Hand Off to Target Skill**
   Confirm the saved file path in `./bridge-outputs/` and pass it directly into the downstream skill.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **MCP Before Manual Export:** Always check if an active MCP server can read the user's cloud sheet or ticket board directly before asking them to download a file.
- **Zero External Python Dependencies:** Rely strictly on `scripts/dpm_ingest.py` (Python stdlib `zipfile` + `xml.etree.ElementTree` for `.xlsx`) so it runs without `pip install`.
- **Never Overwrite Source Files:** Always write normalized outputs into `./bridge-outputs/` rather than modifying original user files.
