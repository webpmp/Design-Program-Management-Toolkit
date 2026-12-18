#!/usr/bin/env python3
"""
Post-Implementation Metrics Evaluator, KPI Tracker Generator, and Readout Saver.

Calculates exact Baseline vs. Post-Implementation deltas, relative % changes,
percentage-point (pp) shifts, and SMART target attainment.

Usage:
  python3 scripts/evaluate_results.py score examples/design-review-metrics.json
  python3 scripts/evaluate_results.py create-sheet --program "DesignOps Q1" --out-dir ./measure-outputs
  python3 scripts/evaluate_results.py save-summary --program "Review Process" --channel confluence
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
    return clean or "measure-results"


def evaluate_metric(item: dict[str, Any]) -> dict[str, Any]:
    name = item["name"]
    baseline = float(item["baseline"])
    actual = float(item["actual"])
    unit = item.get("unit", "")
    direction = item.get("direction", "lower_is_better").lower()
    target = float(item["target"]) if item.get("target") is not None else None

    delta = round(actual - baseline, 2)
    rel_pct = round(((actual - baseline) / baseline) * 100, 1) if baseline != 0 else 0.0
    improved = delta < 0 if direction == "lower_is_better" else delta > 0

    if target is not None:
        met = actual <= target if direction == "lower_is_better" else actual >= target
        if met:
            attainment = "TARGET_MET"
        elif improved:
            attainment = "IMPROVED_PARTIAL"
        else:
            attainment = "TARGET_MISSED"
    else:
        attainment = "IMPROVED" if improved else ("UNCHANGED" if delta == 0 else "REGRESSED")

    is_pct_unit = unit.strip() in {"%", "percent", "percentage"}
    pp_shift = delta if is_pct_unit else None

    return {
        "name": name,
        "unit": unit,
        "direction": direction,
        "baseline": baseline,
        "actual": actual,
        "target": target,
        "absolute_delta": delta,
        "percentage_point_shift": pp_shift,
        "relative_change_pct": rel_pct,
        "status": attainment,
    }


def cmd_score(args: argparse.Namespace) -> int:
    json_path: Path = args.json_path
    if not json_path.exists() or not json_path.is_file():
        print(f"Error: File not found: {json_path}", file=sys.stderr)
        return 1

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    initiative = payload.get("initiative", "Design Initiative")
    period = payload.get("evaluation_period", "Post-Implementation")
    metrics_raw = payload.get("metrics", [])

    evaluated = [evaluate_metric(m) for m in metrics_raw]
    met_count = sum(1 for m in evaluated if m["status"] in {"TARGET_MET", "IMPROVED"})

    summary = {
        "initiative": initiative,
        "evaluation_period": period,
        "metrics_evaluated": len(evaluated),
        "positive_outcomes": met_count,
        "results": evaluated,
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"=== Post-Implementation Impact Evaluation: {initiative} ({period}) ===\n")
        for m in evaluated:
            u = m["unit"]
            delta_str = f"{m['absolute_delta']:+g}{u}"
            if m["percentage_point_shift"] is not None:
                delta_str += f" ({m['percentage_point_shift']:+g} pp | {m['relative_change_pct']:+.1f}% relative)"
            else:
                delta_str += f" ({m['relative_change_pct']:+.1f}%)"
            target_str = f" | Target: {m['target']}{u}" if m["target"] is not None else ""
            print(f"  [{m['status']}] {m['name']}")
            print(f"     Baseline: {m['baseline']}{u} -> Actual: {m['actual']}{u}{target_str}")
            print(f"     Change:   {delta_str}\n")
    return 0


def cmd_create_sheet(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    base = f"{slugify(args.program)}-kpi-tracker-{args.date}"
    csv_path = args.out_dir / f"{base}.csv"

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([f"Post-Implementation KPI & Outcome Tracker: {args.program} ({args.date})"])
        writer.writerow(["Phase:", "Monitoring and Controlling"])
        writer.writerow([])
        writer.writerow(
            [
                "Initiative",
                "KPI / Metric Name",
                "Unit",
                "Baseline (Before)",
                "SMART Target",
                "Actual Result (After)",
                "Absolute Change",
                "Relative % Change",
                "Validation Status & Next Steps",
            ]
        )
        for i in range(args.rows):
            r = 5 + i
            delta_formula = f'=IF(ISNUMBER(F{r}), ROUND(F{r}-D{r}, 2), "")'
            pct_formula = f'=IF(AND(ISNUMBER(F{r}), D{r}<>0), ROUND(((F{r}-D{r})/D{r})*100, 1)&"%", "")'
            writer.writerow(["", "", "", "", "", "", delta_formula, pct_formula, ""])

    print(f"Created Collaborative KPI Measurement Sheet: {csv_path.resolve()}")
    return 0


def cmd_save_summary(args: argparse.Namespace) -> int:
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ext_map = {"confluence": "xml", "slack": "txt", "email": "md"}
    out_path = (
        args.out_dir
        / f"{slugify(args.program)}-results-{args.date}-followup-{args.channel}.{ext_map[args.channel]}"
    )
    text = (
        Path(args.content_file).read_text(encoding="utf-8")
        if args.content_file
        else sys.stdin.read()
    )
    out_path.write_text(text, encoding="utf-8")
    print(f"Saved {args.channel.upper()} Measure Results readout to: {out_path.resolve()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate post-implementation metrics and generate KPI readouts."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_score = subparsers.add_parser("score", help="Calculate deltas and target attainment from JSON")
    p_score.add_argument("json_path", type=Path, help="Path to metrics JSON file")
    p_score.add_argument("--json", action="store_true", help="Output JSON")
    p_score.set_defaults(func=cmd_score)

    p_sheet = subparsers.add_parser(
        "create-sheet", help="Create a collaborative KPI measurement CSV with live formulas"
    )
    p_sheet.add_argument("--program", required=True, help="Program or initiative name")
    p_sheet.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sheet.add_argument("--rows", type=int, default=8, help="Number of KPI rows (default: 8)")
    p_sheet.add_argument("--out-dir", type=Path, default=Path("./measure-outputs"), help="Output directory")
    p_sheet.set_defaults(func=cmd_create_sheet)

    p_sum = subparsers.add_parser("save-summary", help="Save a platform-native impact readout")
    p_sum.add_argument("--program", required=True, help="Initiative or program name")
    p_sum.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p_sum.add_argument(
        "--channel",
        required=True,
        choices=["confluence", "slack", "email"],
        help="Target follow-up channel",
    )
    p_sum.add_argument("--content-file", help="Optional path to content file (reads stdin if omitted)")
    p_sum.add_argument("--out-dir", type=Path, default=Path("./measure-outputs"), help="Output directory")
    p_sum.set_defaults(func=cmd_save_summary)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
