# Connecting Microsoft Excel & Google Sheets to DPM Skills

## 1. Local Excel Files (`.xlsx`) — Works Immediately (Zero Setup)
`scripts/dpm_ingest.py` parses `.xlsx` OpenXML archives natively using Python's built-in `zipfile` and `xml.etree.ElementTree` modules:
- List tabs in a workbook:
  `python3 scripts/dpm_ingest.py list-sheets roadmap.xlsx`
- Extract a specific tab to CSV or JSON:
  `python3 scripts/dpm_ingest.py from-excel roadmap.xlsx --sheet "Q1 BRICE" --out ./outputs/candidates.csv`

---

## 2. Live Microsoft Excel 365 / OneDrive / SharePoint (Microsoft Graph API / MCP)
To let your agent read and update cloud Excel workbooks directly:
1. Open the [Microsoft Entra Admin Center](https://entra.microsoft.com/) -> **App registrations** -> **New registration** (`DPM Skills Excel Bridge`).
2. Under **API permissions**, add **Microsoft Graph** -> **Delegated permissions** -> `Files.ReadWrite` and `User.Read`.
3. Configure a Microsoft 365 / Excel MCP server in your AI client (Claude Code, Cursor, Gemini CLI) with your `CLIENT_ID` and `TENANT_ID`, or export an access token to:
   ```bash
   export MS_GRAPH_TOKEN="your_graph_access_token"
   ```
4. **Quick Alternative (No Azure App Needed):** In Excel for the Web or Desktop, click **File > Save a Copy > Download a Copy (`.xlsx`)** and point `dpm_ingest.py from-excel` at the downloaded file.
