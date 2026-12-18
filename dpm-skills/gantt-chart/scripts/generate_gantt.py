#!/usr/bin/env python3
"""
Zero-Dependency Gantt Chart & Critical Path Generator for DPM Skills.
Generates native files for:
  - Excel (.xlsx)
  - Word (.docx)
  - PowerPoint (.pptx)
  - Google Sheets (.csv with live formulas)
  - Google Docs (.md + .svg)
  - Google Slides (.pptx + .svg)

Uses only Python standard library modules (zipfile, xml.sax.saxutils, datetime, csv, json).

Usage:
    python3 scripts/generate_gantt.py --platform powerpoint --scale weeks
    python3 scripts/generate_gantt.py --platform excel --scale days --input examples/design-system-rollout.json
    python3 scripts/generate_gantt.py --platform all --out-dir ./outputs
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape


REPO_SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXAMPLE = REPO_SKILL_DIR / "examples" / "design-system-rollout.json"


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return clean or "gantt-schedule"


def parse_iso_date(raw: str) -> date:
    return datetime.strptime(raw.strip()[:10], "%Y-%m-%d").date()


def compute_critical_path(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Computes forward/backward pass float and flags Critical Path tasks (float == 0)."""
    by_id: dict[str, dict[str, Any]] = {}
    for t in tasks:
        s = parse_iso_date(t["start"])
        e = parse_iso_date(t["end"])
        is_milestone = t.get("type") == "milestone" or s == e
        dur = 0 if is_milestone else max(1, (e - s).days + 1)
        item = {
            **t,
            "start_dt": s,
            "end_dt": e,
            "duration_days": dur,
            "is_milestone": is_milestone,
            "dependencies": [d.strip() for d in t.get("dependencies", []) if d.strip()],
            "es": 0,
            "ef": dur,
            "ls": 0,
            "lf": dur,
            "float_days": 0,
            "is_critical": False,
        }
        by_id[item["id"]] = item

    # Forward pass (iterative topological relaxation)
    for _ in range(len(by_id) + 1):
        for item in by_id.values():
            if item["type"] == "phase":
                continue
            pred_efs = [
                by_id[p]["ef"] for p in item["dependencies"] if p in by_id
            ]
            item["es"] = max(pred_efs) if pred_efs else 0
            item["ef"] = item["es"] + item["duration_days"]

    work_items = [x for x in by_id.values() if x["type"] != "phase"]
    project_finish = max((x["ef"] for x in work_items), default=0)

    # Build successors map
    succ_map: dict[str, list[str]] = {tid: [] for tid in by_id}
    for item in work_items:
        for p in item["dependencies"]:
            if p in succ_map:
                succ_map[p].append(item["id"])

    # Backward pass
    for item in work_items:
        item["lf"] = project_finish
        item["ls"] = project_finish - item["duration_days"]

    for _ in range(len(work_items) + 1):
        for item in reversed(work_items):
            succ_lss = [by_id[s]["ls"] for s in succ_map[item["id"]] if s in by_id]
            if succ_lss:
                item["lf"] = min(succ_lss)
                item["ls"] = item["lf"] - item["duration_days"]
            item["float_days"] = max(0, item["ls"] - item["es"])
            item["is_critical"] = item["float_days"] == 0

    return [by_id[t["id"]] for t in tasks]


def build_timeline_buckets(min_dt: date, max_dt: date, scale: str) -> list[tuple[str, date, date]]:
    buckets: list[tuple[str, date, date]] = []
    cur = min_dt
    if scale == "days":
        while cur <= max_dt:
            buckets.append((cur.strftime("%b %d"), cur, cur))
            cur += timedelta(days=1)
    elif scale == "months":
        cur = cur.replace(day=1)
        while cur <= max_dt:
            nxt = (cur.replace(day=28) + timedelta(days=4)).replace(day=1)
            buckets.append((cur.strftime("%b %Y"), cur, nxt - timedelta(days=1)))
            cur = nxt
    elif scale == "quarters":
        q_month = ((cur.month - 1) // 3) * 3 + 1
        cur = cur.replace(month=q_month, day=1)
        while cur <= max_dt:
            q_num = (cur.month - 1) // 3 + 1
            end_m = q_num * 3
            nxt_year = cur.year + (1 if end_m == 12 else 0)
            nxt_month = 1 if end_m == 12 else end_m + 1
            nxt = date(nxt_year, nxt_month, 1)
            buckets.append((f"Q{q_num} {cur.year}", cur, nxt - timedelta(days=1)))
            cur = nxt
    else:  # weeks (default)
        cur = cur - timedelta(days=cur.weekday())
        while cur <= max_dt:
            end_w = cur + timedelta(days=6)
            buckets.append((f"Wk {cur.strftime('%m/%d')}", cur, end_w))
            cur += timedelta(days=7)
    return buckets


def render_svg_gantt(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
    scale: str,
) -> Path:
    """Renders a high-resolution vector SVG Gantt chart with bars, diamonds, arrows, progress, and Today line."""
    min_dt = min(t["start_dt"] for t in tasks) - timedelta(days=2)
    max_dt = max(t["end_dt"] for t in tasks) + timedelta(days=3)
    buckets = build_timeline_buckets(min_dt, max_dt, scale)
    span_start = buckets[0][1]
    span_end = buckets[-1][2]
    total_days = max(1, (span_end - span_start).days + 1)

    left_w = 430
    chart_w = 760
    total_w = left_w + chart_w + 40
    header_h = 88
    row_h = 38
    total_h = header_h + len(tasks) * row_h + 65

    def x_for_date(d: date) -> float:
        offset = (d - span_start).days
        return left_w + (offset / total_days) * chart_w

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}" font-family="Arial, Helvetica, sans-serif">',
        f'<rect width="{total_w}" height="{total_h}" fill="#FFFFFF"/>',
        f'<text x="20" y="32" font-size="18" font-weight="bold" fill="#1A202C">{escape(project_name)}</text>',
        f'<text x="20" y="52" font-size="11" fill="#4A5568">Scale: {scale.upper()} | Red Bar = Critical Path | ◆ = Milestone | Dashed Line = Today ({today_dt.isoformat()})</text>',
        f'<rect x="16" y="62" width="{total_w - 32}" height="26" fill="#EDF2F7" rx="4"/>',
        '<text x="24" y="79" font-size="11" font-weight="bold" fill="#2D3748">WBS / Task &amp; Owner</text>',
        '<text x="365" y="79" font-size="11" font-weight="bold" fill="#2D3748">Done</text>',
    ]

    # Timeline grid columns
    for label, b_start, _ in buckets:
        bx = x_for_date(b_start)
        svg.append(
            f'<line x1="{bx:.1f}" y1="62" x2="{bx:.1f}" y2="{header_h + len(tasks) * row_h}" stroke="#E2E8F0" stroke-width="1"/>'
        )
        svg.append(
            f'<text x="{bx + 4:.1f}" y="79" font-size="10" font-weight="bold" fill="#4A5568">{escape(label)}</text>'
        )

    bar_coords: dict[str, tuple[float, float, float]] = {}

    # Rows, Task Bars, Progress Shading, and Diamond Milestones
    for idx, t in enumerate(tasks):
        y_top = header_h + idx * row_h
        y_mid = y_top + row_h / 2
        row_bg = "#F7FAFC" if t["type"] == "phase" else ("#FFFFFF" if idx % 2 == 0 else "#FAFAFA")
        svg.append(
            f'<rect x="16" y="{y_top}" width="{total_w - 32}" height="{row_h}" fill="{row_bg}"/>'
        )
        svg.append(
            f'<line x1="16" y1="{y_top + row_h}" x2="{total_w - 16}" y2="{y_top + row_h}" stroke="#EDF2F7" stroke-width="1"/>'
        )

        weight = "bold" if t["type"] in {"phase", "milestone"} else "normal"
        title_str = f"{t.get('wbs', '')} {t['name']}".strip()
        if len(title_str) > 46:
            title_str = title_str[:43] + "..."
        svg.append(
            f'<text x="24" y="{y_top + 16}" font-size="11" font-weight="{weight}" fill="#1A202C">{escape(title_str)}</text>'
        )
        svg.append(
            f'<text x="24" y="{y_top + 30}" font-size="9.5" fill="#718096">{escape(t.get("owner", ""))}</text>'
        )
        svg.append(
            f'<text x="368" y="{y_top + 22}" font-size="10.5" font-weight="bold" fill="#2D3748">{int(t.get("progress", 0))}%</text>'
        )

        x1 = x_for_date(t["start_dt"])
        x2 = x_for_date(t["end_dt"] + timedelta(days=1))
        bar_w = max(10.0, x2 - x1)

        if t["is_milestone"]:
            cx = x_for_date(t["start_dt"]) + 4
            cy = y_mid
            pts = f"{cx},{cy - 8} {cx + 8},{cy} {cx},{cy + 8} {cx - 8},{cy}"
            svg.append(f'<polygon points="{pts}" fill="#D97706" stroke="#92400E" stroke-width="1.2"/>')
            bar_coords[t["id"]] = (cx - 8, cx + 8, cy)
        else:
            is_crit = t.get("is_critical", False)
            base_color = "#FEB2B2" if is_crit else ("#CBD5E0" if t["type"] == "phase" else "#BEE3F8")
            fill_color = "#C53030" if is_crit else ("#4A5568" if t["type"] == "phase" else "#2B6CB0")
            pct = max(0, min(100, int(t.get("progress", 0))))
            prog_w = bar_w * (pct / 100.0)

            svg.append(
                f'<rect x="{x1:.1f}" y="{y_top + 9}" width="{bar_w:.1f}" height="20" rx="4" fill="{base_color}"/>'
            )
            if prog_w > 0:
                svg.append(
                    f'<rect x="{x1:.1f}" y="{y_top + 9}" width="{prog_w:.1f}" height="20" rx="4" fill="{fill_color}"/>'
                )
            bar_coords[t["id"]] = (x1, x1 + bar_w, y_mid)

    # Dependency connector arrows
    for t in tasks:
        if t["id"] not in bar_coords:
            continue
        tx1, _, ty = bar_coords[t["id"]]
        for pred_id in t.get("dependencies", []):
            if pred_id in bar_coords:
                _, px2, py = bar_coords[pred_id]
                mid_x = max(px2 + 6, tx1 - 6)
                svg.append(
                    f'<path d="M {px2:.1f} {py:.1f} L {mid_x:.1f} {py:.1f} L {mid_x:.1f} {ty:.1f} L {tx1:.1f} {ty:.1f}" '
                    f'fill="none" stroke="#718096" stroke-width="1.2" stroke-dasharray="3,2"/>'
                )

    # Vertical Current-Date ("Today") Line
    if span_start <= today_dt <= span_end:
        tx = x_for_date(today_dt)
        y_bot = header_h + len(tasks) * row_h
        svg.append(
            f'<line x1="{tx:.1f}" y1="62" x2="{tx:.1f}" y2="{y_bot}" stroke="#E53E3E" stroke-width="2" stroke-dasharray="5,3"/>'
        )
        svg.append(
            f'<rect x="{tx - 24:.1f}" y="{y_bot + 4}" width="48" height="18" rx="3" fill="#E53E3E"/>'
        )
        svg.append(
            f'<text x="{tx:.1f}" y="{y_bot + 16}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#FFFFFF">TODAY</text>'
        )

    svg.append("</svg>")
    out_path.write_text("\n".join(svg), encoding="utf-8")
    return out_path


def write_native_xlsx(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
    scale: str,
) -> Path:
    """Builds a valid native Excel .xlsx OpenXML workbook with timeline grid, milestones, and Critical Path flags."""
    min_dt = min(t["start_dt"] for t in tasks)
    max_dt = max(t["end_dt"] for t in tasks)
    buckets = build_timeline_buckets(min_dt, max_dt, scale)

    def col_name(idx: int) -> str:
        res = ""
        n = idx + 1
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    rows_xml: list[str] = []

    def add_row(r_num: int, values: list[str]) -> None:
        cells = []
        for c_idx, val in enumerate(values):
            ref = f"{col_name(c_idx)}{r_num}"
            cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>')
        rows_xml.append(f'<row r="{r_num}">{"".join(cells)}</row>')

    add_row(1, [f"Gantt Schedule: {project_name}"])
    add_row(2, [f"Current Date (Today): {today_dt.isoformat()}", f"Scale: {scale.upper()}", "Legend: [CRIT] = Critical Path | ◆ = Milestone | █ = Active Bar"])
    headers = [
        "ID",
        "WBS",
        "Task / Milestone Name",
        "Resource / Owner",
        "Dependencies",
        "Start Date",
        "End Date",
        "% Complete",
        "Critical Path",
        "Schedule Status",
    ] + [b[0] for b in buckets]
    add_row(4, headers)

    for idx, t in enumerate(tasks, start=5):
        behind = (t["end_dt"] < today_dt and int(t.get("progress", 0)) < 100)
        sched_status = "COMPLETE" if int(t.get("progress", 0)) == 100 else ("BEHIND TODAY" if behind else "ON TRACK")
        crit_label = "CRITICAL" if t.get("is_critical") else ("MILESTONE" if t["is_milestone"] else "Standard")
        timeline_cells = []
        for _, b_start, b_end in buckets:
            active = not (t["end_dt"] < b_start or t["start_dt"] > b_end)
            if not active:
                timeline_cells.append("")
            elif t["is_milestone"]:
                timeline_cells.append("◆")
            elif t.get("is_critical"):
                timeline_cells.append(f"█ {t.get('progress', 0)}%")
            else:
                timeline_cells.append(f"▓ {t.get('progress', 0)}%")

        add_row(
            idx,
            [
                t["id"],
                t.get("wbs", ""),
                t["name"],
                t.get("owner", ""),
                ", ".join(t.get("dependencies", [])),
                t["start"],
                t["end"],
                f"{t.get('progress', 0)}%",
                crit_label,
                sched_status,
            ]
            + timeline_cells,
        )

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"<sheetData>{''.join(rows_xml)}</sheetData>"
        "</worksheet>"
    )

    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    wb_rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
          xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets><sheet name="Gantt Schedule" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""

    with zipfile.ZipFile(out_path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return out_path


def write_native_docx(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
) -> Path:
    """Builds a valid native Word .docx OpenXML document with schedule table and Critical Path summary."""
    crit_names = [t["name"] for t in tasks if t.get("is_critical") and t["type"] != "phase"]
    table_rows = []
    headers = ["WBS", "Task / Milestone", "Owner", "Deps", "Dates", "Done", "Critical"]
    hdr_cells = "".join(
        f"<w:tc><w:p><w:r><w:rPr><w:b/></w:rPr><w:t>{escape(h)}</w:t></w:r></w:p></w:tc>"
        for h in headers
    )
    table_rows.append(f"<w:tr>{hdr_cells}</w:tr>")

    for t in tasks:
        prefix = "◆ " if t["is_milestone"] else ""
        vals = [
            t.get("wbs", ""),
            f"{prefix}{t['name']}",
            t.get("owner", ""),
            ", ".join(t.get("dependencies", [])) or "-",
            f"{t['start']} to {t['end']}",
            f"{t.get('progress', 0)}%",
            "YES" if t.get("is_critical") else "No",
        ]
        cells = "".join(
            f"<w:tc><w:p><w:r><w:t>{escape(v)}</w:t></w:r></w:p></w:tc>" for v in vals
        )
        table_rows.append(f"<w:tr>{cells}</w:tr>")

    doc_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:rPr><w:b/><w:sz w:val="32"/></w:rPr><w:t>{escape(project_name)} — Project Gantt Schedule</w:t></w:r></w:p>
    <w:p><w:r><w:t>Current Date (Today): {today_dt.isoformat()} | Critical Path: {escape(" -> ".join(crit_names))}</w:t></w:r></w:p>
    <w:tbl>{''.join(table_rows)}</w:tbl>
  </w:body>
</w:document>"""

    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    with zipfile.ZipFile(out_path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", doc_xml)
    return out_path


def write_native_pptx(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
) -> Path:
    """Builds a valid widescreen 16:9 PowerPoint / Google Slides .pptx deck with native Gantt bars, diamonds, and Today line."""
    min_dt = min(t["start_dt"] for t in tasks)
    max_dt = max(t["end_dt"] for t in tasks)
    total_days = max(1, (max_dt - min_dt).days + 1)

    # Widescreen 16:9 EMUs: 12192000 x 6858000
    left_x = 4200000
    chart_w = 7400000
    top_y = 1350000
    row_h = min(540000, int(4800000 / max(1, len(tasks))))

    shapes: list[str] = []
    shape_id = 2

    def add_rect(x: int, y: int, cx: int, cy: int, fill_hex: str, label: str = "", geom: str = "rect") -> None:
        nonlocal shape_id
        text_xml = (
            f"<p:txBody><a:bodyPr wrap=\"square\" anchor=\"ctr\"/><a:lstStyle/>"
            f"<a:p><a:r><a:rPr lang=\"en-US\" sz=\"900\" b=\"1\"><a:solidFill><a:srgbClr val=\"1A202C\"/></a:solidFill></a:rPr>"
            f"<a:t>{escape(label)}</a:t></a:r></a:p></p:txBody>"
            if label
            else "<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody>"
        )
        shapes.append(
            f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{shape_id}" name="Shape{shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>
    <a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>
  </p:spPr>
  {text_xml}
</p:sp>"""
        )
        shape_id += 1

    # Title banner
    add_rect(400000, 300000, 11200000, 650000, "EDF2F7", f"{project_name} | Today: {today_dt.isoformat()} | Red = Critical Path | ◆ = Milestone")

    for idx, t in enumerate(tasks):
        y = top_y + idx * row_h
        lbl = f"{t.get('wbs', '')} {t['name']} ({t.get('owner', '')}) — {t.get('progress', 0)}%"
        add_rect(400000, y, 3650000, row_h - 40000, "F7FAFC", lbl[:54])

        s_off = (t["start_dt"] - min_dt).days
        e_off = (t["end_dt"] - min_dt).days + 1
        bx = left_x + int((s_off / total_days) * chart_w)
        bw = max(180000, int(((e_off - s_off) / total_days) * chart_w))

        if t["is_milestone"]:
            add_rect(bx, y + 40000, 260000, 260000, "D97706", "", geom="diamond")
        else:
            bg_hex = "FEB2B2" if t.get("is_critical") else "BEE3F8"
            fg_hex = "C53030" if t.get("is_critical") else "2B6CB0"
            add_rect(bx, y + 60000, bw, row_h - 140000, bg_hex)
            pct = max(0, min(100, int(t.get("progress", 0))))
            if pct > 0:
                add_rect(bx, y + 60000, max(60000, int(bw * (pct / 100.0))), row_h - 140000, fg_hex)

    # Vertical Today marker bar
    if min_dt <= today_dt <= max_dt:
        tx = left_x + int(((today_dt - min_dt).days / total_days) * chart_w)
        add_rect(tx, top_y - 120000, 35000, len(tasks) * row_h + 160000, "E53E3E")

    slide_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      {''.join(shapes)}
    </p:spTree>
  </p:cSld>
</p:sld>"""

    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""
    pres_rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
</Relationships>"""
    presentation = """<?xml version="1.0" encoding="UTF-8"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000" type="screen16x9"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""

    with zipfile.ZipFile(out_path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        zf.writestr("ppt/presentation.xml", presentation)
        zf.writestr("ppt/slides/slide1.xml", slide_xml)
    return out_path


def write_google_sheets_csv(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
    scale: str,
) -> Path:
    """Generates a Google Sheets CSV with live =IF() timeline formulas and TODAY() variance tracking."""
    min_dt = min(t["start_dt"] for t in tasks)
    max_dt = max(t["end_dt"] for t in tasks)
    buckets = build_timeline_buckets(min_dt, max_dt, scale)

    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([f"Gantt Schedule: {project_name}"])
        writer.writerow(["Current Date (Today):", today_dt.isoformat(), "Scale:", scale.upper()])
        writer.writerow(
            [
                "ID",
                "WBS",
                "Task / Milestone",
                "Owner",
                "Dependencies",
                "Start Date",
                "End Date",
                "% Complete",
                "Critical Path",
                "Today Variance",
            ]
            + [b[1].isoformat() for b in buckets]
        )
        for idx, t in enumerate(tasks, start=4):
            crit = "CRITICAL" if t.get("is_critical") else ("MILESTONE" if t["is_milestone"] else "Standard")
            var_formula = f'=IF(H{idx}=1, "Done", IF(G{idx}<$B$2, "Behind Today", "On Track"))'
            formulas = []
            for c_offset in range(len(buckets)):
                col_let = chr(75 + c_offset) if (75 + c_offset) <= 90 else f"A{chr(65 + (75 + c_offset - 91))}"
                marker = "◆" if t["is_milestone"] else "█"
                formulas.append(f'=IF(AND($F{idx}<={col_let}$3, $G{idx}>={col_let}$3), "{marker}", "")')
            writer.writerow(
                [
                    t["id"],
                    t.get("wbs", ""),
                    t["name"],
                    t.get("owner", ""),
                    ", ".join(t.get("dependencies", [])),
                    t["start"],
                    t["end"],
                    f"{t.get('progress', 0)}%",
                    crit,
                    var_formula,
                ]
                + formulas
            )
    return out_path


def write_markdown_doc(
    out_path: Path,
    project_name: str,
    tasks: list[dict[str, Any]],
    today_dt: date,
    svg_name: str,
) -> Path:
    crit_seq = " -> ".join(
        t["name"] for t in tasks if t.get("is_critical") and t["type"] != "phase"
    )
    lines = [
        f"# {project_name} — Gantt Schedule & Critical Path",
        "",
        f"* **Current Date (Today):** `{today_dt.isoformat()}`",
        f"* **Critical Path Sequence:** {crit_seq}",
        f"* **Visual Timeline Chart:** `./{svg_name}`",
        "",
        "| WBS | Task / Milestone | Owner | Dependencies | Start | End | % Done | Critical Path |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for t in tasks:
        icon = "◆ " if t["is_milestone"] else ""
        crit = "**CRITICAL**" if t.get("is_critical") else ("Milestone" if t["is_milestone"] else "No")
        deps = ", ".join(t.get("dependencies", [])) or "—"
        lines.append(
            f"| {t.get('wbs', '')} | {icon}{t['name']} | {t.get('owner', '')} | {deps} | {t['start']} | {t['end']} | {t.get('progress', 0)}% | {crit} |"
        )
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate platform-native Gantt charts with Critical Path.")
    parser.add_argument(
        "--platform",
        required=True,
        choices=["excel", "word", "powerpoint", "sheets", "docs", "slides", "all"],
        help="Target output application",
    )
    parser.add_argument(
        "--scale",
        default="weeks",
        choices=["days", "weeks", "months", "quarters"],
        help="Timeline bucket granularity (default: weeks)",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_EXAMPLE,
        help="Path to JSON task definition file (defaults to built-in example)",
    )
    parser.add_argument("--today", default=None, help="Override Today date YYYY-MM-DD")
    parser.add_argument("--out-dir", type=Path, default=Path("./outputs"), help="Output directory")
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    project_name = payload.get("project_name", "Project Schedule")
    today_dt = parse_iso_date(args.today or payload.get("today") or date.today().isoformat())
    tasks = compute_critical_path(payload.get("tasks", []))

    args.out_dir.mkdir(parents=True, exist_ok=True)
    base = slugify(project_name)
    svg_path = render_svg_gantt(args.out_dir / f"{base}-timeline.svg", project_name, tasks, today_dt, args.scale)

    targets = (
        ["excel", "word", "powerpoint", "sheets", "docs", "slides"]
        if args.platform == "all"
        else [args.platform]
    )
    generated: list[tuple[str, Path]] = [("Vector Timeline Visual (SVG)", svg_path)]

    for target in targets:
        if target == "excel":
            p = write_native_xlsx(args.out_dir / f"{base}-gantt.xlsx", project_name, tasks, today_dt, args.scale)
            generated.append(("Microsoft Excel Workbook (.xlsx)", p))
        elif target == "word":
            p = write_native_docx(args.out_dir / f"{base}-gantt.docx", project_name, tasks, today_dt)
            generated.append(("Microsoft Word Schedule (.docx)", p))
        elif target == "powerpoint":
            p = write_native_pptx(args.out_dir / f"{base}-gantt.pptx", project_name, tasks, today_dt)
            generated.append(("Microsoft PowerPoint Deck (.pptx)", p))
        elif target == "sheets":
            p = write_google_sheets_csv(args.out_dir / f"{base}-google-sheets.csv", project_name, tasks, today_dt, args.scale)
            generated.append(("Google Sheets Formula CSV (.csv)", p))
        elif target == "docs":
            p = write_markdown_doc(args.out_dir / f"{base}-google-docs.md", project_name, tasks, today_dt, svg_path.name)
            generated.append(("Google Docs Table & Spec (.md)", p))
        elif target == "slides":
            p = write_native_pptx(args.out_dir / f"{base}-google-slides.pptx", project_name, tasks, today_dt)
            generated.append(("Google Slides Compatible Deck (.pptx)", p))

    print(f"Generated Gantt Chart for: {project_name} (Today: {today_dt.isoformat()})")
    for label, path in generated:
        print(f"  - {label}: {path.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
