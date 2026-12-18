#!/usr/bin/env python3
"""
DPM Data Bridge: Zero-dependency converter for local Excel (.xlsx) workbooks,
Jira/Linear CSV exports, pasted Markdown tables, and interactive CLI wizards.

Uses only Python standard library modules (zipfile, xml.etree.ElementTree, csv, json).

Usage:
    python3 scripts/dpm_ingest.py list-sheets roadmap.xlsx
    python3 scripts/dpm_ingest.py from-excel roadmap.xlsx --sheet "Sheet1" --out ./outputs/out.csv
    python3 scripts/dpm_ingest.py normalize-jira jira_export.csv --out ./outputs/sprint.csv
    python3 scripts/dpm_ingest.py from-md notes.md --out ./outputs/table.csv
    python3 scripts/dpm_ingest.py wizard --type brice-prioritizer --out ./outputs/candidates.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

JIRA_COLUMN_ALIASES = {
    "id": ["id", "issue key", "key", "ticket", "issue id"],
    "title": ["title", "summary", "issue", "name", "task"],
    "owner": ["owner", "assignee", "assigned to", "dri"],
    "status": ["status", "state", "stage"],
    "due_date": ["due_date", "due date", "due", "target date"],
    "added_mid_sprint": ["added_mid_sprint", "scope_creep", "unplanned"],
    "is_handoff": ["is_handoff", "handoff", "milestone"],
}


def col_letter_to_index(cell_ref: str) -> int:
    """Converts Excel cell reference (e.g., 'C12') to 0-based column index (2)."""
    letters = "".join(ch for ch in cell_ref if ch.isalpha()).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(0, idx - 1)


def read_xlsx_sheets(xlsx_path: Path) -> dict[str, list[list[str]]]:
    """Parses all worksheets in an .xlsx file into {sheet_name: [[cell, ...], ...]}."""
    if not xlsx_path.exists() or not zipfile.is_zipfile(xlsx_path):
        raise ValueError(f"Invalid or missing .xlsx workbook: {xlsx_path}")

    sheets_data: dict[str, list[list[str]]] = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        # 1. Load shared strings table if present
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall(f"{{{MAIN_NS}}}si"):
                parts = [t.text or "" for t in si.iter(f"{{{MAIN_NS}}}t")]
                shared_strings.append("".join(parts))

        # 2. Map relationship IDs to worksheet XML paths
        rels_map: dict[str, str] = {}
        if "xl/_rels/workbook.xml.rels" in zf.namelist():
            rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            for rel in rels_root:
                r_id = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "").lstrip("/")
                if not target.startswith("xl/"):
                    target = f"xl/{target}"
                rels_map[r_id] = target

        # 3. Read workbook sheet names in tab order
        wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
        sheet_entries: list[tuple[str, str]] = []
        for sheet_el in wb_root.findall(f".//{{{MAIN_NS}}}sheet"):
            name = sheet_el.attrib.get("name", "Sheet")
            r_id = sheet_el.attrib.get(f"{{{REL_NS}}}id", "")
            xml_path = rels_map.get(r_id, "")
            if xml_path in zf.namelist():
                sheet_entries.append((name, xml_path))

        # 4. Parse rows and cells per worksheet
        for name, xml_path in sheet_entries:
            ws_root = ET.fromstring(zf.read(xml_path))
            parsed_rows: list[list[str]] = []
            for row_el in ws_root.findall(f".//{{{MAIN_NS}}}row"):
                row_cells: dict[int, str] = {}
                max_col = -1
                for c_el in row_el.findall(f"{{{MAIN_NS}}}c"):
                    ref = c_el.attrib.get("r", "A1")
                    col_idx = col_letter_to_index(ref)
                    max_col = max(max_col, col_idx)
                    c_type = c_el.attrib.get("t", "")

                    val_str = ""
                    if c_type == "s":
                        v_el = c_el.find(f"{{{MAIN_NS}}}v")
                        if v_el is not None and v_el.text is not None:
                            s_idx = int(v_el.text)
                            val_str = shared_strings[s_idx] if s_idx < len(shared_strings) else ""
                    elif c_type == "inlineStr":
                        parts = [t.text or "" for t in c_el.iter(f"{{{MAIN_NS}}}t")]
                        val_str = "".join(parts)
                    else:
                        v_el = c_el.find(f"{{{MAIN_NS}}}v")
                        if v_el is not None and v_el.text is not None:
                            val_str = v_el.text

                    row_cells[col_idx] = val_str.strip()

                if max_col >= 0:
                    dense_row = [row_cells.get(i, "") for i in range(max_col + 1)]
                    if any(cell != "" for cell in dense_row):
                        parsed_rows.append(dense_row)

            sheets_data[name] = parsed_rows

    return sheets_data


def cmd_list_sheets(args: argparse.Namespace) -> int:
    sheets = read_xlsx_sheets(args.xlsx_path)
    print(f"Worksheets in {args.xlsx_path.name}:")
    for idx, (name, rows) in enumerate(sheets.items(), start=1):
        print(f"  {idx}. {name} ({len(rows)} non-empty rows)")
    return 0


def cmd_from_excel(args: argparse.Namespace) -> int:
    sheets = read_xlsx_sheets(args.xlsx_path)
    if not sheets:
        print("Error: Workbook contains no readable worksheets.", file=sys.stderr)
        return 1

    if args.sheet:
        if args.sheet not in sheets:
            print(
                f"Error: Sheet '{args.sheet}' not found. Available: {', '.join(sheets.keys())}",
                file=sys.stderr,
            )
            return 1
        rows = sheets[args.sheet]
        selected_name = args.sheet
    else:
        selected_name, rows = next(iter(sheets.items()))

    if len(rows) < 2:
        print(f"Error: Sheet '{selected_name}' needs a header row and >=1 data row.", file=sys.stderr)
        return 1

    # Skip optional title banner rows if row 0 only has 1 populated cell and row 1 has multiple
    header_idx = 0
    if sum(1 for c in rows[0] if c) == 1 and len(rows) > 2 and sum(1 for c in rows[1] if c) > 1:
        header_idx = 1

    headers = [h or f"col_{i+1}" for i, h in enumerate(rows[header_idx])]
    data_rows = rows[header_idx + 1 :]

    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.suffix.lower() == ".json":
        records = []
        for r in data_rows:
            padded = r + [""] * max(0, len(headers) - len(r))
            records.append(dict(zip(headers, padded[: len(headers)])))
        out_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    else:
        with out_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for r in data_rows:
                padded = r + [""] * max(0, len(headers) - len(r))
                writer.writerow(padded[: len(headers)])

    print(
        f"Extracted {len(data_rows)} rows from '{selected_name}' ({args.xlsx_path.name}) -> {out_path.resolve()}"
    )
    return 0


def parse_markdown_table(md_text: str) -> list[dict[str, str]]:
    lines = [ln.strip() for ln in md_text.splitlines() if "|" in ln]
    if len(lines) < 3:
        raise ValueError("No valid Markdown table found (needs header, separator, and >=1 row).")

    def split_row(row_str: str) -> list[str]:
        return [cell.strip() for cell in row_str.strip().strip("|").split("|")]

    headers = split_row(lines[0])
    rows: list[dict[str, str]] = []
    for raw_line in lines[2:]:
        if re.match(r"^[\s|:-]+$", raw_line):
            continue
        cells = split_row(raw_line)
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        rows.append(dict(zip(headers, cells[: len(headers)])))
    return rows


def cmd_from_md(args: argparse.Namespace) -> int:
    text = args.md_path.read_text(encoding="utf-8")
    rows = parse_markdown_table(text)
    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.suffix.lower() == ".json":
        out_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    else:
        with out_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"Converted Markdown table ({len(rows)} rows) -> {out_path.resolve()}")
    return 0


def cmd_normalize_jira(args: argparse.Namespace) -> int:
    src: Path = args.csv_path
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("Error: CSV has no header row.", file=sys.stderr)
            return 1

        col_map: dict[str, str] = {}
        for target_col, aliases in JIRA_COLUMN_ALIASES.items():
            for raw_col in reader.fieldnames:
                if raw_col.strip().lower() in aliases:
                    col_map[target_col] = raw_col
                    break

        normalized_rows = []
        for row in reader:
            normalized_rows.append(
                {
                    "id": row.get(col_map.get("id", ""), "").strip(),
                    "title": row.get(col_map.get("title", ""), "").strip(),
                    "owner": row.get(col_map.get("owner", ""), "").strip() or "Unassigned",
                    "status": row.get(col_map.get("status", ""), "").strip() or "In Progress",
                    "due_date": row.get(col_map.get("due_date", ""), "").strip()[:10],
                    "added_mid_sprint": row.get(col_map.get("added_mid_sprint", ""), "false").strip()
                    or "false",
                    "is_handoff": row.get(col_map.get("is_handoff", ""), "false").strip() or "false",
                }
            )

    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(JIRA_COLUMN_ALIASES.keys()))
        writer.writeheader()
        writer.writerows(normalized_rows)

    print(f"Normalized {len(normalized_rows)} Jira/Linear rows -> {out_path.resolve()}")
    return 0


def cmd_wizard(args: argparse.Namespace) -> int:
    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.type == "measure-results":
        initiative = input("Initiative name: ").strip()
        period = input("Evaluation period (e.g., After One Quarter): ").strip()
        metrics: list[dict[str, Any]] = []
        while True:
            name = input("\nMetric name (or press Enter to finish): ").strip()
            if not name:
                break
            baseline = float(input("  Baseline value (number): ").strip())
            actual = float(input("  Actual post-launch value (number): ").strip())
            target_raw = input("  Target value (optional, press Enter to skip): ").strip()
            unit = input("  Unit (e.g., %,  business days): ")
            direction = (
                input("  Direction [lower_is_better / higher_is_better]: ").strip()
                or "lower_is_better"
            )
            metrics.append(
                {
                    "name": name,
                    "baseline": baseline,
                    "actual": actual,
                    "target": float(target_raw) if target_raw else None,
                    "unit": unit,
                    "direction": direction,
                }
            )
        payload = {"initiative": initiative, "evaluation_period": period, "metrics": metrics}
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\nSaved Measure Results JSON -> {out_path.resolve()}")

    elif args.type == "brice-prioritizer":
        rows_out = []
        while True:
            title = input("\nInitiative title (or press Enter to finish): ").strip()
            if not title:
                break
            owner = input("  Owner (DRI): ").strip() or "Unassigned"
            biz = input("  Business Importance (1-5): ").strip()
            reach = input("  Reach (1-5): ").strip()
            impact = input("  Impact (0.25-3.0): ").strip()
            conf = input("  Confidence (0.5-1.0 or %): ").strip()
            effort = input("  Effort (person-weeks): ").strip()
            rationale = input("  Rationale: ").strip()
            rows_out.append(
                [title, owner, biz, reach, impact, conf, effort, rationale]
            )
        with out_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "initiative",
                    "owner",
                    "business_importance",
                    "reach",
                    "impact",
                    "confidence",
                    "effort",
                    "rationale",
                ]
            )
            writer.writerows(rows_out)
        print(f"\nSaved BRICE Candidates CSV -> {out_path.resolve()}")

    elif args.type == "intake-triage":
        sprint = input("Sprint name (e.g., Sprint 25): ").strip() or "Current Sprint"
        weeks = int(input("Sprint length in weeks (default 2): ").strip() or "2")
        lead_days = int(input("Requested lead time in business days (default 10): ").strip() or "10")
        designers = []
        while True:
            d_name = input("\nDesigner name (or press Enter to finish): ").strip()
            if not d_name:
                break
            spec = input("  Specialty (e.g., Core Workflows): ").strip() or "Generalist"
            committed = float(input("  Already committed hours this sprint: ").strip() or "0")
            pto = float(input("  PTO hours this sprint: ").strip() or "0")
            designers.append(
                {
                    "name": d_name,
                    "specialty": spec,
                    "weekly_hours": 40,
                    "committed_hours": committed,
                    "pto_hours": pto,
                }
            )
        payload = {
            "sprint": sprint,
            "sprint_weeks": weeks,
            "requested_lead_days": lead_days,
            "designers": designers,
        }
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\nSaved Intake Capacity JSON -> {out_path.resolve()}")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Excel workbooks, Jira exports, and notes into DPM Skill files."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ls = sub.add_parser("list-sheets", help="List worksheet tabs inside an .xlsx file")
    p_ls.add_argument("xlsx_path", type=Path)
    p_ls.set_defaults(func=cmd_list_sheets)

    p_xl = sub.add_parser("from-excel", help="Extract an .xlsx worksheet into CSV or JSON")
    p_xl.add_argument("xlsx_path", type=Path)
    p_xl.add_argument("--sheet", help="Worksheet tab name (defaults to first tab)")
    p_xl.add_argument("--out", type=Path, required=True)
    p_xl.set_defaults(func=cmd_from_excel)

    p_md = sub.add_parser("from-md", help="Convert a Markdown pipe table to CSV or JSON")
    p_md.add_argument("md_path", type=Path)
    p_md.add_argument("--out", type=Path, required=True)
    p_md.set_defaults(func=cmd_from_md)

    p_jira = sub.add_parser("normalize-jira", help="Normalize a raw Jira/Linear CSV export")
    p_jira.add_argument("csv_path", type=Path)
    p_jira.add_argument("--out", type=Path, required=True)
    p_jira.set_defaults(func=cmd_normalize_jira)

    p_wiz = sub.add_parser("wizard", help="Interactive terminal wizard to build JSON/CSV inputs")
    p_wiz.add_argument(
        "--type",
        choices=["measure-results", "brice-prioritizer", "intake-triage"],
        required=True,
    )
    p_wiz.add_argument("--out", type=Path, required=True)
    p_wiz.set_defaults(func=cmd_wizard)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
