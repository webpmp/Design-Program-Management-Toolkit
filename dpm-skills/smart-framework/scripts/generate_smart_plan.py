#!/usr/bin/env python3
"""
Generates collaborative SMART Goal Planning spreadsheets (Google Sheets / Excel CSV)
and saves platform-native follow-up summaries (Confluence, Slack, Email) to ./smart-outputs/.

Usage:
    python3 scripts/generate_smart_plan.py create --program "DesignOps Q1" --quarter "Q1 2027"
    python3 scripts/generate_smart_plan.py save-summary --program "DesignOps Q1" --channel slack
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return clean or "smart-plan"


def cmd_create(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    base = f"{slugify(args.program)}-smart-goals-{args.date}"
    csv_path = args.out_dir / f"{base}.csv"
    md_path = args.out_dir / f"{base}.md"

    headers = [
        "Goal ID",
        "Goal Title",
        "Objective",
        "Specific (What & How)",
        "Measurable (Target Metric)",
        "Achievable (Levers / Resources)",
        "Relevant (OKR Alignment)",
        "Time-bound (Target Date / Quarter)",
        "Baseline",
        "Desired Outcome",
        "Success Measurement (KPIs)",
        "Owner (DRI)",
        "Status",
    ]

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([f"SMART Program Objectives: {args.program} ({args.quarter})"])
        writer.writerow(["Created:", args.date])
        writer.writerow([])
        writer.writerow(headers)
        for idx in range(1, args.rows + 1):
            writer.writerow(
                [f"OBJ-{idx:02d}", "", "", "", "", "", "", args.quarter, "", "", "", "", "Draft"]
            )

    md_lines = [
        f"# SMART Program Objectives: {args.program} ({args.quarter})",
        "",
        "## Objective 1: [Goal Title]",
        "* **Objective:** [1-sentence summary of goal and impact]",
        "* **Specific:** [Exact process, artifact, or workflow to establish]",
        "* **Measurable:** [Quantified target — e.g., Reduce cycle time by 30%]",
        "* **Achievable:** [Concrete mechanisms, staffing, or cadence enabling the goal]",
        "* **Relevant:** [Alignment with broader design and product strategy]",
        f"* **Time-bound:** [Target completion within {args.quarter} / YYYY-MM-DD]",
        "* **Baseline:** [Current benchmark metric]",
        "* **Desired Outcome:** [Quantified end-state target]",
        "* **Success Measurement:** [Leading and lagging KPIs tracked before and after]",
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"Created SMART Goal Planning Templates for: {args.program} ({args.quarter})")
    print(f"  - Google Sheets / Excel CSV: {csv_path.resolve()}")
    print(f"  - Markdown Spec Template:    {md_path.resolve()}")
    return 0


def cmd_save_summary(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ext_map = {"confluence": "xml", "slack": "txt", "email": "md"}
    out_path = (
        args.out_dir
        / f"{slugify(args.program)}-smart-{args.date}-followup-{args.channel}.{ext_map[args.channel]}"
    )
    text = (
        Path(args.content_file).read_text(encoding="utf-8")
        if args.content_file
        else sys.stdin.read()
    )
    out_path.write_text(text, encoding="utf-8")
    print(f"Saved {args.channel.upper()} SMART summary to: {out_path.resolve()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate SMART goal plans and save follow-ups.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_create = subparsers.add_parser("create", help="Create SMART goal planning CSV & Markdown")
    p_create.add_argument("--program", required=True, help="Program or team name")
    p_create.add_argument("--quarter", default="Current Quarter", help="Planning horizon (e.g., Q1 2027)")
    p_create.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_create.add_argument("--rows", type=int, default=5, help="Number of starter goal rows (default: 5)")
    p_create.add_argument("--out-dir", type=Path, default=Path("./smart-outputs"), help="Output directory")
    p_create.set_defaults(func=cmd_create)

    p_sum = subparsers.add_parser("save-summary", help="Save a platform-native SMART summary")
    p_sum.add_argument("--program", required=True, help="Program or goal name")
    p_sum.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sum.add_argument(
        "--channel",
        required=True,
        choices=["confluence", "slack", "email"],
        help="Target follow-up channel",
    )
    p_sum.add_argument("--content-file", help="Optional path to content file (reads stdin if omitted)")
    p_sum.add_argument("--out-dir", type=Path, default=Path("./smart-outputs"), help="Output directory")
    p_sum.set_defaults(func=cmd_save_summary)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
