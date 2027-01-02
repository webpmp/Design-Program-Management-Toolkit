![Retro Board](../../assets/cover-retro-board.png)

# `retro-board`

An [Agent Skills](https://agentskills.io)-compatible workflow for Design Program Managers (DPMs) that creates platform-native retrospective boards, links prior sprint retros, tracks attendees, and synthesizes completed feedback into ready-to-post follow-ups for **Email, Slack, Microsoft Teams, or Confluence**.

## 1. How to Create a Retrospective Board

Trigger the skill in your AI coding or workspace assistant (Claude Code, Cursor, Gemini CLI, VS Code):

> *"Set up a retrospective board for **Design System v2** for today. Attendees are Maya, Devon, and Priya."*

1. **Select Your Target Platform:** Choose **Google Sheets**, **Google Docs**, **Notion**, **Miro**, **FigJam**, or **All Local Formats**.
2. **Guided API / Token Setup (If Needed):** If your chosen platform isn't connected yet, the agent walks you through `references/platform-setup-guide.md` to create an API token or enable MCP.
3. **Board Generation:** Live boards return a shareable cloud link; file-based boards are written to `./retro-outputs/`.

## 2. How to Use the Board During Your Retrospective

1. **Top Metadata Header:**
   * **Previous Retrospective Link:** Links directly to the prior sprint's retro board. **Fully editable**—delete, replace, or re-add the link at any time.
   * **Attendees:** Lists participants (editable directly on the board).
2. **Customizable Columns (Default: `Start doing` | `Stop doing` | `Keep doing`):**
   * Add **one suggestion per cell/sticky note**.
   * Rename column headers, drag-and-drop columns to rearrange order, or add extra columns freely.
3. **`ACTION ITEMS` Section (Below the Columns):**
   * Record committed follow-ups (`Action Item`, `Key Learning / Context`, `Owner (DRI)`, `Target Date`, `Status`).

## 3. Selecting Follow-Up Channels & Finding Generated Summaries

After the retro, share the filled board with the agent and specify your follow-up channel(s):

> *"Summarize the completed Design System v2 retro and format the follow-up for **Slack** and **Confluence**."*

* **In-Chat Copy/Paste Block:** Displayed immediately in the response using native syntax (**Slack `mrkdwn`**, **Confluence Storage XHTML**, **Teams Markdown**, or **Rich-Text Email**).
* **Saved Local Files (`./retro-outputs/`):**
  * Boards: `./retro-outputs/<project>-retro-<date>-<platform>.<csv|json|md>`
  * Summaries: `./retro-outputs/<project>-retro-<date>-followup-<channel>.<md|xml|txt>`

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=retro-board)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(retro-board)%3A%20) (requires a GitHub account)
