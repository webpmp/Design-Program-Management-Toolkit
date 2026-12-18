#!/usr/bin/env python3
"""
Calculates WCAG 2.1 / 2.2 relative luminance and contrast ratios for hex color pairs.
Supports single CLI color pairs or batch auditing from a JSON file.

Usage:
    python3 scripts/check_contrast.py --fg "#1F2937" --bg "#FFFFFF"
    python3 scripts/check_contrast.py examples/color-pairs.json --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

HEX_PATTERN = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def normalize_hex(hex_str: str) -> tuple[int, int, int]:
    match = HEX_PATTERN.match(hex_str.strip())
    if not match:
        raise ValueError(f"Invalid hex color: '{hex_str}'")
    raw = match.group(1)
    if len(raw) == 3:
        raw = "".join(c * 2 for c in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = relative_luminance(normalize_hex(fg_hex))
    l2 = relative_luminance(normalize_hex(bg_hex))
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def evaluate_pair(
    name: str, fg: str, bg: str, text_type: str = "normal"
) -> dict[str, Any]:
    ratio = contrast_ratio(fg, bg)
    t_type = text_type.lower()

    required_aa = 3.0 if t_type in {"large", "ui", "icon", "border"} else 4.5
    required_aaa = 4.5 if t_type in {"large", "ui", "icon", "border"} else 7.0

    passes_aa = ratio >= required_aa
    passes_aaa = ratio >= required_aaa

    return {
        "name": name,
        "foreground": fg if fg.startswith("#") else f"#{fg}",
        "background": bg if bg.startswith("#") else f"#{bg}",
        "type": t_type,
        "contrast_ratio": ratio,
        "required_aa": required_aa,
        "wcag_aa": "PASS" if passes_aa else "FAIL",
        "wcag_aaa": "PASS" if passes_aaa else "FAIL",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify WCAG 2.2 color contrast ratios for design handoff."
    )
    parser.add_argument(
        "json_path",
        nargs="?",
        type=Path,
        help="Optional path to JSON file containing a list of color pairs",
    )
    parser.add_argument("--fg", help="Foreground hex color (e.g., #111827)")
    parser.add_argument("--bg", help="Background hex color (e.g., #FFFFFF)")
    parser.add_argument(
        "--type",
        choices=["normal", "large", "ui"],
        default="normal",
        help="Element type: normal text (4.5:1), large text (3.0:1), or UI component (3.0:1)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON",
    )

    args = parser.parse_args()
    results: list[dict[str, Any]] = []

    try:
        if args.fg and args.bg:
            results.append(evaluate_pair("CLI Pair", args.fg, args.bg, args.type))
        elif args.json_path:
            if not args.json_path.exists():
                print(f"Error: File not found: {args.json_path}", file=sys.stderr)
                return 1
            payload = json.loads(args.json_path.read_text(encoding="utf-8"))
            pairs = payload.get("pairs", payload) if isinstance(payload, dict) else payload
            for idx, item in enumerate(pairs, start=1):
                results.append(
                    evaluate_pair(
                        item.get("name", f"Pair {idx}"),
                        item["fg"],
                        item["bg"],
                        item.get("type", "normal"),
                    )
                )
        else:
            parser.error("Provide either --fg and --bg, or a path to a JSON file.")
    except (ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    failures = [r for r in results if r["wcag_aa"] == "FAIL"]
    overall_status = "PASS" if not failures else "FAIL"
    output = {
        "status": overall_status,
        "total_checked": len(results),
        "aa_failures": len(failures),
        "results": results,
    }

    if args.json:
        print(json.dumps(output, indent=2))
    else:
        print(f"=== WCAG 2.2 AA Contrast Audit ({overall_status}) ===\n")
        for r in results:
            badge = "[PASS]" if r["wcag_aa"] == "PASS" else "[FAIL]"
            print(
                f"  {badge} {r['name']} ({r['type']}): {r['foreground']} on {r['background']} "
                f"-> {r['contrast_ratio']}:1 (Req: {r['required_aa']}:1)"
            )
        print()

    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
