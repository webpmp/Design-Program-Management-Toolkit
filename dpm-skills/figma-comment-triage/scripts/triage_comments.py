"""Zero-dependency Figma comment triage and closure-tracking script."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

NOISE_EXACT = {
    "i like this!",
    "i like this",
    "looks good",
    "looks great",
    "looks good!",
    "looks great!",
    "love it",
    "love it!",
    "nice",
    "nice!",
    "following",
    "+1",
    "same",
    "bump",
    "subscribed",
    "lgtm",
}

BOT_AUTHORS = {"figma-bot", "github-bot", "bot", "system"}

MUST_DO_KEYWORDS = (
    "blocker",
    "wrong spec",
    "wrong token",
    "token",
    "missing",
    "broken",
    "accessibility",
    "required",
    "spacing spec",
    "reopened",
)

SOON_KEYWORDS = (
    "align",
    "alignment",
    "design system",
    "follow-up",
    "sync",
    "cross-team",
    "copy",
)

NITPICK_KEYWORDS = (
    "typo",
    "layer name",
    "nitpick",
    "minor",
    "polish",
)

CONFLICT_REUSE_TERMS = ("reuse", "existing component", "use existing")
CONFLICT_NEW_TERMS = ("new component", "build a new", "create a new")


def _is_emoji_only(text: str) -> bool:
    stripped = re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE)
    return len(stripped) == 0 and len(text.strip()) > 0


def is_noise(author: str, message: str) -> bool:
    """Return True if the comment is praise, meta, emoji-only, or from a bot."""
    author_l = (author or "").strip().lower()
    if author_l in BOT_AUTHORS or author_l.endswith("[bot]"):
        return True
    msg = (message or "").strip()
    if not msg:
        return True
    if msg.lower() in NOISE_EXACT:
        return True
    return _is_emoji_only(msg)


def rewrite_task(message: str) -> str:
    """Strip conversational prefixes and return a concise task string."""
    cleaned = re.sub(
        r"^(blocker:|reopened:|fyi:|note:|minor:)\s*",
        "",
        message.strip(),
        flags=re.IGNORECASE,
    )
    return cleaned.strip()


def classify_tier(message: str) -> str:
    """Classify a comment message into Blockers, Follow-Ups, or Polish."""
    msg_l = message.lower()
    if any(kw in msg_l for kw in MUST_DO_KEYWORDS):
        return "Blockers"
    if any(kw in msg_l for kw in NITPICK_KEYWORDS):
        return "Polish"
    if any(kw in msg_l for kw in SOON_KEYWORDS):
        return "Follow-Ups"
    return "Follow-Ups"


def parse_comments_input(raw_text: str, suffix: str = ".json") -> list[dict[str, Any]]:
    """Parse Figma comments from JSON, CSV, or plain text."""
    text = raw_text.strip()
    if not text:
        return []

    if suffix.lower() == ".json" or text.startswith("{") or text.startswith("["):
        data = json.loads(text)
        if isinstance(data, dict):
            return list(data.get("comments", []))
        if isinstance(data, list):
            return list(data)

    if suffix.lower() == ".csv" or ("," in text.splitlines()[0] and "message" in text.splitlines()[0].lower()):
        reader = csv.DictReader(io.StringIO(text))
        rows: list[dict[str, Any]] = []
        for idx, row in enumerate(reader, start=1):
            rows.append(
                {
                    "id": row.get("id") or f"csv-{idx}",
                    "parent_id": row.get("parent_id") or None,
                    "message": row.get("message", ""),
                    "user": {"handle": row.get("author") or row.get("user") or "unknown"},
                    "created_at": row.get("created_at") or "",
                    "resolved_at": row.get("resolved_at") or None,
                    "page": row.get("page") or "Default",
                    "frame": row.get("frame") or "Unknown Frame",
                }
            )
        return rows

    # Plain text fallback: one comment per line ("author: message" or "message")
    items: list[dict[str, Any]] = []
    for idx, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        if ":" in line:
            author, msg = line.split(":", 1)
        else:
            author, msg = "unknown", line
        items.append(
            {
                "id": f"txt-{idx}",
                "parent_id": None,
                "message": msg.strip(),
                "user": {"handle": author.strip()},
                "created_at": "",
                "resolved_at": None,
                "page": "Default",
                "frame": "Unknown Frame",
            }
        )
    return items


def group_threads(raw_comments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group replies under their root comment; thread resolution comes from root."""
    roots: dict[str, dict[str, Any]] = {}
    replies_by_parent: dict[str, list[dict[str, Any]]] = {}

    for c in raw_comments:
        cid = str(c.get("id", ""))
        pid = c.get("parent_id")
        if pid:
            replies_by_parent.setdefault(str(pid), []).append(c)
        else:
            roots[cid] = dict(c)

    threads: list[dict[str, Any]] = []
    for cid, root in roots.items():
        root_copy = dict(root)
        root_copy["replies"] = replies_by_parent.get(cid, [])
        threads.append(root_copy)
    return threads


def detect_conflicts(open_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flag pairs of open items on the same frame that contradict each other."""
    by_frame: dict[str, list[dict[str, Any]]] = {}
    for item in open_items:
        by_frame.setdefault(item["frame"], []).append(item)

    conflicts: list[dict[str, Any]] = []
    for frame, items in by_frame.items():
        reuse_items = [i for i in items if any(t in i["message"].lower() for t in CONFLICT_REUSE_TERMS)]
        new_items = [i for i in items if any(t in i["message"].lower() for t in CONFLICT_NEW_TERMS)]
        if reuse_items and new_items:
            conflicts.append(
                {
                    "frame": frame,
                    "items": reuse_items + new_items,
                    "summary": f"Conflicting component direction on {frame}: reuse existing vs build new Design System component.",
                }
            )
    return conflicts


def triage_comments(
    raw_comments: list[dict[str, Any]],
    previous_ledger: dict[str, Any] | None = None,
    pages: list[str] | None = None,
    now_iso: str | None = None,
) -> dict[str, Any]:
    """Run full triage pipeline and return action list, closure diff, and updated ledger."""
    now = now_iso or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    page_filter = {p.strip().lower() for p in pages} if pages else None

    prev_items_by_id: dict[str, dict[str, Any]] = {}
    if previous_ledger:
        for item in previous_ledger.get("items", []):
            prev_items_by_id[str(item["id"])] = item

    threads = group_threads(raw_comments)

    skipped_noise = 0
    skipped_scope = 0
    open_items: list[dict[str, Any]] = []
    resolved_items: list[dict[str, Any]] = []
    updated_ledger_items: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    newly_resolved = 0
    reopened_items: list[dict[str, Any]] = []
    new_items: list[dict[str, Any]] = []
    still_open_count = 0

    for thread in threads:
        cid = str(thread.get("id", ""))
        author = (thread.get("user") or {}).get("handle") or "unknown"
        message = thread.get("message", "")
        page = thread.get("page") or "Default"
        frame = thread.get("frame") or "Unknown Frame"
        created_at = thread.get("created_at") or now
        is_resolved = thread.get("resolved_at") is not None

        if page_filter and page.lower() not in page_filter:
            skipped_scope += 1
            continue

        if not is_resolved and is_noise(author, message):
            skipped_noise += 1
            continue

        seen_ids.add(cid)
        prev = prev_items_by_id.get(cid)
        tier = classify_tier(message)
        task = rewrite_task(message)

        if is_resolved:
            if prev and prev.get("status") == "open":
                newly_resolved += 1
            elif not prev:
                newly_resolved += 1
            ledger_entry = {
                "id": cid,
                "status": "addressed",
                "tier": tier,
                "author": author,
                "frame": frame,
                "page": page,
                "task": task,
                "first_seen": prev["first_seen"] if prev else created_at,
                "last_seen": now,
                "runs_open": 0,
            }
            resolved_items.append(ledger_entry)
            updated_ledger_items.append(ledger_entry)
            continue

        # Open thread
        reopened = bool(prev and prev.get("status") in {"addressed", "verified"})
        if reopened:
            reopened_items.append({"id": cid, "frame": frame, "author": author, "task": task})
            runs_open = 1
        elif prev:
            still_open_count += 1
            runs_open = int(prev.get("runs_open", 1)) + 1
        else:
            runs_open = 1
            new_items.append({"id": cid, "frame": frame, "author": author, "task": task})

        aging_flag = tier == "Blockers" and runs_open >= 3
        item_record = {
            "id": cid,
            "status": "open",
            "tier": tier,
            "author": author,
            "frame": frame,
            "page": page,
            "task": task,
            "message": message,
            "created_at": created_at,
            "first_seen": prev["first_seen"] if prev else created_at,
            "last_seen": now,
            "runs_open": runs_open,
            "aging_flag": aging_flag,
            "reopened": reopened,
        }
        open_items.append(item_record)
        updated_ledger_items.append(
            {
                "id": cid,
                "status": "open",
                "tier": tier,
                "author": author,
                "frame": frame,
                "page": page,
                "task": task,
                "first_seen": item_record["first_seen"],
                "last_seen": now,
                "runs_open": runs_open,
            }
        )

    disappeared_items: list[dict[str, Any]] = []
    for pid, prev in prev_items_by_id.items():
        if pid not in seen_ids and prev.get("status") == "open":
            disappeared_items.append(
                {
                    "id": pid,
                    "frame": prev.get("frame", "Unknown Frame"),
                    "author": prev.get("author", "unknown"),
                    "task": prev.get("task", ""),
                    "flag": "disappeared — frame deleted?",
                }
            )

    conflicts = detect_conflicts(open_items)
    conflict_ids = {i["id"] for c in conflicts for i in c["items"]}

    tiers: dict[str, list[dict[str, Any]]] = {
        "Blockers": [],
        "Follow-Ups": [],
        "Polish": [],
    }
    for item in open_items:
        if item["id"] not in conflict_ids:
            tiers[item["tier"]].append(item)

    prev_count = len(prev_items_by_id)
    closure_summary = (
        f"{prev_count} items last run — {newly_resolved} resolved, "
        f"{still_open_count} still open, {len(new_items)} new"
    )

    return {
        "closure_summary": closure_summary,
        "tiers": tiers,
        "conflicts": conflicts,
        "reopened": reopened_items,
        "disappeared": disappeared_items,
        "skipped": {"noise": skipped_noise, "out_of_scope": skipped_scope},
        "ledger": {"run_date": now, "items": updated_ledger_items},
    }


def format_output(result: dict[str, Any], fmt: str = "markdown") -> str:
    """Render triage result as Markdown, Slack mrkdwn, or email-ready text."""
    if fmt == "json":
        return json.dumps(result, indent=2)

    bold = "*" if fmt == "slack" else "**"
    lines: list[str] = []
    lines.append(f"{bold}Closure Summary:{bold} {result['closure_summary']}")
    lines.append(
        f"{bold}Skipped:{bold} {result['skipped']['noise']} noise/bot, "
        f"{result['skipped']['out_of_scope']} out of scope"
    )

    if result["reopened"]:
        lines.append("")
        lines.append(f"{bold}Reopened Items:{bold}")
        for r in result["reopened"]:
            lines.append(f"- [{r['id']}] ({r['frame']}, @{r['author']}) {r['task']}")

    if result["disappeared"]:
        lines.append("")
        lines.append(f"{bold}Disappeared Items:{bold}")
        for d in result["disappeared"]:
            lines.append(f"- [{d['id']}] ({d['frame']}) {d['task']} — {d['flag']}")

    tier_labels = [
        ("Blockers", "Before Next Design Review (Blockers)"),
        ("Follow-Ups", "Medium Priority (Follow-Ups)"),
        ("Polish", "Whenever You Have Time (Polish)"),
    ]
    for key, label in tier_labels:
        items = result["tiers"][key]
        lines.append("")
        lines.append(f"{bold}{label}{bold}")
        if not items:
            lines.append("- None")
            continue
        for item in items:
            age = " [AGING: 3+ runs]" if item["aging_flag"] else ""
            lines.append(
                f"- [{item['id']}] ({item['frame']}, @{item['author']}, {item['created_at']}) "
                f"{item['task']}{age}"
            )

    if result["conflicts"]:
        lines.append("")
        lines.append(f"{bold}Needs Decision{bold}")
        for c in result["conflicts"]:
            lines.append(f"- {c['summary']}")
            for item in c["items"]:
                lines.append(f"  - [{item['id']}] (@{item['author']}) {item['task']}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Triage Figma comments and track closure.")
    parser.add_argument("input_file", help="Path to exported Figma comments (JSON, CSV, or text).")
    parser.add_argument("--ledger", help="Path to previous run's ledger JSON.", default=None)
    parser.add_argument("--out-ledger", help="Path to write updated ledger JSON.", default=None)
    parser.add_argument("--pages", help="Comma-separated page names to include.", default=None)
    parser.add_argument(
        "--format",
        choices=["markdown", "slack", "email", "json"],
        default="markdown",
        help="Output format.",
    )
    parser.add_argument("--json", action="store_true", help="Alias for --format json.")
    args = parser.parse_args()

    input_path = Path(args.input_file)
    raw_comments = parse_comments_input(input_path.read_text(encoding="utf-8"), input_path.suffix)
    prev_ledger = (
        json.loads(Path(args.ledger).read_text(encoding="utf-8")) if args.ledger else None
    )
    pages = [p.strip() for p in args.pages.split(",") if p.strip()] if args.pages else None

    result = triage_comments(raw_comments, previous_ledger=prev_ledger, pages=pages)
    if args.out_ledger:
        Path(args.out_ledger).write_text(json.dumps(result["ledger"], indent=2), encoding="utf-8")

    fmt = "json" if args.json else args.format
    print(format_output(result, fmt=fmt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
