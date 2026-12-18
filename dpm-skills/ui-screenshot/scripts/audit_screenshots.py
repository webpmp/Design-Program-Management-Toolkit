#!/usr/bin/env python3
"""
Zero-dependency PNG screenshot audit CLI.

Verifies that every expected screen in a manifest exists in the output directory,
has valid PNG magic bytes, exceeds the minimum byte size, and matches expected
landscape/portrait IHDR pixel dimensions.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
DEFAULT_MIN_BYTES = 1024


def read_png_ihdr(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != PNG_MAGIC:
        raise ValueError("Invalid PNG magic bytes")
    chunk_type = data[12:16]
    if chunk_type != b"IHDR":
        raise ValueError(f"Expected IHDR chunk, found {chunk_type!r}")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def audit_screenshots(manifest_path: Path, output_dir: Path, min_bytes: int = DEFAULT_MIN_BYTES) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    screens = manifest.get("screens", [])
    results = []
    passed = 0
    failed = 0

    for entry in screens:
        screen_id = entry["id"]
        filename = entry["filename"]
        orientation = entry.get("orientation", "landscape")
        expected_w = entry.get("width")
        expected_h = entry.get("height")
        file_path = output_dir / filename

        errors = []
        width = None
        height = None
        size_bytes = 0

        if not file_path.exists():
            errors.append(f"Missing file: {filename}")
        else:
            size_bytes = file_path.stat().st_size
            if size_bytes <= min_bytes:
                errors.append(f"File too small ({size_bytes} bytes <= {min_bytes})")
            try:
                width, height = read_png_ihdr(file_path)
                if expected_w and width != expected_w:
                    errors.append(f"Width {width}px != expected {expected_w}px")
                if expected_h and height != expected_h:
                    errors.append(f"Height {height}px != expected {expected_h}px")
                if orientation == "landscape" and width <= height:
                    errors.append(f"Expected landscape (width > height), got {width}x{height}")
                elif orientation in ("portrait", "mobile") and height <= width:
                    errors.append(f"Expected {orientation} (height > width), got {width}x{height}")
            except ValueError as exc:
                errors.append(str(exc))

        ok = len(errors) == 0
        if ok:
            passed += 1
        else:
            failed += 1

        results.append(
            {
                "id": screen_id,
                "filename": filename,
                "orientation": orientation,
                "width": width,
                "height": height,
                "size_bytes": size_bytes,
                "status": "pass" if ok else "fail",
                "errors": errors,
            }
        )

    return {
        "total": len(screens),
        "passed": passed,
        "failed": failed,
        "status": "pass" if failed == 0 else "fail",
        "results": results,
    }


def format_markdown(report: dict) -> str:
    lines = [
        "# Screenshot QA Audit Report",
        "",
        f"- **Total:** {report['total']} | **Passed:** {report['passed']} | **Failed:** {report['failed']}",
        "",
        "| Screen | File | Orientation | Dimensions | Size (bytes) | Status | Notes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in report["results"]:
        dims = f"{r['width']}x{r['height']}" if r["width"] and r["height"] else "-"
        notes = "; ".join(r["errors"]) if r["errors"] else "OK"
        lines.append(
            f"| `{r['id']}` | `{r['filename']}` | {r['orientation']} | {dims} | {r['size_bytes']} | {r['status'].upper()} | {notes} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit PNG screenshots against a manifest.")
    parser.add_argument("--manifest", required=True, type=Path, help="Path to manifest JSON")
    parser.add_argument("--dir", required=True, type=Path, help="Directory containing PNGs")
    parser.add_argument("--min-bytes", type=int, default=DEFAULT_MIN_BYTES, help="Minimum PNG size in bytes")
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format")
    args = parser.parse_args()

    report = audit_screenshots(args.manifest, args.dir, args.min_bytes)
    if args.format == "markdown":
        print(format_markdown(report))
    else:
        print(json.dumps(report, indent=2))
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
