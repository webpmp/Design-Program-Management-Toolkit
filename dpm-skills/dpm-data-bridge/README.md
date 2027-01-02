![DPM Data Bridge](../../assets/cover-dpm-data-bridge.png)

# `dpm-data-bridge`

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

`dpm-data-bridge` works in two modes: **Live MCP Ingestion** (pulling directly from cloud sheets and issue trackers) and **Local File Conversion** (zero-setup `.xlsx`, CSV, and Markdown conversion). Once installed, your AI agent loads it automatically—or you can invoke `/dpm-data-bridge` directly.

### Option A: Live MCP Ingestion (Google Sheets, Excel 365, Notion, Jira/Linear)

#### 1. Connect an MCP Server
Register the MCP server for your data source in your AI client's MCP settings (Claude Code, Cursor, Gemini CLI, or VS Code) before running the skill:
* **Google Sheets / Workspace:** Enable the Google Sheets & Drive APIs in Google Cloud Console, configure a Google Workspace MCP server with your OAuth credentials, and complete the browser sign-in prompt.
* **Microsoft Excel 365 / OneDrive:** Register an app in Microsoft Entra Admin Center with `Files.ReadWrite` Graph permission and connect a Microsoft 365 / Excel MCP server with your `CLIENT_ID` and `TENANT_ID`.
* **Notion:** Create an internal integration at `https://www.notion.so/my-integrations`, connect a Notion MCP server with your integration token, and share your target page/database with the integration via **••• > Connections**.
* **Jira / Linear:** Generate a personal API token in Atlassian or Linear settings and register the corresponding MCP server in your client.

*(See [`references/mcp-and-excel-setup.md`](./references/mcp-and-excel-setup.md) for full setup details.)*

#### 2. Example MCP Prompts
* *"Pull the 'Q1 Roadmap' tab from this Google Sheet URL and format it for `brice-prioritizer`: `<sheet-url>`"*
* *"Fetch all open Sprint 24 design issues from Jira via MCP and normalize them for `program-status-rollup`."*
* *"Read our Q4 Metrics table from Notion and generate a `measure-results` JSON payload."*

---

### Option B: Local File & Table Conversion (Zero Setup)

If you don't have an MCP server connected, provide a local file or pasted table:
* **Source input:** A local `.xlsx` workbook, a raw Jira/Linear/Asana CSV export (`examples/sample-jira-export.csv`), a Markdown pipe table (`examples/sample-table.md`), or unstructured notes.
* **Target skill:** Which downstream skill you are preparing data for (`program-status-rollup`, `brice-prioritizer`, `measure-results`, `intake-triage`, or `retro-board`).

#### Example Local Prompts
* *"Convert the Q1 BRICE tab in `roadmap.xlsx` into a CSV ready for `brice-prioritizer`."*
* *"Normalize `examples/sample-jira-export.csv` so I can run `program-status-rollup` on it."*

---

### What It Produces
* **Schema-Compliant CSV or JSON:** Clean, validated files written to `./outputs/` (or `./bridge-outputs/`) matching the target skill's required columns or JSON keys.
* **Worksheet Inspection:** Lists available tabs and row counts when given multi-tab `.xlsx` workbooks.
* **Ready-to-Run Handoff:** Saves the normalized file path so it can be passed directly into the downstream skill.

## CLI Examples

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

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=dpm-data-bridge)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(dpm-data-bridge)%3A%20) (requires a GitHub account)
