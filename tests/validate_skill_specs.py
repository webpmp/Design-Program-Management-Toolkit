#!/usr/bin/env python3
"""
Validates all Agent Skills in the repository against the Agent Skills Specification
(https://agentskills.io/specification) and checks that referenced files exist.

Usage:
    python3 tests/validate_skill_specs.py
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "dpm-skills"
IGNORED_DIRS = {".git", ".github", "tests", "__pycache__", "node_modules"}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REL_PATH_PATTERN = re.compile(r"`((?:scripts|references|assets|examples)/[a-zA-Z0-9_./-]+)`")


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], str]:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")
    raw_yaml, body = parts[0][4:], parts[1]

    meta: dict[str, str] = {}
    current_key: str | None = None
    buffer: list[str] = []

    for line in raw_yaml.splitlines():
        if not line.startswith((" ", "\t")) and ":" in line:
            if current_key:
                meta[current_key] = " ".join(buffer).strip().strip('"').strip("'")
            key, val = line.split(":", 1)
            current_key = key.strip()
            cleaned = val.strip()
            buffer = [] if cleaned in {">-", "|", ">", "|-"} else [cleaned]
        elif current_key:
            buffer.append(line.strip())

    if current_key:
        meta[current_key] = " ".join(buffer).strip().strip('"').strip("'")

    return meta, body


def validate_all_skills() -> list[str]:
    errors: list[str] = []
    if not SKILLS_ROOT.exists():
        return [f"Skills directory not found at {SKILLS_ROOT}"]

    skill_dirs = sorted(
        [
            p
            for p in SKILLS_ROOT.iterdir()
            if p.is_dir() and p.name not in IGNORED_DIRS and not p.name.startswith(".")
        ]
    )

    if not skill_dirs:
        return ["No skill directories found in dpm-skills/."]

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"[{skill_dir.name}] Missing required SKILL.md")
            continue

        try:
            meta, body = parse_frontmatter(skill_md)
        except ValueError as exc:
            errors.append(f"[{skill_dir.name}] Frontmatter error: {exc}")
            continue

        # 1. Validate name matches directory and follows spec
        name = meta.get("name", "")
        if not name:
            errors.append(f"[{skill_dir.name}] Missing 'name' in SKILL.md frontmatter")
        elif name != skill_dir.name:
            errors.append(
                f"[{skill_dir.name}] Frontmatter name '{name}' does not match directory '{skill_dir.name}'"
            )
        elif not NAME_PATTERN.match(name) or len(name) > 64:
            errors.append(
                f"[{skill_dir.name}] Invalid skill name '{name}' (must be lowercase alphanumeric + hyphens, <=64 chars)"
            )

        # 2. Validate description exists and is <= 1024 chars
        desc = meta.get("description", "")
        if not desc:
            errors.append(f"[{skill_dir.name}] Missing 'description' in SKILL.md frontmatter")
        elif len(desc) > 1024:
            errors.append(
                f"[{skill_dir.name}] Description exceeds 1024 chars ({len(desc)} chars)"
            )

        # 3. Verify referenced local files exist inside the skill directory
        for rel_path in set(REL_PATH_PATTERN.findall(body)):
            target = skill_dir / rel_path
            if not target.exists():
                errors.append(
                    f"[{skill_dir.name}] Broken file reference in SKILL.md: '{rel_path}'"
                )

    return errors


def main() -> int:
    errors = validate_all_skills()
    if errors:
        print("=== Agent Skills Spec Validation FAILED ===\n", file=sys.stderr)
        for err in errors:
            print(f"  [x] {err}", file=sys.stderr)
        return 1

    print("All Agent Skills passed spec and file-reference validation!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
