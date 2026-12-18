#!/usr/bin/env python3
"""
Validates a Markdown SMART goal document to ensure all 5 SMART dimensions plus
Baseline, Desired Outcome, and Success Measurement are present and quantified.

Uses only Python standard library modules for portability across agent environments.

Usage:
    python3 scripts/validate_smart.py examples/reduce-design-review-delays.md
    python3 scripts/validate_smart.py examples/reduce-design-review-delays.md --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = [
    ("Objective", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Objective\b"),
    ("Specific", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Specific\b"),
    ("Measurable", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Measurable\b"),
    ("Achievable", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Achievable\b"),
    ("Relevant", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Relevant\b"),
    ("Time-bound", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Time[- ]?bound\b"),
    ("Baseline", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Baseline\b"),
    ("Desired Outcome", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Desired Outcome\b"),
    ("Success Measurement", r"(?:^|\n)(?:#+\s*|\*\s*\*\*)Success Measurement\b"),
]

NUMBER_OR_METRIC_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\b|\b(?:one|two|three|four|five|ten|twenty|thirty|fifty)\b)",
    re.IGNORECASE,
)

TIME_ANCHOR_PATTERN = re.compile(
    r"(\b20\d{2}-\d{2}-\d{2}\b|\bQ[1-4]\b|\bquarter\b|\bsprint\s*\d+\b|\b\d+\s*(?:days?|weeks?|months?)\b)",
    re.IGNORECASE,
)


def extract_field_value(content: str, field_name: str) -> str:
    pattern = re.compile(
        rf"(?:^|\n)(?:#+\s*|\*\s*\*\*){re.escape(field_name)}\*?\*?:?\s*(.+)",
        re.IGNORECASE,
    )
    match = pattern.search(content)
    return match.group(1).strip() if match else ""


def validate_smart_file(file_path: Path) -> dict[str, Any]:
    if not file_path.exists() or not file_path.is_file():
        return {"status": "ERROR", "blockers": [f"File not found: {file_path}"], "warnings": []}

    content = file_path.read_text(encoding="utf-8")
    blockers: list[str] = []
    warnings: list[str] = []

    # 1. Verify all 9 required SMART + Outcome sections exist
    for label, pattern in REQUIRED_FIELDS:
        if not re.search(pattern, content, re.IGNORECASE):
            blockers.append(f"Missing required SMART component: '{label}'")

    # 2. Verify Measurable contains a concrete number or percentage
    measurable_val = extract_field_value(content, "Measurable")
    if measurable_val and not NUMBER_OR_METRIC_PATTERN.search(measurable_val):
        blockers.append(
            "Component 'Measurable' lacks a quantified metric (e.g., %, business days, count, or SLA)."
        )

    # 3. Verify Time-bound contains a concrete date, quarter, or sprint window
    time_val = extract_field_value(content, "Time-bound")
    if time_val and not TIME_ANCHOR_PATTERN.search(time_val):
        blockers.append(
            "Component 'Time-bound' lacks a target date (YYYY-MM-DD), quarter (Q1–Q4), or sprint/week window."
        )

    # 4. Check Baseline & Desired Outcome for quantification
    baseline_val = extract_field_value(content, "Baseline")
    if baseline_val and "tbd" in baseline_val.lower():
        warnings.append(
            "Baseline is marked TBD — ensure baseline measurement is scheduled as Milestone 1."
        )
    elif baseline_val and not NUMBER_OR_METRIC_PATTERN.search(baseline_val):
        warnings.append(
            "Component 'Baseline' has no numeric starting benchmark; consider adding current cycle time or rate."
        )

    outcome_val = extract_field_value(content, "Desired Outcome")
    if outcome_val and not NUMBER_OR_METRIC_PATTERN.search(outcome_val):
        warnings.append(
            "Component 'Desired Outcome' would be stronger with a quantified end-state target."
        )

    status = "PASS" if not blockers else "FAIL"
    return {
        "status": status,
        "file": str(file_path),
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Markdown SMART goal specification.")
    parser.add_argument("goal_path", type=Path, help="Path to Markdown SMART goal file")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    result = validate_smart_file(args.goal_path)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"=== SMART Goal Validation ({result['status']}) ===")
        print(f"File: {result.get('file')}\n")
        if result["blockers"]:
            print("BLOCKERS:")
            for b in result["blockers"]:
                print(f" [x] {b}")
            print()
        if result["warnings"]:
            print("WARNINGS:")
            for w in result["warnings"]:
                print(f" [!] {w}")
            print()
        if not result["blockers"] and not result["warnings"]:
            print("All SMART components, baselines, and success metrics passed.\n")

    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
