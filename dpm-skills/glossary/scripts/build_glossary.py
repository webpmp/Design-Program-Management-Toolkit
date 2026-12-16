#!/usr/bin/env python3
"""Zero-dependency CLI to build, merge, link, and validate project glossaries."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def github_slug(text: str) -> str:
    """Compute a GitHub-Flavored Markdown heading anchor slug."""
    slug = text.strip().lower().replace(" ", "-")
    slug = re.sub(r"[^a-z0-9\-_]", "", slug)
    return slug


def letter_bucket(term: str) -> str:
    """Return uppercase A-Z bucket for a term, or '#' for non-alphabetic."""
    for ch in term.strip():
        if ch.isalpha():
            return ch.upper()
    return "#"


def parse_json_glossary(path: Path) -> Tuple[str, List[Dict[str, str]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    title = data.get("title", "Project Glossary")
    raw_terms = data.get("terms", [])
    entries: List[Dict[str, str]] = []
    for item in raw_terms:
        term = str(item.get("term", "")).strip()
        definition = str(item.get("definition", "")).strip()
        if term and definition:
            entries.append({"term": term, "definition": definition})
    return title, entries


def parse_txt_glossary(path: Path) -> Tuple[str, List[Dict[str, str]]]:
    entries: List[Dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("===") or line.startswith("#"):
            continue
        if " — " in line:
            term, definition = line.split(" — ", 1)
        elif ":" in line:
            term, definition = line.split(":", 1)
        else:
            continue
        term = term.strip()
        definition = definition.strip()
        if term and definition:
            entries.append({"term": term, "definition": definition})
    return "Project Glossary", entries


def parse_md_glossary(path: Path) -> Tuple[str, List[Dict[str, str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    title = "Project Glossary"
    entries: List[Dict[str, str]] = []
    current_term: Optional[str] = None
    current_def: List[str] = []

    for line in lines:
        if line.startswith("# ") and title == "Project Glossary":
            title = line[2:].strip()
            continue
        if line.startswith("### "):
            if current_term and current_def:
                entries.append({
                    "term": current_term,
                    "definition": " ".join(current_def).strip(),
                })
            current_term = line[4:].strip()
            current_def = []
        elif line.startswith("## "):
            if current_term and current_def:
                entries.append({
                    "term": current_term,
                    "definition": " ".join(current_def).strip(),
                })
                current_term = None
                current_def = []
        elif current_term is not None:
            stripped = line.strip()
            if stripped:
                current_def.append(stripped)

    if current_term and current_def:
        entries.append({
            "term": current_term,
            "definition": " ".join(current_def).strip(),
        })
    return title, entries


def load_glossary(path: Path) -> Tuple[str, List[Dict[str, str]]]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return parse_json_glossary(path)
    if suffix == ".md":
        return parse_md_glossary(path)
    if suffix == ".txt":
        return parse_txt_glossary(path)
    raise ValueError(f"Unsupported input format: {path.suffix}")


def normalize_entries(entries: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Deduplicate by lowercase term, sort alphabetically, and attach slug/anchor."""
    by_key: Dict[str, Dict[str, str]] = {}
    for entry in entries:
        key = entry["term"].strip().lower()
        if key not in by_key:
            by_key[key] = {
                "term": entry["term"].strip(),
                "definition": entry["definition"].strip(),
            }

    sorted_entries = sorted(by_key.values(), key=lambda e: e["term"].lower())
    result: List[Dict[str, str]] = []
    for entry in sorted_entries:
        slug = github_slug(entry["term"])
        result.append({
            "term": entry["term"],
            "definition": entry["definition"],
            "slug": slug,
            "anchor": f"#{slug}",
        })
    return result


def merge_entries(
    base: List[Dict[str, str]], updates: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    """Merge updates into base without overwriting existing definitions."""
    merged: Dict[str, Dict[str, str]] = {}
    for entry in base:
        merged[entry["term"].strip().lower()] = dict(entry)
    for entry in updates:
        key = entry["term"].strip().lower()
        if key not in merged:
            merged[key] = dict(entry)
    return normalize_entries(list(merged.values()))


def build_json_payload(title: str, entries: List[Dict[str, str]]) -> Dict[str, Any]:
    letters: List[str] = []
    for entry in entries:
        b = letter_bucket(entry["term"])
        if b not in letters:
            letters.append(b)
    return {
        "title": title,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "term_count": len(entries),
        "letters": letters,
        "terms": entries,
    }


def render_markdown(title: str, entries: List[Dict[str, str]]) -> str:
    grouped: Dict[str, List[Dict[str, str]]] = {}
    for entry in entries:
        b = letter_bucket(entry["term"])
        grouped.setdefault(b, []).append(entry)

    letters = sorted(grouped.keys(), key=lambda x: (x == "#", x))
    jump_bar = " · ".join(f"[{l}](#{l.lower()})" for l in letters)

    lines: List[str] = [f"# {title}", "", jump_bar, ""]
    for letter in letters:
        lines.append(f"## {letter}")
        lines.append("")
        for entry in grouped[letter]:
            lines.append(f"### {entry['term']}")
            lines.append("")
            lines.append(entry["definition"])
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_txt(title: str, entries: List[Dict[str, str]]) -> str:
    grouped: Dict[str, List[Dict[str, str]]] = {}
    for entry in entries:
        b = letter_bucket(entry["term"])
        grouped.setdefault(b, []).append(entry)

    letters = sorted(grouped.keys(), key=lambda x: (x == "#", x))
    lines: List[str] = [title.upper(), "=" * len(title), ""]
    for letter in letters:
        lines.append(f"=== {letter} ===")
        lines.append("")
        for entry in grouped[letter]:
            lines.append(f"{entry['term']} — {entry['definition']}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def validate_entries(entries: List[Dict[str, str]]) -> List[str]:
    """Return a list of validation errors, or empty list if valid."""
    errors: List[str] = []
    seen_terms: set = set()
    seen_slugs: Dict[str, str] = {}

    terms_lower = [e["term"].lower() for e in entries]
    if terms_lower != sorted(terms_lower):
        errors.append("Terms are not sorted alphabetically.")

    for entry in entries:
        term = entry["term"]
        key = term.lower()
        if key in seen_terms:
            errors.append(f"Duplicate term: {term}")
        seen_terms.add(key)

        slug = entry.get("slug") or github_slug(term)
        if not slug:
            errors.append(f"Empty slug for term: {term}")
        elif slug in seen_slugs:
            errors.append(
                f"Slug collision '{slug}' between '{seen_slugs[slug]}' and '{term}'"
            )
        else:
            seen_slugs[slug] = term

    return errors


def link_markdown_doc(
    doc_path: Path, entries: List[Dict[str, str]], glossary_ref: str = "GLOSSARY.md"
) -> str:
    """Insert first-occurrence deep-links into a Markdown doc outside code/headings/links."""
    lines = doc_path.read_text(encoding="utf-8").splitlines()
    linked_terms: set = set()
    in_code_block = False
    out_lines: List[str] = []

    # Sort longest terms first to avoid partial-match shadowing
    sorted_terms = sorted(entries, key=lambda e: len(e["term"]), reverse=True)

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            out_lines.append(line)
            continue
        if in_code_block or stripped.startswith("#"):
            out_lines.append(line)
            continue

        updated = line
        for entry in sorted_terms:
            term = entry["term"]
            if term in linked_terms:
                continue
            # Match whole word/phrase not already inside [...](...)
            pattern = re.compile(rf"(?<!\[)\b({re.escape(term)})\b(?!\]\()")
            if pattern.search(updated):
                updated = pattern.sub(
                    rf"[\1]({glossary_ref}#{entry['slug']})", updated, count=1
                )
                linked_terms.add(term)
        out_lines.append(updated)

    return "\n".join(out_lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build, merge, link, and validate project glossaries."
    )
    parser.add_argument("--input", required=True, help="Path to base glossary (.json, .md, .txt)")
    parser.add_argument("--merge", help="Optional incremental update file (.json, .md, .txt)")
    parser.add_argument("--out-dir", default=".", help="Output directory (default: .)")
    parser.add_argument(
        "--formats",
        default="md,json,txt",
        help="Comma-separated output formats: md,json,txt (default: md,json,txt)",
    )
    parser.add_argument("--check", action="store_true", help="Validate glossary and exit")
    parser.add_argument("--link-doc", help="Markdown file to auto-link against glossary")
    parser.add_argument("--in-place", action="store_true", help="Write --link-doc changes in place")
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    title, base_entries = load_glossary(input_path)
    entries = normalize_entries(base_entries)

    if args.merge:
        _, update_entries = load_glossary(Path(args.merge))
        entries = merge_entries(entries, update_entries)

    if args.check:
        errors = validate_entries(entries)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        print(f"OK: {len(entries)} terms validated with zero errors.")
        return 0

    if args.link_doc:
        doc_path = Path(args.link_doc)
        linked = link_markdown_doc(doc_path, entries)
        if args.in_place:
            doc_path.write_text(linked, encoding="utf-8")
            print(f"Updated {doc_path}")
        else:
            print(linked, end="")
        return 0

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}

    if "json" in formats:
        payload = build_json_payload(title, entries)
        (out_dir / "glossary.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    if "md" in formats:
        (out_dir / "GLOSSARY.md").write_text(
            render_markdown(title, entries), encoding="utf-8"
        )
    if "txt" in formats:
        (out_dir / "glossary.txt").write_text(
            render_txt(title, entries), encoding="utf-8"
        )

    print(f"Generated {sorted(formats)} in {out_dir} ({len(entries)} terms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
