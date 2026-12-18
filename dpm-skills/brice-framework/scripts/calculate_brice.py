#!/usr/bin/env python3
"""
BRICE Quantitative Prioritization Calculator, Workshop Sheet Generator, and Summary Saver.

Formula:
    BRICE Score = (Business Importance * Reach * Impact * Confidence) / Effort

Usage:
    python3 scripts/calculate_brice.py score examples/roadmap-candidates.csv
    python3 scripts/calculate_brice.py create-sheet --program "DesignOps Q1" --out-dir ./brice-outputs
    python3 scripts/calculate_brice.py save-summary --program "DesignOps Q1" --channel slack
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
    return clean or "brice"


def classify_tier(score: float) -> str:
    if score >= 25.0:
        return "P0 - Immediate Priority"
    if score >= 12.0:
        return "P1 - High Priority (Next Up)"
    if score >= 5.0:
        return "P2 - Medium Priority (Backlog)"
    return "P3 - Low Priority (Defer)"


def parse_confidence(raw: str) -> float:
    val = float(raw.strip().rstrip("%"))
    return val / 100.0 if val > 1.0 else val


def cmd_score(args: argparse.Namespace) -> int:
    csv_path: Path = args.csv_path
    if not csv_path.exists() or not csv_path.is_file():
        print(f"Error: File not found: {csv_path}", file=sys.stderr)
        return 1

    scored_items: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            norm = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items() if k}
            title = norm.get("initiative") or norm.get("title") or f"Initiative {idx}"
            if not title or title.startswith("["):
                continue

            try:
                biz = float(norm.get("business_importance") or norm.get("business") or 0)
                reach = float(norm.get("reach") or 0)
                impact = float(norm.get("impact") or 0)
                conf = parse_confidence(norm.get("confidence") or "0.5")
                effort = float(norm.get("effort") or 1)
                if effort <= 0:
                    raise ValueError("Effort must be > 0")
            except ValueError as exc:
                print(f"Error parsing row '{title}': {exc}", file=sys.stderr)
                return 1

            net_score = round((biz * reach * impact * conf) / effort, 2)
            scored_items.append(
                {
                    "initiative": title,
                    "owner": norm.get("owner") or "Unassigned",
                    "business_importance": biz,
                    "reach": reach,
                    "impact": impact,
                    "confidence": round(conf, 2),
                    "effort": effort,
                    "brice_score": net_score,
                    "priority_tier": classify_tier(net_score),
                    "rationale": norm.get("rationale") or "",
                }
            )

    scored_items.sort(key=lambda x: x["brice_score"], reverse=True)
    for rank, item in enumerate(scored_items, start=1):
        item["rank"] = rank

    if args.json:
        print(json.dumps({"ranked_initiatives": scored_items}, indent=2))
    else:
        print("=== BRICE Quantitative Prioritization Leaderboard ===\n")
        for item in scored_items:
            print(
                f"#{item['rank']} [{item['brice_score']:>6.2f}] {item['initiative']} "
                f"({item['priority_tier']})"
            )
            print(
                f"   B={item['business_importance']} | R={item['reach']} | I={item['impact']} | "
                f"C={int(item['confidence'] * 100)}% | E={item['effort']}w | Owner: {item['owner']}"
            )
            print()

    return 0


def cmd_create_sheet(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    base = f"{slugify(args.program)}-brice-matrix-{args.date}"
    csv_path = args.out_dir / f"{base}.csv"

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([f"BRICE Prioritization Matrix: {args.program} ({args.date})"])
        writer.writerow(
            [
                "Formula:",
                "BRICE = (Business Importance [1-5] * Reach [1-5] * Impact [0.25-3] * Confidence [0.5-1.0]) / Effort [1-10w]",
            ]
        )
        writer.writerow([])
        writer.writerow(
            [
                "Initiative / Project",
                "Owner (DRI)",
                "Business Importance (1-5)",
                "Reach (1-5)",
                "Impact (0.25-3)",
                "Confidence (0.5-1.0)",
                "Effort (Person-Weeks)",
                "BRICE Score",
                "Priority Recommendation & Success Metrics",
            ]
        )
        for i in range(args.rows):
            r = 5 + i
            formula = f"=IF(G{r}>0, ROUND((C{r}*D{r}*E{r}*F{r})/G{r}, 2), 0)"
            writer.writerow(["", "", "", "", "", "", "", formula, ""])

    print(f"Created Collaborative BRICE Scoring Sheet: {csv_path.resolve()}")
    return 0


def cmd_save_summary(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ext_map = {"confluence": "xml", "slack": "txt", "email": "md"}
    out_path = (
        args.out_dir
        / f"{slugify(args.program)}-brice-{args.date}-followup-{args.channel}.{ext_map[args.channel]}"
    )
    text = (
        Path(args.content_file).read_text(encoding="utf-8")
        if args.content_file
        else sys.stdin.read()
    )
    out_path.write_text(text, encoding="utf-8")
    print(f"Saved {args.channel.upper()} BRICE summary to: {out_path.resolve()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="BRICE Prioritization Calculator & Sheet Generator.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_score = subparsers.add_parser("score", help="Score and rank candidate initiatives from CSV")
    p_score.add_argument("csv_path", type=Path, help="Path to CSV of candidate initiatives")
    p_score.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p_score.set_defaults(func=cmd_score)

    p_sheet = subparsers.add_parser(
        "create-sheet", help="Create a collaborative BRICE scoring CSV with live formulas"
    )
    p_sheet.add_argument("--program", required=True, help="Roadmap or program name")
    p_sheet.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sheet.add_argument("--rows", type=int, default=10, help="Number of scoring rows (default: 10)")
    p_sheet.add_argument("--out-dir", type=Path, default=Path("./brice-outputs"), help="Output directory")
    p_sheet.set_defaults(func=cmd_create_sheet)

    p_sum = subparsers.add_parser("save-summary", help="Save a platform-native BRICE summary")
    p_sum.add_argument("--program", required=True, help="Roadmap or initiative name")
    p_sum.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sum.add_argument(
        "--channel",
        required=True,
        choices=["confluence", "slack", "email"],
        help="Target follow-up channel",
    )
    p_sum.add_argument("--content-file", help="Optional path to content file (reads stdin if omitted)")
    p_sum.add_argument("--out-dir", type=Path, default=Path("./brice-outputs"), help="Output directory")
    p_sum.set_defaults(func=cmd_save_summary)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
