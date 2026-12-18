#!/usr/bin/env python3
"""
Generates collaborative 5 Whys Root Cause Analysis worksheets (create) and saves
platform-native follow-up summaries (save-summary) to ./5whys-outputs/.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return clean or "5whys"


def build_sheets_csv(
    out_path: Path,
    topic: str,
    run_date: str,
    problem: str,
    branches: int,
    retro_link: str | None,
) -> Path:
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([f"5 Whys Root Cause Analysis: {topic} ({run_date})"])
        writer.writerow(["Linked Retro / Ticket:", retro_link or "(Optional — paste URL here)"])
        writer.writerow(
            [
                "Facilitation Rule:",
                "Focus on processes and systems, not individuals. Read backward using 'Therefore...' to verify logic.",
            ]
        )
        writer.writerow([])
        writer.writerow(["PROBLEM STATEMENT:", problem or "[Define specific, observable issue here]"])
        writer.writerow([])

        headers = ["Step", "Primary Causal Path (Answer)", "Supporting Evidence / Data"]
        for b in range(2, branches + 1):
            headers.extend([f"Branch {b} Causal Path (Optional)", f"Branch {b} Evidence"])
        writer.writerow(headers)

        for i in range(1, 6):
            row = [f"Why {i}:", "", ""]
            for _ in range(2, branches + 1):
                row.extend(["", ""])
            writer.writerow(row)

        writer.writerow([])
        writer.writerow(["ANALYSIS & NEXT STEPS"])
        writer.writerow(["Root Cause:", ""])
        writer.writerow(["Recommended Action (Countermeasure):", ""])
        writer.writerow(["Action Owner (DRI) & Target Date:", ""])
        writer.writerow(["Desired Outcome:", ""])
        writer.writerow(["How Success Will Be Measured (Metrics):", ""])
        writer.writerow(["Key Takeaway:", ""])
    return out_path


def build_notion_json(
    out_path: Path,
    topic: str,
    run_date: str,
    problem: str,
    retro_link: str | None,
) -> Path:
    children: list[dict[str, Any]] = [
        {
            "object": "block",
            "type": "callout",
            "callout": {
                "icon": {"type": "emoji", "emoji": "🔍"},
                "rich_text": [
                    {"type": "text", "text": {"content": "Problem Statement: "}, "annotations": {"bold": True}},
                    {"type": "text", "text": {"content": problem or "[Define observable bottleneck here]"}},
                ],
            },
        }
    ]
    if retro_link:
        children.append(
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": "Linked Retro / Ticket: "}, "annotations": {"bold": True}},
                        {"type": "text", "text": {"content": retro_link}},
                    ]
                },
            }
        )

    for i in range(1, 6):
        children.append(
            {
                "object": "block",
                "type": "numbered_list_item",
                "numbered_list_item": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"Why {i}: "}, "annotations": {"bold": True}},
                        {"type": "text", "text": {"content": "[Question] -> Answer: [Systemic cause]"}},
                    ]
                },
            }
        )

    children.append({"object": "block", "type": "divider", "divider": {}})
    children.append(
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "Analysis & Next Steps"}}]},
        }
    )

    summary_fields = [
        "Root Cause",
        "Recommended Action",
        "Desired Outcome",
        "How Success Will Be Measured",
        "Key Takeaway",
    ]
    rows = [
        {
            "object": "block",
            "type": "table_row",
            "table_row": {
                "cells": [
                    [{"type": "text", "text": {"content": field}, "annotations": {"bold": True}}],
                    [{"type": "text", "text": {"content": ""}}],
                ]
            },
        }
        for field in summary_fields
    ]
    children.append(
        {
            "object": "block",
            "type": "table",
            "table": {
                "table_width": 2,
                "has_column_header": False,
                "has_row_header": True,
                "children": rows,
            },
        }
    )

    payload = {
        "properties": {
            "title": {"title": [{"type": "text", "text": {"content": f"5 Whys: {topic} ({run_date})"}}]}
        },
        "children": children,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def build_miro_json(out_path: Path, topic: str, run_date: str, problem: str) -> Path:
    steps = [
        ("PROBLEM STATEMENT", problem or "Define observable issue", "light_yellow"),
        ("WHY 1", "Why did this happen?", "light_blue"),
        ("WHY 2", "Why did that occur?", "light_blue"),
        ("WHY 3", "Why did that occur?", "light_blue"),
        ("WHY 4", "Why did that occur?", "light_blue"),
        ("WHY 5 (ROOT CAUSE)", "Systemic / process root cause", "light_pink"),
        ("COUNTERMEASURE & METRICS", "Action, DRI, Outcome & Success Metric", "light_green"),
    ]
    spacing_x = 340
    api_calls: list[dict[str, Any]] = [
        {
            "endpoint": "POST /v2/boards/{board_id}/texts",
            "body": {
                "data": {"content": f"5 Whys Root Cause Analysis: {topic} ({run_date})"},
                "position": {"x": 0, "y": -260},
                "geometry": {"width": 900},
            },
        }
    ]

    for idx, (label, prompt, color) in enumerate(steps):
        x = idx * spacing_x
        api_calls.append(
            {
                "endpoint": "POST /v2/boards/{board_id}/shapes",
                "body": {
                    "data": {"content": f"<strong>{label}</strong><br/><br/>{prompt}", "shape": "round_rectangle"},
                    "style": {"fillColor": color},
                    "position": {"x": x, "y": 0},
                    "geometry": {"width": 260, "height": 240},
                },
            }
        )

    out_path.write_text(
        json.dumps({"board_title": f"5 Whys: {topic} ({run_date})", "api_calls": api_calls}, indent=2),
        encoding="utf-8",
    )
    return out_path


def build_markdown(
    out_path: Path,
    topic: str,
    run_date: str,
    problem: str,
    retro_link: str | None,
) -> Path:
    lines = [
        f"# 5 Whys Root Cause Analysis: {topic} ({run_date})",
        "",
        f"* **Linked Retro / Ticket:** {retro_link or 'N/A'}",
        "",
        "## Problem Statement",
        problem or "[Define the specific operational bottleneck or symptom here]",
        "",
        "## Causal Chain",
        "1. **Why 1:** [Question]",
        "   * **Answer:** [System/process observation]",
        "2. **Why 2:** [Question]",
        "   * **Answer:** [System/process observation]",
        "3. **Why 3:** [Question]",
        "   * **Answer:** [System/process observation]",
        "4. **Why 4:** [Question]",
        "   * **Answer:** [System/process observation]",
        "5. **Why 5:** [Question]",
        "   * **Answer:** [Underlying systemic root cause]",
        "",
        "## Analysis & Next Steps",
        "* **Root Cause:** ",
        "* **Recommended Action:** ",
        "* **Desired Outcome:** ",
        "* **How Success Will Be Measured:** ",
        "* **Key Takeaway:** ",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def cmd_create(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    base = f"{slugify(args.topic)}-5whys-{args.date}"

    targets = ["sheets", "notion", "miro", "markdown"] if args.platform == "all" else [args.platform]
    generated: list[tuple[str, Path]] = []

    for t in targets:
        if t == "sheets":
            p = build_sheets_csv(
                args.out_dir / f"{base}-sheets.csv", args.topic, args.date, args.problem, args.branches, args.retro_link
            )
            generated.append(("Google Sheets / Excel CSV", p))
        elif t == "notion":
            p = build_notion_json(
                args.out_dir / f"{base}-notion.json", args.topic, args.date, args.problem, args.retro_link
            )
            generated.append(("Notion API Block JSON", p))
        elif t == "miro":
            p = build_miro_json(args.out_dir / f"{base}-miro.json", args.topic, args.date, args.problem)
            generated.append(("Miro API v2 Causal Chain JSON", p))
        elif t == "markdown":
            p = build_markdown(
                args.out_dir / f"{base}.md", args.topic, args.date, args.problem, args.retro_link
            )
            generated.append(("Markdown / Docs", p))

    print(f"Generated 5 Whys Worksheet: {args.topic} ({args.date})")
    print(f"Output Directory: {args.out_dir.resolve()}")
    for label, path in generated:
        print(f"  - {label}: {path}")
    return 0


def cmd_save_summary(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ext_map = {
        "confluence": "xml",
        "slack": "txt",
        "email": "md",
    }
    ext = ext_map[args.channel]
    base = f"{slugify(args.topic)}-5whys-{args.date}-followup-{args.channel}.{ext}"
    out_path = args.out_dir / base

    if args.content_file:
        text = Path(args.content_file).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    out_path.write_text(text, encoding="utf-8")
    print(f"Saved {args.channel.upper()} 5 Whys follow-up summary to: {out_path.resolve()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate collaborative 5 Whys worksheets and save native follow-up summaries."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_create = subparsers.add_parser("create", help="Create a collaborative 5 Whys worksheet")
    p_create.add_argument("--topic", required=True, help="Short title for the problem/bottleneck")
    p_create.add_argument("--problem", default="", help="Initial problem statement text")
    p_create.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_create.add_argument(
        "--platform",
        choices=["sheets", "notion", "miro", "markdown", "all"],
        default="sheets",
        help="Target collaborative format",
    )
    p_create.add_argument(
        "--branches",
        type=int,
        default=1,
        help="Number of causal branches in spreadsheet output (default: 1)",
    )
    p_create.add_argument("--retro-link", default=None, help="Optional URL to linked retrospective")
    p_create.add_argument("--out-dir", type=Path, default=Path("./5whys-outputs"), help="Output directory")
    p_create.set_defaults(func=cmd_create)

    p_sum = subparsers.add_parser("save-summary", help="Save a platform-native follow-up summary")
    p_sum.add_argument("--topic", required=True, help="Short title for the problem/bottleneck")
    p_sum.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sum.add_argument(
        "--channel",
        required=True,
        choices=["confluence", "slack", "email"],
        help="Target follow-up channel",
    )
    p_sum.add_argument("--content-file", help="Optional path to content file (reads stdin if omitted)")
    p_sum.add_argument("--out-dir", type=Path, default=Path("./5whys-outputs"), help="Output directory")
    p_sum.set_defaults(func=cmd_save_summary)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
