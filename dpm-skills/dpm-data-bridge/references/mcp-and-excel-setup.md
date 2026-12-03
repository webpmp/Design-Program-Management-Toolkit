# MCP & Excel Connection Setup Guide

Use this guide when a user wants to connect live cloud spreadsheets or issue trackers via MCP, or work with local `.xlsx` files.

## 1. Live MCP Connections (Recommended for Zero-Export Sync)

To let your AI client read boards and spreadsheets directly without downloading files, enable the corresponding MCP server in your client settings (Claude Code, Cursor, Gemini CLI, or VS Code):

* **Google Sheets / Google Workspace MCP:**
  1. Enable the Google Sheets and Google Drive APIs in Google Cloud Console and download OAuth desktop credentials.
  2. Register a Google Workspace MCP server in your client and complete the browser OAuth sign-in prompt.
* **Microsoft Excel 365 / OneDrive / SharePoint MCP:**
  1. Register an app in Microsoft Entra Admin Center with Microsoft Graph `Files.ReadWrite` delegated permission.
  2. Configure a Microsoft 365 / Graph MCP server in your client with your `CLIENT_ID` and `TENANT_ID`.
* **Notion MCP:**
  1. Create an internal integration at `https://www.notion.so/my-integrations` and copy the integration secret.
  2. Connect the Notion MCP server in your client and invite the integration to your parent Notion page via **••• > Connections**.
* **Jira / Linear MCP:**
  1. Generate a personal API token in Atlassian Account Settings (Jira) or Linear Settings > API.
  2. Add the Jira or Linear MCP server to your client configuration.

## 2. Local Excel Workbooks (`.xlsx`) — Zero Setup Required

`scripts/dpm_ingest.py` parses `.xlsx` OpenXML archives natively using Python's built-in `zipfile` and `xml.etree.ElementTree` modules:
* List worksheet tabs: `python3 scripts/dpm_ingest.py list-sheets workbook.xlsx`
* Extract a tab to CSV or JSON: `python3 scripts/dpm_ingest.py from-excel workbook.xlsx --sheet "Q1 BRICE" --out ./bridge-outputs/candidates.csv`
