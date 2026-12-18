#!/usr/bin/env python3
"""
Shareable Daily Digest, Meeting Prep, Multi-Repo Commit & Multi-Channel Delivery Engine.
Uses only Python standard library modules.

Subcommands:
  configure         Saves chosen Email, Task, Calendar, VCS/Repos, and Delivery preferences.
  enable-schedule   Generates/installs an automatic morning OS schedule
                    (macOS launchd, Linux cron, or Windows schtasks) so the digest runs hands-free.
  disable-schedule  Unloads and removes the installed background schedule.
  render            Renders ./outputs/daily-digest-<DATE>.md and dispatches to the chosen
                    delivery channel (local, desktop-notify, teams, slack, google-chat,
                    discord, mattermost, zoom, webex, or telegram).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SAMPLE = SKILL_DIR / "examples" / "sample-morning-data.json"
LAUNCHD_LABEL = "com.dpm-skills.daily-digest"

EMAIL_CHOICES = ["gmail", "outlook"]
TASKS_CHOICES = ["jira", "linear", "asana", "notion", "todoist", "google-tasks"]
CALENDAR_CHOICES = ["google-calendar", "outlook", "apple-calendar"]
VCS_CHOICES = ["none", "github", "gitlab", "bitbucket", "azure-repos"]
DELIVERY_CHOICES = [
    "local",
    "desktop-notify",
    "teams",
    "slack",
    "google-chat",
    "discord",
    "mattermost",
    "zoom",
    "webex",
    "telegram",
]


def parse_date(raw: str) -> date:
    return datetime.strptime(raw.strip()[:10], "%Y-%m-%d").date()


def parse_repo_list(raw_repos: str) -> list[str]:
    seen: set[str] = set()
    repos: list[str] = []
    for part in raw_repos.split(","):
        cleaned = part.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            repos.append(cleaned)
    return repos


def build_agent_invocation(agent_cmd: str) -> str:
    prompt = (
        "Run the daily-digest skill in read-only mode for today and save/deliver the output "
        f"from {SKILL_DIR / 'outputs'}."
    )
    if agent_cmd == "gemini":
        return f'gemini -p "{prompt}"'
    if agent_cmd == "codex":
        return f'codex exec "{prompt}"'
    return f'claude -p "{prompt}"'


def format_for_platform(md_text: str, channel: str, title: str) -> tuple[str, dict[str, Any]]:
    """Formats the digest Markdown into each instant messaging platform's JSON payload."""
    single_star = re.sub(r"\*\*(.+?)\*\*", r"*\1*", md_text)
    trimmed_std = md_text[:3800] + ("\n...(truncated; see full .md file)" if len(md_text) > 3800 else "")
    trimmed_star = single_star[:3800] + ("\n...(truncated; see full .md file)" if len(single_star) > 3800 else "")

    if channel == "teams":
        url = os.environ.get("TEAMS_DIGEST_WEBHOOK", "").strip()
        payload = {
            "type": "message",
            "attachments": [
                {
                    "contentType": "application/vnd.microsoft.card.adaptive",
                    "contentUrl": None,
                    "content": {
                        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                        "type": "AdaptiveCard",
                        "version": "1.4",
                        "body": [
                            {"type": "TextBlock", "text": title, "weight": "Bolder", "size": "Medium", "wrap": True},
                            {"type": "TextBlock", "text": trimmed_std, "wrap": True},
                        ],
                    },
                }
            ],
        }
        return url, payload

    if channel == "slack":
        return os.environ.get("SLACK_DIGEST_WEBHOOK", "").strip(), {"text": trimmed_star}

    if channel == "google-chat":
        return os.environ.get("GCHAT_DIGEST_WEBHOOK", "").strip(), {"text": trimmed_star}

    if channel == "discord":
        short_md = md_text[:1900] + ("\n...(see full .md)" if len(md_text) > 1900 else "")
        return os.environ.get("DISCORD_DIGEST_WEBHOOK", "").strip(), {"content": short_md}

    if channel == "mattermost":
        return os.environ.get("MATTERMOST_DIGEST_WEBHOOK", "").strip(), {"text": trimmed_std}

    if channel == "zoom":
        return os.environ.get("ZOOM_DIGEST_WEBHOOK", "").strip(), {
            "head": {"text": title},
            "body": [{"type": "message", "text": trimmed_std}],
        }

    if channel == "webex":
        return os.environ.get("WEBEX_DIGEST_WEBHOOK", "").strip(), {"markdown": trimmed_std}

    if channel == "telegram":
        token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
        url = f"https://api.telegram.org/bot{token}/sendMessage" if token else ""
        return url, {"chat_id": chat_id, "text": trimmed_std[:3900], "parse_mode": "Markdown"}

    return "", {}


def deliver_digest(md_text: str, channel: str, title: str, out_path: Path, open_file: bool) -> None:
    if channel == "desktop-notify":
        if platform.system().lower() == "darwin":
            script = f'display notification "Saved to {out_path.name}" with title "{title}"'
            subprocess.run(["osascript", "-e", script], check=False)
            print(f"Desktop notification triggered for {out_path.name}")
    elif channel != "local":
        url, payload = format_for_platform(md_text, channel, title)
        if not url:
            print(
                f"Warning: Delivery channel '{channel}' selected, but its webhook/token env var is not set. "
                f"Local Markdown file saved to {out_path}.",
                file=sys.stderr,
            )
        else:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    print(f"Delivered Morning Digest via {channel} (HTTP {resp.status})")
            except urllib.error.URLError as exc:
                print(f"Warning: Delivery via {channel} failed: {exc}", file=sys.stderr)

    if open_file:
        sys_name = platform.system().lower()
        if sys_name == "darwin":
            subprocess.run(["open", str(out_path)], check=False)
        elif sys_name == "windows":
            os.startfile(str(out_path))  # type: ignore[attr-defined]
        else:
            subprocess.run(["xdg-open", str(out_path)], check=False)


def cmd_configure(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = args.out_dir / "digest-config.json"
    tracked_repos = parse_repo_list(args.repos)
    config = {
        "email_platform": args.email,
        "tasks_platform": args.tasks,
        "calendar_platform": args.calendar,
        "vcs_platform": args.vcs,
        "tracked_repos": tracked_repos,
        "delivery_channel": args.delivery,
        "mode": "read-only",
    }
    cfg_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print(f"Saved read-only digest configuration -> {cfg_path.resolve()}")
    return 0


def cmd_enable_schedule(args: argparse.Namespace) -> int:
    hour_str, min_str = args.time.split(":", 1)
    hour, minute = int(hour_str), int(min_str)
    cmd_line = build_agent_invocation(args.agent_cmd)
    system_name = platform.system().lower()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if system_name == "darwin":
        plist_dir = Path.home() / "Library" / "LaunchAgents"
        plist_path = plist_dir / f"{LAUNCHD_LABEL}.plist"
        log_path = args.out_dir.resolve() / "daily-digest-scheduler.log"
        weekdays = [1, 2, 3, 4, 5] if args.days == "weekdays" else [0, 1, 2, 3, 4, 5, 6]
        cal_entries = "\n".join(
            f"""    <dict>
      <key>Weekday</key><integer>{wd}</integer>
      <key>Hour</key><integer>{hour}</integer>
      <key>Minute</key><integer>{minute}</integer>
    </dict>"""
            for wd in weekdays
        )
        plist_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{LAUNCHD_LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string>
    <string>-lc</string>
    <string>{escape(cmd_line)}</string>
  </array>
  <key>StartCalendarInterval</key>
  <array>
{cal_entries}
  </array>
  <key>StandardOutPath</key>
  <string>{escape(str(log_path))}</string>
  <key>StandardErrorPath</key>
  <string>{escape(str(log_path))}</string>
</dict>
</plist>
"""
        preview_path = args.out_dir / f"{LAUNCHD_LABEL}.plist"
        preview_path.write_text(plist_xml, encoding="utf-8")
        print(f"Generated macOS LaunchAgent plist -> {preview_path.resolve()}")
        if args.install:
            plist_dir.mkdir(parents=True, exist_ok=True)
            plist_path.write_text(plist_xml, encoding="utf-8")
            subprocess.run(["launchctl", "unload", str(plist_path)], check=False, capture_output=True)
            subprocess.run(["launchctl", "load", str(plist_path)], check=True)
            print(f"Installed & loaded active LaunchAgent -> {plist_path}")

    elif system_name == "windows":
        days_flag = "/D MON,TUE,WED,THU,FRI" if args.days == "weekdays" else ""
        sch_cmd = (
            f'schtasks /Create /TN "DPM-Daily-Digest" /TR "{cmd_line}" '
            f'/SC WEEKLY {days_flag} /ST {hour:02d}:{minute:02d} /F'
        )
        print(f"Windows Task Scheduler command:\n  {sch_cmd}")
        if args.install:
            subprocess.run(sch_cmd, shell=True, check=True)

    else:
        dow = "1-5" if args.days == "weekdays" else "*"
        cron_line = f"{minute} {hour} * * {dow} {cmd_line} >> {args.out_dir.resolve()}/daily-digest-scheduler.log 2>&1"
        print(f"Linux / POSIX crontab entry:\n  {cron_line}")
        if args.install:
            existing = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=False).stdout
            filtered = [ln for ln in existing.splitlines() if "daily-digest" not in ln]
            filtered.append(cron_line)
            subprocess.run(["crontab", "-"], input="\n".join(filtered) + "\n", text=True, check=True)

    return 0


def cmd_disable_schedule(args: argparse.Namespace) -> int:
    system_name = platform.system().lower()
    if system_name == "darwin":
        plist_path = Path.home() / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
        if plist_path.exists():
            subprocess.run(["launchctl", "unload", str(plist_path)], check=False, capture_output=True)
            plist_path.unlink()
            print(f"Removed macOS LaunchAgent -> {plist_path}")
    elif system_name == "windows":
        subprocess.run('schtasks /Delete /TN "DPM-Daily-Digest" /F', shell=True, check=False)
    else:
        existing = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=False).stdout
        filtered = [ln for ln in existing.splitlines() if "daily-digest" not in ln]
        subprocess.run(["crontab", "-"], input="\n".join(filtered) + "\n", text=True, check=False)
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    today_str = args.date or payload.get("date") or date.today().isoformat()
    today_dt = parse_date(today_str)

    cfg_path = args.out_dir / "digest-config.json"
    saved_cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    delivery = args.delivery or saved_cfg.get("delivery_channel") or "local"

    platforms = payload.get(
        "platforms",
        {
            "email": saved_cfg.get("email_platform", "Gmail"),
            "tasks": saved_cfg.get("tasks_platform", "Jira / Linear"),
            "calendar": saved_cfg.get("calendar_platform", "Google Calendar"),
            "vcs": saved_cfg.get("vcs_platform", "none"),
        },
    )

    emails: list[dict[str, Any]] = payload.get("emails", [])
    tasks: list[dict[str, Any]] = payload.get("tasks", [])
    events: list[dict[str, Any]] = payload.get("events", [])
    commits: list[dict[str, Any]] = payload.get("commits", [])

    # Group commits strictly by repository (preserving configured tracked_repos order first)
    configured_repos: list[str] = saved_cfg.get("tracked_repos", [])
    grouped_commits: dict[str, list[dict[str, Any]]] = {r: [] for r in configured_repos}
    for c in commits:
        repo_name = (c.get("repo") or "unknown/repo").strip()
        grouped_commits.setdefault(repo_name, []).append(c)

    overdue_tasks = []
    today_tasks = []
    for t in tasks:
        due_raw = t.get("due_date", "")
        if due_raw:
            due_dt = parse_date(due_raw)
            if due_dt < today_dt:
                overdue_tasks.append({**t, "days_overdue": (today_dt - due_dt).days})
                continue
        today_tasks.append(t)

    overdue_tasks.sort(key=lambda x: x["days_overdue"], reverse=True)

    title = f"Morning Executive Digest — {today_dt.strftime('%A, %B %d, %Y')}"
    vcs_label = platforms.get("vcs", "none")
    source_line = (
        f"* **Connected Sources (Read-Only):** Email: `{platforms.get('email')}` | "
        f"Tasks: `{platforms.get('tasks')}` | Calendar: `{platforms.get('calendar')}`"
    )
    if vcs_label and vcs_label != "none":
        source_line += f" | Code/VCS: `{vcs_label}`"

    glance_line = (
        f"* **At a Glance:** **{len(emails)}** Priority Emails | "
        f"**{len(overdue_tasks)}** Overdue Requests | "
        f"**{len(today_tasks)}** Focus Tasks | "
        f"**{len(events)}** Scheduled Events"
    )
    if grouped_commits:
        glance_line += f" | **{len(commits)}** Commits Across **{len(grouped_commits)}** Repos"

    lines = [
        f"# {title}",
        "",
        source_line,
        glance_line,
        "",
        "---",
        "",
        "## 1. Overdue Requests & Blockers",
    ]

    if not overdue_tasks:
        lines.append("* None — all requests are on schedule.")
    else:
        for t in overdue_tasks:
            lines.append(
                f"* **[OVERDUE {t['days_overdue']}d]** `{t.get('id', 'TASK')}` **{t['title']}** — *From/Owner:* {t.get('owner', 'N/A')} *(Due: {t['due_date']})*"
            )

    lines.extend(["", "## 2. Priority Tasks to Work on Today"])
    if not today_tasks:
        lines.append("* No tasks scheduled for today.")
    else:
        for t in today_tasks:
            prio = f"[{t['priority']}] " if t.get("priority") else ""
            lines.append(
                f"* [ ] **{prio}{t['title']}** (`{t.get('id', '')}`) — *Status:* {t.get('status', 'In Progress')} | *Due:* {t.get('due_date', 'Today')}"
            )

    lines.extend(["", "## 3. Most Important Emails"])
    if not emails:
        lines.append("* Inbox clear — no high-priority threads flagged.")
    else:
        for e in emails:
            lines.extend(
                [
                    f"* **{e['subject']}** — *From:* {e['sender']} ({e.get('received', 'Recent')})",
                    f"  * *Summary:* {e['summary']}",
                    f"  * *Suggested Action:* {e.get('action_needed', 'Review & reply')}",
                ]
            )

    lines.extend(["", "## 4. Today's Calendar & Meeting Prep Briefs"])
    if not events:
        lines.append("* No meetings scheduled today — open focus block.")
    else:
        for idx, ev in enumerate(events):
            conflict_note = ""
            if idx > 0 and events[idx - 1].get("end_time") == ev.get("start_time"):
                conflict_note = " *(Back-to-back — 0 min buffer)*"
            attendees = ", ".join(ev.get("attendees", [])) or "Solo / Focus Block"
            lines.extend(
                [
                    f"### {ev.get('start_time', '')} – {ev.get('end_time', '')} | {ev['title']}{conflict_note}",
                    f"* **Attendees:** {attendees}",
                ]
            )
            for note in ev.get("prep_notes", []):
                lines.append(f"  * {note}")
            lines.append("")

    if grouped_commits:
        lines.extend(["## 5. Repository Commit Activity (Last 24 Hours)", ""])
        for repo_name, repo_commits in grouped_commits.items():
            count_label = f"{len(repo_commits)} commit" if len(repo_commits) == 1 else f"{len(repo_commits)} commits"
            lines.append(f"### `{repo_name}` ({count_label})")
            if not repo_commits:
                lines.append("* No new commits in the last 24 hours.")
            else:
                for c in repo_commits:
                    short_sha = str(c.get("sha", ""))[:7] or "HEAD"
                    branch = c.get("branch", "main")
                    msg = c.get("message", "").splitlines()[0]
                    author = c.get("author", "Unknown")
                    ts = c.get("timestamp", "")
                    lines.append(
                        f"* `{short_sha}` (**{branch}**) — {msg} — *{author}* ({ts})"
                    )
            lines.append("")

    md_text = "\n".join(lines).strip() + "\n"
    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.out_dir / f"daily-digest-{today_dt.isoformat()}.md"
    out_path.write_text(md_text, encoding="utf-8")
    print(f"Generated Daily Digest -> {out_path.resolve()}")

    deliver_digest(md_text, delivery, title, out_path, args.open_file)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hands-free read-only Daily Digest, Meeting Prep, Multi-Repo Commits & Delivery."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cfg = sub.add_parser("configure", help="Save read-only source, repo & delivery preferences")
    p_cfg.add_argument("--email", required=True, choices=EMAIL_CHOICES)
    p_cfg.add_argument("--tasks", required=True, choices=TASKS_CHOICES)
    p_cfg.add_argument("--calendar", required=True, choices=CALENDAR_CHOICES)
    p_cfg.add_argument("--vcs", choices=VCS_CHOICES, default="none")
    p_cfg.add_argument("--repos", default="", help="Comma-separated owner/repo slugs to track")
    p_cfg.add_argument("--delivery", choices=DELIVERY_CHOICES, default="local")
    p_cfg.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_cfg.set_defaults(func=cmd_configure)

    p_sched = sub.add_parser("enable-schedule", help="Install automatic morning OS schedule")
    p_sched.add_argument("--time", default="07:30")
    p_sched.add_argument("--days", choices=["weekdays", "daily"], default="weekdays")
    p_sched.add_argument("--agent-cmd", choices=["claude", "gemini", "codex"], default="claude")
    p_sched.add_argument("--install", action="store_true")
    p_sched.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_sched.set_defaults(func=cmd_enable_schedule)

    p_dis = sub.add_parser("disable-schedule", help="Remove automatic morning OS schedule")
    p_dis.set_defaults(func=cmd_disable_schedule)

    p_ren = sub.add_parser("render", help="Render & deliver daily digest Markdown")
    p_ren.add_argument("--input", type=Path, default=DEFAULT_SAMPLE)
    p_ren.add_argument("--date", default=None)
    p_ren.add_argument("--delivery", choices=DELIVERY_CHOICES, default=None)
    p_ren.add_argument("--open-file", action="store_true")
    p_ren.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_ren.set_defaults(func=cmd_render)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
