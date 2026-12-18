---
name: retro-board
description: >-
  Creates a collaborative retrospective board titled "<Project Name> Retrospective - <DATE>"
  on the user's chosen platform (Google Sheets, Google Docs, Notion, Miro, FigJam, or
  local files) with editable, reorderable columns (Start doing, Stop doing, Keep doing),
  single-suggestion cells per column, optional attendees list, a toggleable link to the
  previous retrospective board, and an ACTION ITEMS section below. Guides users through API/MCP
  setup if unconfigured. Synthesizes completed retrospectives into platform-native follow-up
  summaries (Email, Slack mrkdwn, Microsoft Teams, or Confluence XHTML) and saves outputs
  to ./retro-outputs/. Use when a DPM sets up a retrospective, links prior retro boards,
  or summarizes retro action items.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "2.2"
---

# Collaborative Retrospective Generator & Multi-Channel Synthesizer

Manage the full retrospective lifecycle across the team's preferred collaboration stack: (1) platform selection and API/MCP onboarding, (2) creating structured retro boards with attendee tracking, reversible previous-retro links, atomic cells, and action items, and (3) generating and saving platform-native follow-up summaries.

## Mode A: Platform Selection & Connection Setup

1. **Ask the User to Select Their Board Platform**
   If not already specified, ask the user which platform they want to build the retro board on:
   - **Google Sheets** *(Live sheet via Workspace MCP, or native `.csv` with `=HYPERLINK`)*
   - **Google Docs** *(Live doc via Workspace MCP, or formatted Markdown table)*
   - **Notion** *(Live page via Notion MCP, or Notion API Block JSON)*
   - **Miro** *(Live frames & sticky notes via Miro API v2, or REST JSON payload)*
   - **FigJam** *(Drag-and-drop sticky-note `.csv`)*
   - **Local All-Formats Bundle** *(Generates `.csv`, `.json`, and `.md` in `./retro-outputs/`)*

2. **Check Connections & Walk Through Setup**
   - Run `python3 scripts/check_connections.py --json` to inspect environment tokens (`NOTION_API_KEY`, `MIRO_ACCESS_TOKEN`, `GOOGLE_APPLICATION_CREDENTIALS`) and check if Workspace/Notion MCP tools are active.
   - If the selected platform is **unconfigured**, read `references/platform-setup-guide.md` and guide the user step-by-step through obtaining their token or enabling the MCP server before creating the board.

## Mode B: Create & Use the Retrospective Board

1. **Confirm Board Inputs**
   - **Project / Sprint Name:** (Ask if missing)
   - **Date:** `YYYY-MM-DD` (default to today)
   - **Columns:** Default to `["Start doing", "Stop doing", "Keep doing"]` (editable, reorderable, and expandable).
   - **Attendees (Optional):** Comma-separated names (or leave blank as an editable slot).
   - **Previous Retrospective Link (Optional / Auto-Detected):** Check `./retro-outputs/` or prior session URLs for the same project. Include a removable/editable `Previous Retrospective` link unless the user requests `--no-prev-retro`.

2. **Generate the Board**
   - **If Live MCP / API Is Connected:** Create `<Project Name> Retrospective - <DATE>` directly in Google Sheets, Google Docs, Notion, or Miro with:
     - Top metadata rows for `Previous Retrospective` (editable hyperlink) and `Attendees`.
     - Editable column headers (`Start doing`, `Stop doing`, `Keep doing`) with **15 empty single-suggestion cells** per column.
     - A separated **`ACTION ITEMS`** section below (`Action Item`, `Key Learning / Context`, `Owner (DRI)`, `Target Date`, `Status`).
     - Output the live shareable URL and explain how participants add one suggestion per cell and drag/edit columns.
   - **Local / File-Based Generation:** Run:
     `python3 scripts/generate_retro.py create --project "<Project Name>" --date "<YYYY-MM-DD>" --platform "<sheets|docs|notion|miro|figjam|all>" --attendees "<Names>" --prev-retro "<URL_or_Path>" --out-dir ./retro-outputs`
     Report the exact file path(s) created in `./retro-outputs/`.

## Mode C: Synthesize Action Items & Generate Native Follow-Up Summaries

When the user provides a completed retro board (pasted text, CSV/JSON file, or cloud URL):

1. **Ask Which Follow-Up Application(s) to Format For**
   Ask the user where they plan to post the summary (or default to **Email + Slack** if unspecified):
   - **Email** (`email`) -> Rich-text/HTML-ready email (`assets/followup-email-template.md`)
   - **Slack** (`slack`) -> Native Slack `mrkdwn` (`assets/followup-slack-template.md`)
   - **Microsoft Teams** (`teams`) -> Teams Markdown table (`assets/followup-teams-template.md`)
   - **Confluence** (`confluence`) -> Confluence Storage Format XHTML (`assets/followup-confluence-template.md`)

2. **Synthesize Learnings & Save + Display Summary**
   - Review the `Previous Retrospective` link (if present) to flag recurring themes.
   - Cluster participant suggestions into 3–5 **Key Learnings** and extract concrete **Action Items** with `Owner (DRI)` and `Target Date` (`[Needs Owner]` if blank).
   - Populate the selected template(s) from `assets/` using native formatting for each target app.
   - Save the generated follow-up file(s) to `./retro-outputs/<project>-retro-<date>-followup-<channel>.<md|xml|txt>` using `python3 scripts/generate_retro.py save-summary ...` AND display the formatted output in a fenced copy/paste block in chat, explicitly telling the user where the saved file is located.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Platform-Native Syntax Only:** Never output raw Markdown tables for Slack (use Slack `mrkdwn` bullets and `<url|label>` links), and always provide Confluence Storage Format XHTML (`<ac:task-list>`) when Confluence is selected.
- **One Suggestion Per Cell:** Keep participant cells atomic so cards/rows can be clustered cleanly.
- **Editable Previous-Retro Link:** Keep the previous retrospective link in an editable cell/callout so the DPM can remove, replace, or restore it at any time.
- **Never Store Secrets in Repo Files:** Keep API tokens in environment variables or MCP client configs—never inside `SKILL.md` or `./retro-outputs/`.
- **Never Auto-Send or Auto-Post:** Always present generated summaries for copy/paste or draft review first.
