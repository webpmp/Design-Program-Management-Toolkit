#!/usr/bin/env python3
"""
Calculates sprint design capacity and evaluates whether an incoming request
fits available bandwidth based on T-shirt size estimates.
Uses only Python standard library modules for portability across agent environments.

Usage:
    python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size M
    python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size L --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SIZE_HOURS_MAP = {
    "XS": {"min": 2, "typical": 4, "max": 4, "min_lead_days": 2},
    "S": {"min": 8, "typical": 12, "max": 16, "min_lead_days": 5},
    "M": {"min": 24, "typical": 32, "max": 40, "min_lead_days": 10},
    "L": {"min": 60, "typical": 80, "max": 100, "min_lead_days": 20},
    "XL": {"min": 120, "typical": 160, "max": 200, "min_lead_days": 45},
}

# Reserve 15% of weekly hours for design critiques, design system maintenance, and ad-hoc support
OPS_OVERHEAD_BUFFER = 0.15


def evaluate_capacity(data: dict[str, Any], size: str) -> dict[str, Any]:
    size_key = size.upper()
    if size_key not in SIZE_HOURS_MAP:
        return {"status": "ERROR", "message": f"Invalid T-shirt size: {size}"}

    estimate = SIZE_HOURS_MAP[size_key]
    required_hours = estimate["typical"]
    sprint_weeks = data.get("sprint_weeks", 2)
    requested_lead_days = data.get("requested_lead_days", estimate["min_lead_days"])
    designers = data.get("designers", [])

    roster_breakdown = []
    total_available_hours = 0.0

    for d in designers:
        name = d.get("name", "Unnamed Designer")
        specialty = d.get("specialty", "Generalist")
        weekly_hours = float(d.get("weekly_hours", 40))
        committed_hours = float(d.get("committed_hours", 0))
        pto_hours = float(d.get("pto_hours", 0))

        gross_sprint_hours = weekly_hours * sprint_weeks
        usable_capacity = max(
            0.0, (gross_sprint_hours - pto_hours) * (1.0 - OPS_OVERHEAD_BUFFER)
        )
        free_hours = round(max(0.0, usable_capacity - committed_hours), 1)
        total_available_hours += free_hours

        roster_breakdown.append(
            {
                "name": name,
                "specialty": specialty,
                "free_hours": free_hours,
                "can_absorb_solo": free_hours >= required_hours,
            }
        )

    total_available_hours = round(total_available_hours, 1)
    solo_candidates = [d["name"] for d in roster_breakdown if d["can_absorb_solo"]]
    lead_time_gap_days = estimate["min_lead_days"] - requested_lead_days

    warnings: list[str] = []
    if lead_time_gap_days > 0:
        warnings.append(
            f"Rush timeline: Requested {requested_lead_days}d lead time vs. "
            f"{estimate['min_lead_days']}d standard for size {size_key}."
        )

    if solo_candidates:
        fit_status = "FITS_CAPACITY"
        recommendation = (
            f"Can be absorbed in current sprint by: {', '.join(solo_candidates)}."
        )
    elif total_available_hours >= required_hours:
        fit_status = "FRAGMENTED_CAPACITY"
        recommendation = (
            f"Team has {total_available_hours}h total free, but no single designer has "
            f"{required_hours}h unallocated. Requires splitting work or rebalancing sprint commitments."
        )
    else:
        fit_status = "OVER_CAPACITY"
        shortfall = round(required_hours - total_available_hours, 1)
        recommendation = (
            f"Insufficient capacity (short by {shortfall}h). Defer to next sprint or "
            f"deprioritize an existing {size_key}-sized commitment."
        )

    return {
        "status": fit_status,
        "size": size_key,
        "estimated_hours": estimate,
        "requested_lead_days": requested_lead_days,
        "total_team_free_hours": total_available_hours,
        "solo_candidates": solo_candidates,
        "warnings": warnings,
        "recommendation": recommendation,
        "roster": roster_breakdown,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate design sprint capacity for an incoming intake request."
    )
    parser.add_argument(
        "json_path", type=Path, help="Path to JSON file containing sprint & roster data"
    )
    parser.add_argument(
        "--size",
        required=True,
        choices=["XS", "S", "M", "L", "XL", "xs", "s", "m", "l", "xl"],
        help="Assigned T-shirt size for the request",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON",
    )
    args = parser.parse_args()

    if not args.json_path.exists():
        print(f"Error: File not found: {args.json_path}", file=sys.stderr)
        return 1

    data = json.loads(args.json_path.read_text(encoding="utf-8"))
    result = evaluate_capacity(data, args.size)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"=== Intake Capacity Check ({result['status']}) ===")
        print(
            f"Size: {result['size']} (~{result['estimated_hours']['typical']}h) | "
            f"Team Free Bandwidth: {result['total_team_free_hours']}h\n"
        )
        for member in result["roster"]:
            flag = "[OK]" if member["can_absorb_solo"] else "[--]"
            print(
                f" {flag} {member['name']} ({member['specialty']}): {member['free_hours']}h free"
            )
        print()
        if result["warnings"]:
            for w in result["warnings"]:
                print(f" [!] {w}")
            print()
        print(f"Recommendation: {result['recommendation']}")

    return 0 if result["status"] == "FITS_CAPACITY" else 1


if __name__ == "__main__":
    sys.exit(main())
