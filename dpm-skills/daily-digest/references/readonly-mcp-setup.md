# Read-Only MCP Server Setup Guide

`daily-digest` is strictly read-only. Configure your MCP servers or native AI client connectors with the minimum read-only scopes listed below.

## 1. Email & Calendar

- **Google Workspace (Gmail & Google Calendar)**
  - Scopes: `https://www.googleapis.com/auth/gmail.readonly`, `https://www.googleapis.com/auth/calendar.readonly`
- **Microsoft 365 (Outlook Mail & Calendar)**
  - Scopes: `Mail.Read`, `Calendars.Read`
- **Apple Calendar**
  - Grant read-only Calendar access to your terminal/agent host in **System Settings → Privacy & Security → Calendars**.

## 2. Task Management

- **Jira:** Create an API token with read-only project/issue permissions (`BROWSE_PROJECTS`).
- **Linear:** Create a Personal API Key or OAuth token with `read` scope only.
- **Asana:** Create a Personal Access Token with read-only workspace access.
- **Notion:** Create an internal integration with **Read content** capability only.
- **Todoist / Google Tasks:** Use `data:read` / `tasks.readonly` scopes.

## 3. Version Control (Optional)

- **GitHub:** Fine-grained Personal Access Token with **Contents: Read-only** and **Metadata: Read-only** on tracked repositories.
- **GitLab:** Personal/Project Access Token with `read_api` and `read_repository` scopes.
- **Bitbucket:** Repository Access Token or App Password with **Repositories: Read**.
- **Azure Repos:** Personal Access Token with **Code (Read)**.

## 4. Delivery Webhooks (Environment Variables)

Export only the webhook/token for your chosen `--delivery` channel in `~/.zshrc` or `~/.bashrc` so background `launchd`/`cron` jobs inherit it:

- `TEAMS_DIGEST_WEBHOOK`
- `SLACK_DIGEST_WEBHOOK`
- `GCHAT_DIGEST_WEBHOOK`
- `DISCORD_DIGEST_WEBHOOK`
- `MATTERMOST_DIGEST_WEBHOOK`
- `ZOOM_DIGEST_WEBHOOK`
- `WEBEX_DIGEST_WEBHOOK`
- `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`
