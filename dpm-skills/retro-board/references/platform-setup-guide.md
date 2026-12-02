# Platform Setup Guide for `retro-board`

Use this guide when `scripts/check_connections.py` reports a platform as `UNCONFIGURED` and the user wants to create live cloud boards instead of local files.

## 1. Google Sheets & Google Docs (Workspace MCP or Service Account)
- **Option A (Recommended — Google Workspace MCP):** Enable the Google Workspace MCP server in your AI client (Claude Code, Cursor, Gemini CLI, or VS Code) and authenticate via OAuth.
- **Option B (Service Account):**
  1. Create a Google Cloud project and enable the **Google Sheets API** and **Google Drive API**.
  2. Create a Service Account, download the JSON key, and set:
     ```bash
     export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
     ```
- **Local Fallback:** `generate_retro.py --platform sheets` produces a `.csv` with `=HYPERLINK(...)` formulas; `--platform docs` produces a Markdown table.

## 2. Notion (Notion MCP or Integration Token)
- **Option A (Recommended — Notion MCP):** Enable the official Notion MCP server in your client.
- **Option B (Integration Token):**
  1. Go to [notion.so/my-integrations](https://www.notion.so/my-integrations) and create an internal integration.
  2. Share your target parent page/database with the integration.
  3. Set:
     ```bash
     export NOTION_API_KEY="secret_..."
     ```
- **Local Fallback:** `generate_retro.py --platform notion` outputs a ready-to-POST Notion API Block JSON payload.

## 3. Miro (Miro REST API v2)
1. Create a Miro Developer app at [miro.com/app/settings/user-profile/apps](https://miro.com/app/settings/user-profile/apps) with `boards:write` scope.
2. Install the app to your team and copy the OAuth access token:
   ```bash
   export MIRO_ACCESS_TOKEN="eyJ..."
   ```
- **Local Fallback:** `generate_retro.py --platform miro` outputs a Miro API v2 payload JSON with frames and sticky notes.

## 4. FigJam
- No API token required. Run `generate_retro.py --platform figjam` and drag-and-drop the generated `.csv` directly onto a FigJam canvas to create sticky notes.
