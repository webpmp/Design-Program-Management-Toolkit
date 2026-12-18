---
name: daily-digest
description: >-
  Hands-free, read-only morning executive briefing skill that gathers priority emails, focus tasks, overdue requests, calendar schedules, meeting prep briefs, and 24-hour multi-repository commit activity. Connects via live read-only MCP servers or authenticated AI app connectors across GitHub, GitLab, Bitbucket, and Azure Repos on a scheduled trigger (macOS launchd, Linux cron, or Windows Task Scheduler). Delivers completed briefings to Local Markdown, macOS Notification Center, Microsoft Teams, Slack, Google Chat, Discord, Mattermost, Zoom Team Chat, Cisco Webex, or Telegram. Use when a DPM wants an automated daily briefing without manual exports or daily input.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "2.1"
---

# Daily Digest & Meeting Prep Briefing (Hands-Free MCP Automation)

Automatically gather, cross-reference, and deliver a morning executive briefing before the user starts work—requiring **zero manual exports, zero copy-pasting, and zero daily prompting**.

## Prerequisites (Required for Hands-Free Execution)

To operate autonomously without user intervention, the user's AI client must have **live read-only access** to their Email, Task Management, Calendar, and (optionally) Version Control platforms via either:

1. **Read-Only MCP Servers** (`gmail.readonly`, `calendar.readonly`, `Mail.Read`, `Calendars.Read`, or read-only API tokens for Jira, Linear, Asana, Notion, Todoist, GitHub, GitLab, Bitbucket, or Azure Repos — see `references/readonly-mcp-setup.md`), OR
2. **Authenticated Native App Connectors** enabled in the user's AI client (e.g., native Gmail, Google Calendar, Outlook, Jira, Linear, Notion, or GitHub integrations).

*Do not ask the user to export CSV/ICS files or paste inbox text. If a required MCP server or connector is missing during setup, guide them once through connecting it so all future morning runs execute automatically.*

## Mode A: One-Time Setup & Background Schedule Installation

1. **Select Live Source Platforms, Tracked Repositories & Delivery Channel**
   Check `outputs/digest-config.json` (or ask the user once during initial setup):
   - **Email Source:** `gmail` or `outlook`
   - **Task Management Source:** `jira`, `linear`, `asana`, `notion`, `todoist`, or `google-tasks`
   - **Calendar Source:** `google-calendar`, `outlook`, or `apple-calendar`
   - **Version Control Source (Optional):** `none`, `github`, `gitlab`, `bitbucket`, or `azure-repos`, plus comma-separated `owner/repo` identifiers (`--repos "org/design-system,org/web-app"`)
   - **Delivery Channel:** `local`, `desktop-notify`, `teams`, `slack`, `google-chat`, `discord`, `mattermost`, `zoom`, `webex`, or `telegram`

2. **Verify Live MCP / Connector Access & Delivery Webhook**
   - Test read access to the selected Email, Task, Calendar, and VCS tools.
   - If an instant messaging delivery channel is chosen (`teams`, `slack`, `google-chat`, `discord`, `mattermost`, `zoom`, `webex`, or `telegram`), verify the matching webhook/token environment variable is exported in the user's shell profile (`~/.zshrc` or `~/.bashrc`) so background cron/`launchd` jobs inherit it.
   - Save non-secret preferences via:
     `python3 scripts/build_digest.py configure --email <email> --tasks <tasks> --calendar <calendar> --vcs <vcs> --repos "<owner/repo1,owner/repo2>" --delivery <channel> --out-dir ./outputs`

3. **Install the Automatic Morning OS Schedule**
   - Run:
     `python3 scripts/build_digest.py enable-schedule --time "07:30" --days weekdays --agent-cmd "<claude|gemini|codex>" --install`
   - This registers a native background job (**macOS `launchd` LaunchAgent**, **Linux `cron`**, or **Windows `schtasks`**) that wakes the agent headlessly each morning, queries the live MCP connectors, saves `./outputs/daily-digest-<YYYY-MM-DD>.md`, and pushes the digest to the chosen delivery channel automatically.
   - To remove the background schedule at any time, run:
     `python3 scripts/build_digest.py disable-schedule`

## Mode B: Autonomous Morning Execution (Read-Only)

When triggered by the OS morning schedule (or invoked directly):

1. **Query Live MCP Connectors for Today (`YYYY-MM-DD`) — Strictly Read-Only**
   - **Priority Emails (Last 24–48 Hours):** Query unread/starred messages from stakeholders, leadership, or active project threads. Discard newsletters, promotions, and automated notifications.
   - **Overdue Requests & Today's Tasks:** Query open tasks assigned to the user, separating overdue items (`due_date < today`) from today's focus priorities.
   - **Today's Calendar & Meeting Prep Briefs:** Query all scheduled events for today, then cross-reference recent emails (last 7 days), open tickets, and recent commits matching each meeting's title or attendees to generate a 2–4 bullet **Meeting Prep Brief** per event.
   - **Repository Commit Activity (Last 24 Hours):** When `vcs_platform != "none"` and `tracked_repos` is configured, query each repository individually via its read-only VCS connector for commits pushed/merged in the last 24 hours (or since Friday afternoon on Mondays). Keep every commit strictly scoped to its `repo` (`owner/repo`) and `branch` with short SHA (`7` chars), author, timestamp, and commit message—never mix commits from different projects into a single list.

2. **Render, Archive & Deliver**
   - Run:
     `python3 scripts/build_digest.py render --input <collected.json> --delivery <channel> --out-dir ./outputs`
   - Archive the full Markdown report to `./outputs/daily-digest-<YYYY-MM-DD>.md` and dispatch it to the configured delivery channel.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Zero Manual User Effort:** Never ask the user to manually export spreadsheets, download `.ics` files, or paste emails/tasks. Rely exclusively on live MCP servers or authenticated client connectors.
- **Strict Read-Only Source Access:** Never send emails, mark messages read, modify tasks, push commits, or edit calendar events when gathering digest data.
- **Strict Repository Isolation:** Always group commit entries under their explicit `owner/repo` heading so multi-project commit streams never confuse or merge across repositories.
- **Zero Secrets in Repo Files:** Store only platform names, repo slugs, and delivery channel names in `outputs/digest-config.json`—read all webhook URLs and bot tokens from environment variables.
