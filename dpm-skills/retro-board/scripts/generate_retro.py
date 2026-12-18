#!/usr/bin/env python3
"""
Platform-native Retrospective Board & Follow-Up Summary generator.

Subcommands:
  create        Generates board files for sheets, docs, notion, miro, figjam, or all.
  save-summary  Writes a platform-formatted follow-up summary (email, slack, teams, confluence)
                into ./retro-outputs/ so the DPM has a persistent local copy.

Usage:
  python3 scripts/generate_retro.py create --project "Design System v2" --platform sheets \
      --attendees "Maya Lin, Devon Brooks" --prev-retro "https://docs.google.com/spreadsheets/d/prev"

  python3 scripts/generate_retro.py save-summary --project "Design System v2" \
      --channel slack --content-file /tmp/slack-summary.txt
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
    return clean or "retro"


def find_previous_retro(project: str, current_date: str, search_dir: Path) -> str | None:
    if not search_dir.exists():
        return None
    prefix = f"{slugify(project)}-retro-"
    candidates = sorted(
        [
            p
            for p in search_dir.glob(f"{prefix}*")
            if not p.name.startswith(f"{prefix}{current_date}")
            and "followup" not in p.name
        ],
        reverse=True,
    )
    return str(candidates[0]) if candidates else None


def build_sheets_csv(
    out_path: Path,
    title: str,
    columns: list[str],
    rows_per_column: int,
    attendees_str: str,
    prev_retro: str | None,
) -> Path:
    if prev_retro and prev_retro.startswith(("http://", "https://")):
        safe_url = prev_retro.replace('"', '""')
        prev_cell = f'=HYPERLINK("{safe_url}", "Open Previous Retrospective")'
    elif prev_retro:
        prev_cell = prev_retro
    else:
        prev_cell = "(None — paste previous retro URL here)"

    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([title])
        writer.writerow(["Previous Retrospective:", prev_cell])
        writer.writerow(["Attendees:", attendees_str])
        writer.writerow(
            [
                "Instructions:",
                "Add one suggestion per cell. Drag column letters to reorder or insert new columns.",
            ]
        )
        writer.writerow([])
        writer.writerow(columns)
        for _ in range(rows_per_column):
            writer.writerow(["" for _ in columns])

        writer.writerow([])
        writer.writerow(["ACTION ITEMS"])
        writer.writerow(
            ["Action Item", "Key Learning / Retro Context", "Owner (DRI)", "Target Date", "Status"]
        )
        for _ in range(5):
            writer.writerow(["", "", "", "", "Open"])
    return out_path


def build_figjam_csv(out_path: Path, columns: list[str], rows_per_column: int) -> Path:
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerow([f"[{col}: 1 suggestion per sticky]" for col in columns])
        for _ in range(max(1, rows_per_column - 1)):
            writer.writerow([" " for _ in columns])
    return out_path


def build_notion_json(
    out_path: Path,
    title: str,
    columns: list[str],
    rows_per_column: int,
    attendees_str: str,
    prev_retro: str | None,
) -> Path:
    prev_rich_text: list[dict[str, Any]] = [
        {"type": "text", "text": {"content": "Previous Retrospective: "}, "annotations": {"bold": True}}
    ]
    if prev_retro and prev_retro.startswith(("http://", "https://")):
        prev_rich_text.append(
            {
                "type": "text",
                "text": {"content": "Open Previous Retrospective", "link": {"url": prev_retro}},
            }
        )
    else:
        prev_rich_text.append(
            {"type": "text", "text": {"content": prev_retro or "None (add link here)"}}
        )

    notion_columns = []
    for col_name in columns:
        col_children: list[dict[str, Any]] = [
            {
                "object": "block",
                "type": "heading_3",
                "heading_3": {"rich_text": [{"type": "text", "text": {"content": col_name}}]},
            }
        ]
        for _ in range(min(rows_per_column, 8)):
            col_children.append(
                {
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {"rich_text": []},
                }
            )
        notion_columns.append({"object": "block", "type": "column", "column": {"children": col_children}})

    action_headers = ["Action Item", "Key Learning / Context", "Owner (DRI)", "Target Date", "Status"]
    table_rows = [
        {
            "object": "block",
            "type": "table_row",
            "table_row": {
                "cells": [[{"type": "text", "text": {"content": h}}] for h in action_headers]
            },
        }
    ]
    for _ in range(4):
        table_rows.append(
            {
                "object": "block",
                "type": "table_row",
                "table_row": {"cells": [[] for _ in action_headers]},
            }
        )

    payload = {
        "properties": {"title": {"title": [{"type": "text", "text": {"content": title}}]}},
        "children": [
            {
                "object": "block",
                "type": "callout",
                "callout": {
                    "icon": {"type": "emoji", "emoji": "📋"},
                    "rich_text": prev_rich_text
                    + [{"type": "text", "text": {"content": f"\nAttendees: {attendees_str}"}}],
                },
            },
            {"object": "block", "type": "column_list", "column_list": {"children": notion_columns}},
            {"object": "block", "type": "divider", "divider": {}},
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {"rich_text": [{"type": "text", "text": {"content": "ACTION ITEMS"}}]},
            },
            {
                "object": "block",
                "type": "table",
                "table": {
                    "table_width": len(action_headers),
                    "has_column_header": True,
                    "has_row_header": False,
                    "children": table_rows,
                },
            },
        ],
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def build_miro_json(
    out_path: Path,
    title: str,
    columns: list[str],
    attendees_str: str,
    prev_retro: str | None,
) -> Path:
    sticky_colors = ["light_green", "light_pink", "light_blue", "light_yellow", "violet"]
    col_width = 420
    col_gap = 60
    items: list[dict[str, Any]] = [
        {
            "endpoint": "POST /v2/boards/{board_id}/texts",
            "body": {
                "data": {
                    "content": f"<strong>{title}</strong><br/>Previous Retro: {prev_retro or 'None'} | Attendees: {attendees_str}"
                },
                "position": {"x": 0, "y": -420},
                "geometry": {"width": len(columns) * (col_width + col_gap)},
            },
        }
    ]

    for idx, col_name in enumerate(columns):
        x_pos = idx * (col_width + col_gap)
        color = sticky_colors[idx % len(sticky_colors)]
        items.append(
            {
                "endpoint": "POST /v2/boards/{board_id}/frames",
                "body": {
                    "data": {"title": col_name, "format": "custom"},
                    "position": {"x": x_pos, "y": 0},
                    "geometry": {"width": col_width, "height": 680},
                },
            }
        )
        for slot in range(6):
            sx = x_pos - 95 + (slot % 2) * 190
            sy = -200 + (slot // 2) * 190
            items.append(
                {
                    "endpoint": "POST /v2/boards/{board_id}/sticky_notes",
                    "body": {
                        "data": {"content": "", "shape": "square"},
                        "style": {"fillColor": color},
                        "position": {"x": sx, "y": sy},
                    },
                }
            )

    total_width = len(columns) * col_width + (len(columns) - 1) * col_gap
    center_x = ((len(columns) - 1) * (col_width + col_gap)) / 2
    items.append(
        {
            "endpoint": "POST /v2/boards/{board_id}/frames",
            "body": {
                "data": {
                    "title": "ACTION ITEMS (Action | Learning | Owner | Due Date)",
                    "format": "custom",
                },
                "position": {"x": center_x, "y": 540},
                "geometry": {"width": total_width, "height": 300},
            },
        }
    )

    out_path.write_text(json.dumps({"board_title": title, "api_calls": items}, indent=2), encoding="utf-8")
    return out_path


def build_markdown_board(
    out_path: Path,
    title: str,
    columns: list[str],
    attendees_str: str,
    prev_retro: str | None,
) -> Path:
    prev_md = (
        f"[Previous Retrospective]({prev_retro})"
        if prev_retro
        else "*None (add link to previous retrospective here)*"
    )
    header_row = "| " + " | ".join(columns) + " |"
    divider_row = "| " + " | ".join([":---" for _ in columns]) + " |"
    blank_row = "| " + " | ".join([" " for _ in columns]) + " |"

    lines = [
        f"# {title}",
        "",
        f"* **Previous Retrospective:** {prev_md}",
        f"* **Attendees:** {attendees_str}",
        "",
        header_row,
        divider_row,
        *[blank_row for _ in range(8)],
        "",
        "## ACTION ITEMS",
        "",
        "| Action Item | Key Learning / Retro Context | Owner (DRI) | Target Date | Status |",
        "| :--- | :--- | :--- | :--- | :--- |",
        "| | | | | Open |",
        "| | | | | Open |",
        "| | | | | Open |",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def cmd_create(args: argparse.Namespace) -> int:
    cols = [c.strip() for c in args.columns.split(",") if c.strip()]
    attendees = [a.strip() for a in args.attendees.split(",") if a.strip()]
    attendees_str = ", ".join(attendees) if attendees else "(Add attendees here)"

    if args.no_prev_retro:
        prev_link = None
    elif args.prev_retro:
        prev_link = args.prev_retro.strip()
    else:
        prev_link = find_previous_retro(args.project, args.date, args.out_dir)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    title = f"{args.project} Retrospective - {args.date}"
    base = f"{slugify(args.project)}-retro-{args.date}"

    generated: list[tuple[str, Path]] = []
    targets = (
        ["sheets", "docs", "notion", "miro", "figjam"]
        if args.platform == "all"
        else [args.platform]
    )

    for target in targets:
        if target == "sheets":
            p = build_sheets_csv(
                args.out_dir / f"{base}-sheets.csv", title, cols, args.rows, attendees_str, prev_link
            )
            generated.append(("Google Sheets / Excel CSV", p))
        elif target == "figjam":
            p = build_figjam_csv(args.out_dir / f"{base}-figjam.csv", cols, args.rows)
            generated.append(("FigJam Sticky-Note CSV", p))
        elif target == "notion":
            p = build_notion_json(
                args.out_dir / f"{base}-notion-blocks.json", title, cols, args.rows, attendees_str, prev_link
            )
            generated.append(("Notion API Block JSON", p))
        elif target == "miro":
            p = build_miro_json(
                args.out_dir / f"{base}-miro-payload.json", title, cols, attendees_str, prev_link
            )
            generated.append(("Miro API v2 Payload JSON", p))
        elif target == "docs":
            p = build_markdown_board(
                args.out_dir / f"{base}-docs.md", title, cols, attendees_str, prev_link
            )
            generated.append(("Google Docs / Markdown Table", p))

    print(f"Created Retrospective Board: {title}")
    print(f"Output Directory: {args.out_dir.resolve()}")
    for label, path in generated:
        print(f"  - {label}: {path}")
    return 0


def cmd_save_summary(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ext_map = {
        "email": "md",
        "slack": "txt",
        "teams": "md",
        "confluence": "xml",
    }
    ext = ext_map[args.channel]
    base = f"{slugify(args.project)}-retro-{args.date}-followup-{args.channel}.{ext}"
    out_path = args.out_dir / base

    if args.content_file:
        text = Path(args.content_file).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    out_path.write_text(text, encoding="utf-8")
    print(f"Saved {args.channel.upper()} follow-up summary to: {out_path.resolve()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate platform-native retrospective boards and save follow-up summaries."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_create = subparsers.add_parser("create", help="Create a retrospective board")
    p_create.add_argument("--project", required=True, help="Project or sprint name")
    p_create.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_create.add_argument(
        "--platform",
        choices=["sheets", "docs", "notion", "miro", "figjam", "all"],
        default="sheets",
        help="Target collaboration platform format",
    )
    p_create.add_argument(
        "--columns",
        default="Start doing,Stop doing,Keep doing",
        help="Comma-separated column headers",
    )
    p_create.add_argument("--attendees", default="", help="Comma-separated attendee names")
    p_create.add_argument("--prev-retro", default=None, help="URL or path to previous retro")
    p_create.add_argument("--no-prev-retro", action="store_true", help="Omit previous retro link")
    p_create.add_argument("--rows", type=int, default=15, help="Rows per column (default: 15)")
    p_create.add_argument(
        "--out-dir", type=Path, default=Path("./retro-outputs"), help="Output directory"
    )
    p_create.set_defaults(func=cmd_create)

    p_sum = subparsers.add_parser("save-summary", help="Save a generated follow-up summary file")
    p_sum.add_argument("--project", required=True, help="Project or sprint name")
    p_sum.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sum.add_argument(
        "--channel",
        required=True,
        choices=["email", "slack", "teams", "confluence"],
        help="Target follow-up channel",
    )
    p_sum.add_argument("--content-file", help="Optional path to content file (reads stdin if omitted)")
    p_sum.add_argument(
        "--out-dir", type=Path, default=Path("./retro-outputs"), help="Output directory"
    )
    p_sum.set_defaults(func=cmd_save_summary)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
