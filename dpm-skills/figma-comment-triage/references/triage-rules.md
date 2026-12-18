# Triage Rules & Scheduling Guide

## 1. Noise Filtering Patterns

Drop the following from the action list, while reporting a count of skipped items:
- **Praise:** *"I like this!"*, *"Looks great"*, *"Love it"*, *"Nice!"*, emoji-only comments (e.g., `👍`, `❤️`, `🔥`).
- **Meta comments:** *"Following"*, *"+1"*, *"Same"*, *"Bump"*, *"Subscribed"*.
- **Bot / system comments:** Automated notifications or comments authored by known bot accounts (`figma-bot`, `github-bot`, `[bot]`).
- **Out-of-scope pages:** When `--pages` is specified, comments on other pages are excluded from triage and counted in the skipped report.

> [!IMPORTANT]
> Never drop resolved threads (`resolved_at` non-null on the root comment). Move them to the ledger as `addressed`.

## 2. Priority Tier Rules

- **Before Next Design Review (Must Do):** Blockers, wrong specs/tokens/values, broken flows, missing states, accessibility failures, required component updates.
- **Medium Priority (Soon):** Cross-team alignment, Design System contributions, follow-up syncs, copy/content review.
- **Whenever You Have Time (Nitpicks):** Layer-name typos, minor spacing/alignment polish, cosmetic tweaks.
- **Conflicts / Needs Clarification:** Two or more commenters on the same frame/topic contradict each other (e.g., one asks to reuse an existing component while another asks to build a new Design System component). Never silently pick a side.

## 3. Ledger & Closure Diff Rules

- **Aging:** Track `runs_open` for each open item. Flag **Must Do** items with `runs_open >= 3`.
- **Newly Resolved:** `resolved_at` is non-null on the thread root → status becomes `addressed`.
- **Reopened:** Previous status was `addressed` (or `verified`), but `resolved_at` is now `null` → status becomes `open` and item is flagged as **Reopened**.
- **Disappeared:** Present in previous ledger as `open`, absent from current pull without being resolved → flag as `"disappeared — frame deleted?"`.

## 4. Scheduled Runs (Read-Only & Idempotent)

Run the triage script on a schedule (e.g., the evening before or morning of a recurring design review) using a personal access token scoped to `file_comments:read` only, stored in `FIGMA_TOKEN` (never hardcoded or logged). Because the Figma REST API has no endpoint to resolve a comment, read-only behavior is enforced by the token scope.

### macOS (`launchd`)

Save `~/Library/LaunchAgents/com.dpm.figma-comment-triage.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.dpm.figma-comment-triage</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>/path/to/dpm-skills/figma-comment-triage/scripts/triage_comments.py</string>
    <string>/path/to/comments-export.json</string>
    <string>--ledger</string>
    <string>/path/to/ledger.json</string>
    <string>--out-ledger</string>
    <string>/path/to/ledger.json</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key><integer>2</integer>
    <key>Hour</key><integer>8</integer>
    <key>Minute</key><integer>30</integer>
  </dict>
</dict>
</plist>
```

Enable / disable:
```bash
launchctl load ~/Library/LaunchAgents/com.dpm.figma-comment-triage.plist
launchctl unload ~/Library/LaunchAgents/com.dpm.figma-comment-triage.plist
```

### Linux (`cron`)

```cron
30 8 * * 2 /usr/bin/python3 /path/to/triage_comments.py /path/to/comments-export.json --ledger /path/to/ledger.json --out-ledger /path/to/ledger.json > /path/to/triage-summary.md
```

### Windows (Task Scheduler)

```powershell
schtasks /Create /TN "FigmaCommentTriage" /TR "python3 C:\path\to\triage_comments.py C:\path\to\comments-export.json --ledger C:\path\to\ledger.json --out-ledger C:\path\to\ledger.json" /SC WEEKLY /D TUE /ST 08:30
```
