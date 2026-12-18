#!/usr/bin/env python3
"""
Parses exported Jira/Linear/Asana task CSVs to calculate DesignOps sprint
velocity, overdue handoffs, blocked items, scope creep, and an objective
RAG status recommendation.

Expected CSV columns (case-insensitive, flexible mapping):
  id, title, owner, status, due_date (YYYY-MM-DD), added_mid_sprint (true/false), is_handoff (true/false)

Usage:
  python3 scripts/parse_sprint_velocity.py examples/sprint-24-tasks.csv --as-of 2026-12-02
  python3 scripts/parse_sprint_velocity.py examples/sprint-24-tasks.csv --as-of 2026-12-02 --json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

DONE_STATUSES = {"done", "completed", "shipped", "closed", "handed off", "approved"}
BLOCKED_STATUSES = {"blocked", "on hold", "waiting", "needs info"}


def parse_bool(val: str | None) -> bool:
    if not val:
        return False
    return val.strip().lower() in {"true", "yes", "1", "y"}


def parse_iso_date(val: str | None) -> date | None:
    if not val or not val.strip():
        return None
    try:
        return datetime.strptime(val.strip()[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def analyze_csv(csv_path: Path, as_of: date) -> dict[str, Any]:
    if not csv_path.exists() or not csv_path.is_file():
        return {"status": "ERROR", "message": f"File not found: {csv_path}"}

    tasks: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            norm = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items() if k}
            tasks.append(norm)

    if not tasks:
        return {"status": "ERROR", "message": "CSV contains no task rows."}

    total = len(tasks)
    completed: list[dict[str, Any]] = []
    overdue: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    scope_creep: list[dict[str, Any]] = []
    at_risk_handoffs: list[dict[str, Any]] = []

    for t in tasks:
        task_id = t.get("id") or t.get("key") or "N/A"
        title = t.get("title") or t.get("summary") or "Untitled Task"
        owner = t.get("owner") or t.get("assignee") or "Unassigned"
        status_raw = t.get("status", "")
        status_norm = status_raw.lower()
        due = parse_iso_date(t.get("due_date") or t.get("due"))
        mid_sprint = parse_bool(t.get("added_mid_sprint") or t.get("scope_creep"))
        is_handoff = parse_bool(t.get("is_handoff") or t.get("handoff"))

        summary_obj = {
            "id": task_id,
            "title": title,
            "owner": owner,
            "status": status_raw,
            "due_date": due.isoformat() if due else None,
            "is_handoff": is_handoff,
        }

        if mid_sprint:
            scope_creep.append(summary_obj)

        if status_norm in DONE_STATUSES:
            completed.append(summary_obj)
            continue

        if status_norm in BLOCKED_STATUSES:
            blocked.append(summary_obj)

        if due:
            days_remaining = (due - as_of).days
            if days_remaining < 0:
                summary_obj["days_overdue"] = abs(days_remaining)
                overdue.append(summary_obj)
            elif is_handoff and days_remaining <= 3:
                summary_obj["days_until_due"] = days_remaining
                at_risk_handoffs.append(summary_obj)

    problem_ids = {t["id"] for t in overdue} | {t["id"] for t in blocked}
    on_track_count = total - len(problem_ids)
    on_track_pct = round((on_track_count / total) * 100, 1)
    completion_pct = round((len(completed) / total) * 100, 1)
    scope_creep_pct = round((len(scope_creep) / total) * 100, 1)

    overdue_handoffs = [t for t in overdue if t["is_handoff"]]
    reasons: list[str] = []

    if overdue_handoffs or on_track_pct < 65.0 or len(blocked) >= 2:
        rag = "RED"
    elif overdue or blocked or scope_creep_pct > 15.0 or on_track_pct < 85.0 or at_risk_handoffs:
        rag = "AMBER"
    else:
        rag = "GREEN"

    if overdue_handoffs:
        reasons.append(f"{len(overdue_handoffs)} engineering handoff task(s) are past due.")
    if overdue:
        reasons.append(f"{len(overdue)} total task(s) overdue as of {as_of.isoformat()}.")
    if blocked:
        reasons.append(f"{len(blocked)} task(s) currently blocked.")
    if at_risk_handoffs:
        reasons.append(
            f"{len(at_risk_handoffs)} handoff(s) due within 3 days and not yet completed."
        )
    if scope_creep_pct > 15.0:
        reasons.append(
            f"Mid-sprint scope additions at {scope_creep_pct}% ({len(scope_creep)}/{total} tasks)."
        )
    if not reasons:
        reasons.append("All sprint tasks and design-to-eng handoffs are tracking to plan.")

    return {
        "rag_status": rag,
        "as_of_date": as_of.isoformat(),
        "metrics": {
            "total_tasks": total,
            "completed_tasks": len(completed),
            "completion_rate_pct": completion_pct,
            "on_track_rate_pct": on_track_pct,
            "overdue_count": len(overdue),
            "blocked_count": len(blocked),
            "scope_creep_count": len(scope_creep),
            "scope_creep_pct": scope_creep_pct,
        },
        "rag_drivers": reasons,
        "overdue_tasks": overdue,
        "blocked_tasks": blocked,
        "at_risk_handoffs": at_risk_handoffs,
        "scope_creep_tasks": scope_creep,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Analyze DesignOps sprint CSV exports for program status rollups."
    )
    parser.add_argument("csv_path", type=Path, help="Path to exported sprint CSV")
    parser.add_argument(
        "--as-of",
        default=date.today().isoformat(),
        help="Reference date YYYY-MM-DD for overdue calculation (default: today)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON",
    )
    args = parser.parse_args()

    as_of_date = parse_iso_date(args.as_of)
    if not as_of_date:
        print(f"Error: Invalid --as-of date '{args.as_of}'. Use YYYY-MM-DD.", file=sys.stderr)
        return 1

    result = analyze_csv(args.csv_path, as_of_date)
    if result.get("status") == "ERROR":
        print(f"Error: {result['message']}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        m = result["metrics"]
        print(f"=== DesignOps Program Rollup [{result['rag_status']}] (as of {result['as_of_date']}) ===")
        print(
            f"Tasks: {m['completed_tasks']}/{m['total_tasks']} done ({m['completion_rate_pct']}%) | "
            f"On-Track: {m['on_track_rate_pct']}% | Scope Creep: {m['scope_creep_pct']}%\n"
        )
        print("Key Drivers:")
        for r in result["rag_drivers"]:
            print(f"  - {r}")
        if result["blocked_tasks"]:
            print("\nBlocked Tasks:")
            for b in result["blocked_tasks"]:
                print(f"  [BLOCKED] {b['id']}: {b['title']} (Owner: {b['owner']})")
        if result["overdue_tasks"]:
            print("\nOverdue Tasks:")
            for o in result["overdue_tasks"]:
                print(
                    f"  [OVERDUE {o['days_overdue']}d] {o['id']}: {o['title']} (Owner: {o['owner']})"
                )

    return 0 if result["rag_status"] == "GREEN" else 1


if __name__ == "__main__":
    sys.exit(main())
