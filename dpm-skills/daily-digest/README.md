![Daily Digest](../../assets/cover-daily-digest.png)

# `daily-digest`

A **hands-free, strictly read-only** morning briefing automation that runs while you sleep and delivers an executive summary before your workday begins—covering priority emails, today's focus tasks, overdue requests, today's calendar schedule, contextual meeting prep briefs, and 24-hour multi-repository commit activity.

---

## How to Use (Just Ask in Chat — No Terminal Required)

You don't need to run any terminal commands. Just ask your AI assistant in plain English:

* *"Set up my morning digest with Gmail, Linear, Google Calendar, and my GitHub repos delivered to Teams at 7:30 AM on weekdays."*
* *"Run a test of my daily morning digest right now and show me what it looks like."*
* *"Add `acme/mobile-app` to my tracked GitHub repos and prioritize emails from `vp-design@company.com`."*
* *"Pause my automated morning digest schedule until next Monday."*

---

## Requirements: Live Read-Only MCP Servers (Zero Manual Exports)

To save time without requiring daily manual work, `daily-digest` requires **live read-only access** to your Email, Task Manager, Calendar, and (optionally) Code Repositories via **MCP servers** (or authenticated native app connectors built into your AI client). You configure your connections once; after that, your OS scheduler wakes your agent every morning and delivers your briefing automatically.

* **Read-Only by Design:** Configure your MCP servers with read-only scopes (`gmail.readonly`, `calendar.readonly`, `Mail.Read`, `Calendars.Read`, or read-only Jira, Linear, Asana, Notion, GitHub, GitLab, Bitbucket, or Azure Repos tokens). See `references/readonly-mcp-setup.md` for setup examples.

---

## 1. How It Identifies Priority Emails & Stakeholders

Rather than dumping your entire inbox into your morning report, `daily-digest` filters and ranks messages automatically using a four-step triage pipeline:

1. **Time Window & Read-State Filtering:**
   * Scans unread, starred/flagged, or provider-marked **Important** messages from the last **24–48 hours** (or Friday afternoon through Monday morning).
   * Automatically filters out newsletters, promotional tabs, automated system notifications, and receipts.
2. **Automatic Stakeholder & Org Matching (No Manual Org Chart Needed):**
   * **Calendar Attendee Matching:** Cross-references incoming senders against the attendee lists of today's and this week's calendar events. Emails from meeting attendees—or referencing an upcoming meeting's title—are elevated automatically.
   * **Task & Ticket Collaborator Matching:** Matches senders and subject lines against reporters, assignees, and ticket keys (e.g., `DES-142`) from your open Jira, Linear, Asana, or Notion tasks.
   * **Sent-Mail History:** Prioritizes threads where you previously replied or hold an active two-way conversation over cold outreach.
   * **Domain & Role Cues:** Distinguishes internal work-domain teammates from external partners and elevates leadership or partner sign-offs.
3. **Action & Urgency Detection:**
   * Flags messages containing direct asks or deadlines (*"review"*, *"sign-off"*, *"approval"*, *"blocked"*, *"decision needed"*, *"feedback by"*, *"EOD"*).
4. **Calendar & Overdue Cross-Referencing:**
   * Links relevant email threads directly into each meeting's **Meeting Prep Brief** so you have full context before joining, and elevates any email tied to an overdue request.

### Customizing VIP Senders & Keywords (Optional)

You can explicitly pin key stakeholders or project tags in `outputs/digest-config.json`:

```json
{
  "email_platform": "gmail",
  "tasks_platform": "linear",
  "calendar_platform": "google-calendar",
  "vcs_platform": "github",
  "tracked_repos": ["acme/design-system", "acme/checkout-web"],
  "delivery_channel": "teams",
  "mode": "read-only",
  "vip_senders": ["vp-design@company.com", "@keyclient.com"],
  "priority_keywords": ["Design System", "WCAG", "Design Review", "Q1 Roadmap"]
}
```

## 2. Multi-Repository Commit Tracking (Last 24 Hours)

Track recent engineering and design-token commits across multiple project repositories (GitHub, GitLab, Bitbucket, or Azure Repos) without mixing projects together:

* Pass `--vcs github` and `--repos "org/design-system,org/web-app"` during `configure`.
* Each repository is queried individually in read-only mode for commits from the past 24 hours and rendered under its own isolated `### owner/repo` subheading with short SHA, branch, commit message, author, and timestamp.

## 3. Supported Source Platforms (via Read-Only MCP)

* **Email:** Gmail, Microsoft Outlook / 365
* **Task Management:** Jira, Linear, Asana, Notion, Todoist, Google Tasks
* **Calendar:** Google Calendar, Microsoft Outlook Calendar, Apple Calendar
* **Code / Version Control (Optional):** GitHub, GitLab, Bitbucket, Azure Repos

## 4. How to Access Your Daily Digest (Delivery Options)

Choose where your briefing is pushed automatically each morning (`--delivery`). Every run also archives a full Markdown copy at `./outputs/daily-digest-YYYY-MM-DD.md`.

| Delivery Channel | Flag | Environment Variable | Notes |
| :--- | :--- | :--- | :--- |
| Local Markdown File (Default) | `--delivery local` | None | Writes `./outputs/daily-digest-YYYY-MM-DD.md` |
| macOS Notification Banner | `--delivery desktop-notify` | None | Fires macOS Notification Center alert (`--open-file` launches viewer) |
| Microsoft Teams (Workflows) | `--delivery teams` | `TEAMS_DIGEST_WEBHOOK` | Posts an Adaptive Card via Teams Workflows Webhook |
| Slack | `--delivery slack` | `SLACK_DIGEST_WEBHOOK` | Posts formatted `mrkdwn` DM/channel message |
| Google Chat | `--delivery google-chat` | `GCHAT_DIGEST_WEBHOOK` | Posts formatted Google Chat message |
| Discord | `--delivery discord` | `DISCORD_DIGEST_WEBHOOK` | Posts CommonMark message to personal Discord webhook |
| Mattermost | `--delivery mattermost` | `MATTERMOST_DIGEST_WEBHOOK` | Posts CommonMark message via Incoming Webhook |
| Zoom Team Chat | `--delivery zoom` | `ZOOM_DIGEST_WEBHOOK` | Posts via Zoom Incoming Webhook Chatbot |
| Cisco Webex | `--delivery webex` | `WEBEX_DIGEST_WEBHOOK` | Posts Markdown card via Webex Incoming Webhook |
| Telegram | `--delivery telegram` | `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | Sends direct message via Telegram Bot API |

<details>
<summary>Under the Hood: CLI Reference (For Agents & Developers)</summary>

```bash
# 1. Save your live read-only source platforms, tracked repos, and delivery channel
python3 scripts/build_digest.py configure \
  --email gmail \
  --tasks linear \
  --calendar google-calendar \
  --vcs github \
  --repos "acme/design-system,acme/checkout-web" \
  --delivery teams

# 2. Install an automatic weekday 7:30 AM background schedule (macOS launchd / Linux cron / Windows)
python3 scripts/build_digest.py enable-schedule \
  --time "07:30" \
  --days weekdays \
  --agent-cmd claude \
  --install

# 3. Test rendering & formatting immediately against the sample fixture
python3 scripts/build_digest.py render --input examples/sample-morning-data.json --out-dir ./outputs

# 4. Remove the background schedule at any time
python3 scripts/build_digest.py disable-schedule
```

</details>

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=daily-digest)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(daily-digest)%3A%20) (requires a GitHub account)
