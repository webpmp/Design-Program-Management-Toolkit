#!/usr/bin/env python3
"""
Pre-flight validator for Markdown design briefs prior to running the critique-prep skill.
Uses only Python standard library modules for maximum portability across agent environments.

Usage:
python3 scripts/validate_brief.py path/to/design-brief.md
python3 scripts/validate_brief.py path/to/design-brief.md --stage high-fi --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_SECTIONS = [
    ("Context & Goal", r"^##+\s+.*(context|goal|problem|overview).*$"),
    ("Feedback Needed", r"^##+\s+.*(feedback|questions|ask).*$"),
    ("Out of Scope", r"^##+\s+.*(out of scope|parking lot|non-goals).*$"),
]

STAGE_LINK_REQUIREMENTS = {
    "concept": {"figma": False, "prd_or_research": False},
    "wireframe": {"figma": True, "prd_or_research": True},
    "high-fi": {"figma": True, "prd_or_research": True},
    "handoff": {"figma": True, "prd_or_research": True},
}

FIGMA_URL_PATTERN = re.compile(
    r"https?://(?:www\.)?figma\.com/(?:file|design|proto|board)/[a-zA-Z0-9]+",
    re.IGNORECASE,
)

GENERIC_URL_PATTERN = re.compile(
    r"""https?://[^\s)>"']+""",
    re.IGNORECASE,
)

PLACEHOLDER_PATTERN = re.compile(
    r"\[(?:Feature|Project|Date|Designer|Ready|Targeted|Item|Fix|PRD|Primary|1–2)[^\]]*\]",
    re.IGNORECASE,
)


def parse_sections(content: str) -> dict[str, str]:
    """Splits markdown content into a dictionary keyed by heading line."""
    sections: dict[str, list[str]] = {"_preamble": []}
    current_heading = "_preamble"

    for line in content.splitlines():
        if re.match(r"^#{1,6}\s+", line.strip()):
            current_heading = line.strip()
            sections[current_heading] = []
        else:
            sections[current_heading].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


def validate_brief(file_path: Path, stage: str) -> dict[str, Any]:
    if not file_path.exists() or not file_path.is_file():
        return {
            "status": "ERROR",
            "blockers": [f"File not found: {file_path}"],
            "warnings": [],
            "metrics": {},
        }

    content = file_path.read_text(encoding="utf-8")
    sections = parse_sections(content)
    headings = list(sections.keys())

    blockers: list[str] = []
    warnings: list[str] = []

    feedback_section_body = ""
    for label, pattern in REQUIRED_SECTIONS:
        matched_heading = next(
            (h for h in headings if re.match(pattern, h, re.IGNORECASE)), None
        )
        if not matched_heading:
            blockers.append(f"Missing required section: '{label}'")
        else:
            body = sections[matched_heading]
            if len(body) < 15:
                blockers.append(
                    f"Section '{matched_heading}' is empty or too brief to provide context."
                )
            if "feedback" in label.lower():
                feedback_section_body = body

    placeholders = PLACEHOLDER_PATTERN.findall(content)
    if placeholders:
        unique_placeholders = sorted(set(placeholders))
        blockers.append(
            f"Unfilled template placeholders found ({len(unique_placeholders)}): "
            + ", ".join(unique_placeholders[:5])
        )

    if stage != "concept" and re.search(r"\blorem ipsum\b", content, re.IGNORECASE):
        warnings.append(
            "Placeholder 'Lorem ipsum' detected; realistic copy is recommended past Concept stage."
        )

    all_urls = GENERIC_URL_PATTERN.findall(content)
    figma_urls = FIGMA_URL_PATTERN.findall(content)
    non_figma_urls = [u for u in all_urls if not FIGMA_URL_PATTERN.match(u)]

    stage_rules = STAGE_LINK_REQUIREMENTS.get(stage, STAGE_LINK_REQUIREMENTS["wireframe"])

    if stage_rules["figma"] and not figma_urls:
        blockers.append(
            f"Missing valid Figma URL (figma.com/file/... or figma.com/design/...) required for '{stage}' stage."
        )
    elif not figma_urls:
        warnings.append("No Figma link detected (acceptable for early Concept stage).")

    if stage_rules["prd_or_research"] and not non_figma_urls:
        warnings.append(
            "No supporting PRD, Jira/Linear ticket, or user research link detected."
        )

    if feedback_section_body:
        bullet_or_num_items = re.findall(
            r"^\s*(?:[-*+]|\d+\.)\s+.+", feedback_section_body, re.MULTILINE
        )
        question_marks = feedback_section_body.count("?")
        if not bullet_or_num_items and question_marks == 0:
            blockers.append(
                "Feedback section lacks structured bullet points or explicit questions ('?')."
            )
        elif question_marks == 0:
            warnings.append(
                "Feedback items do not end with explicit questions—phrasing as questions prevents unfocused critique."
            )

    if len(blockers) >= 2:
        status = "NOT_READY"
    elif len(blockers) == 1:
        status = "BLOCKED_SINGLE"
    elif warnings:
        status = "READY_WITH_WARNINGS"
    else:
        status = "READY"

    return {
        "status": status,
        "stage": stage,
        "file": str(file_path),
        "blockers": blockers,
        "warnings": warnings,
        "metrics": {
            "total_words": len(content.split()),
            "figma_links_count": len(figma_urls),
            "supporting_links_count": len(non_figma_urls),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a Markdown design brief before running critique-prep."
    )
    parser.add_argument("brief_path", type=Path, help="Path to the Markdown brief file")
    parser.add_argument(
        "--stage",
        choices=["concept", "wireframe", "high-fi", "handoff"],
        default="wireframe",
        help="Review milestone stage (default: wireframe)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as machine-readable JSON",
    )

    args = parser.parse_args()
    result = validate_brief(args.brief_path, args.stage)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"=== Critique Brief Validation ({result['status']}) ===")
        print(f"File:  {result.get('file')}")
        print(f"Stage: {result.get('stage')}\n")

        if result["blockers"]:
            print("BLOCKERS (Must fix before critique):")
            for b in result["blockers"]:
                print(f"  [x] {b}")
            print()

        if result["warnings"]:
            print("WARNINGS (Recommended improvements):")
            for w in result["warnings"]:
                print(f"  [!] {w}")
            print()

        if not result["blockers"] and not result["warnings"]:
            print("All structural and link checks passed.\n")

    return 1 if result["blockers"] else 0


if __name__ == "__main__":
    sys.exit(main())
