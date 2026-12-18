#!/usr/bin/env python3
"""
Zero-Dependency Project Knowledge Indexer & BM25 Search Engine.
Extracts structured chunks with pinpoint locations (Slide, Sheet/Tab, Page, Heading)
from .pptx, .docx, .xlsx, .pdf, .md, .txt, .csv, and .json files using only Python's
standard library. Automatically refreshes new, modified, and deleted files on every query.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SAMPLE_DIR = SKILL_DIR / "examples" / "sample-project"

SUPPORTED_EXTS = {
    ".pptx",
    ".docx",
    ".xlsx",
    ".pdf",
    ".md",
    ".markdown",
    ".txt",
    ".csv",
    ".json",
}

SKIP_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".DS_Store",
    ".idea",
    ".vscode",
}

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "was", "are", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "can", "this", "that", "these", "those", "it", "its", "we",
    "our", "you", "your", "they", "their", "what", "which", "who", "when", "where",
    "why", "how", "about", "into", "over", "after", "before", "between", "any",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9][a-z0-9\-_.]*[a-z0-9]|[a-z0-9]", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def classify_artifact(path: Path) -> str:
    lower = str(path).lower()
    if any(k in lower for k in ("archive", "old", "deprecated", "draft-v0", "backup")):
        return "Archive / Older Draft"
    if any(k in lower for k in ("prd", "requirement", "spec", "scope", "sow", "brief")):
        return "PRD / Scope Spec"
    if any(k in lower for k in ("research", "usability", "interview", "survey", "user-study", "findings")):
        return "User Research"
    if any(k in lower for k in ("meeting", "notes", "minutes", "critique", "standup", "sync", "retro")):
        return "Meeting Notes"
    if path.suffix.lower() in {".xlsx", ".csv"}:
        return "Metrics / Data Sheet"
    if path.suffix.lower() == ".pptx":
        return "Presentation Deck"
    return "Project Document"


def chunk_long_text(text: str, base_location: str, max_chars: int = 1400) -> list[tuple[str, str]]:
    cleaned = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [(base_location, cleaned)]
    paragraphs = cleaned.split("\n\n")
    chunks: list[tuple[str, str]] = []
    buf: list[str] = []
    cur_len = 0
    part = 1
    for para in paragraphs:
        if cur_len + len(para) > max_chars and buf:
            chunks.append((f"{base_location} (Part {part})", "\n\n".join(buf)))
            part += 1
            buf = [para]
            cur_len = len(para)
        else:
            buf.append(para)
            cur_len += len(para) + 2
    if buf:
        loc = f"{base_location} (Part {part})" if part > 1 else base_location
        chunks.append((loc, "\n\n".join(buf)))
    return chunks


def extract_pptx(path: Path) -> list[tuple[str, str]]:
    results: list[tuple[str, str]] = []
    with zipfile.ZipFile(path, "r") as zf:
        slide_names = sorted(
            [n for n in zf.namelist() if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=lambda s: int(re.search(r"(\d+)", s).group(1)),  # type: ignore[union-attr]
        )
        for slide_name in slide_names:
            slide_num = re.search(r"(\d+)", slide_name).group(1)  # type: ignore[union-attr]
            root = ET.fromstring(zf.read(slide_name))
            texts = [el.text.strip() for el in root.iter() if el.tag.endswith("}t") and el.text and el.text.strip()]
            notes_path = f"ppt/notesSlides/notesSlide{slide_num}.xml"
            if notes_path in zf.namelist():
                nroot = ET.fromstring(zf.read(notes_path))
                ntexts = [el.text.strip() for el in nroot.iter() if el.tag.endswith("}t") and el.text and el.text.strip()]
                if ntexts:
                    texts.append("Speaker Notes: " + " ".join(ntexts))
            joined = "\n".join(texts)
            results.extend(chunk_long_text(joined, f"Slide {slide_num}"))
    return results


def extract_docx(path: Path) -> list[tuple[str, str]]:
    results: list[tuple[str, str]] = []
    with zipfile.ZipFile(path, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return results
        root = ET.fromstring(zf.read("word/document.xml"))
        current_heading = "Document Overview"
        buf: list[str] = []

        for p in root.iter():
            if not p.tag.endswith("}p"):
                continue
            p_texts = [t.text for t in p.iter() if t.tag.endswith("}t") and t.text]
            line = "".join(p_texts).strip()
            if not line:
                continue
            is_heading = False
            for pstyle in p.iter():
                if pstyle.tag.endswith("}pStyle"):
                    val = next((v for k, v in pstyle.attrib.items() if k.endswith("}val") or k == "val"), "")
                    if "heading" in val.lower() or "title" in val.lower():
                        is_heading = True
                        break
            if is_heading:
                if buf:
                    results.extend(chunk_long_text("\n".join(buf), f"Section: {current_heading}"))
                    buf = []
                current_heading = line[:90]
            else:
                buf.append(line)
        if buf:
            results.extend(chunk_long_text("\n".join(buf), f"Section: {current_heading}"))
    return results


def col_letters_to_idx(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha()).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(0, idx - 1)


def extract_xlsx(path: Path) -> list[tuple[str, str]]:
    results: list[tuple[str, str]] = []
    with zipfile.ZipFile(path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.iter():
                if si.tag.endswith("}si"):
                    parts = [t.text for t in si.iter() if t.tag.endswith("}t") and t.text]
                    shared_strings.append("".join(parts))

        sheet_titles: list[tuple[str, str]] = []
        if "xl/workbook.xml" in zf.namelist() and "xl/_rels/workbook.xml.rels" in zf.namelist():
            wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
            rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target: dict[str, str] = {}
            for rel in rels_root:
                rid = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "").lstrip("/")
                if target and not target.startswith("xl/"):
                    target = "xl/" + target
                rid_to_target[rid] = target
            for sh in wb_root.iter():
                if sh.tag.endswith("}sheet"):
                    name = sh.attrib.get("name", "Sheet")
                    rid = next((v for k, v in sh.attrib.items() if k.endswith("}id")), "")
                    target = rid_to_target.get(rid, "")
                    if target in zf.namelist():
                        sheet_titles.append((name, target))

        if not sheet_titles:
            for n in sorted(zf.namelist()):
                if re.match(r"^xl/worksheets/sheet\d+\.xml$", n):
                    sheet_titles.append((Path(n).stem, n))

        for title, sheet_path in sheet_titles:
            sroot = ET.fromstring(zf.read(sheet_path))
            rows_out: list[str] = []
            for row in sroot.iter():
                if not row.tag.endswith("}row"):
                    continue
                row_cells: dict[int, str] = {}
                for c in row:
                    if not c.tag.endswith("}c"):
                        continue
                    ref = c.attrib.get("r", "A1")
                    c_type = c.attrib.get("t", "")
                    val_text = ""
                    for child in c:
                        if child.tag.endswith("}v") and child.text is not None:
                            if c_type == "s":
                                idx = int(child.text)
                                val_text = shared_strings[idx] if 0 <= idx < len(shared_strings) else child.text
                            else:
                                val_text = child.text
                        elif child.tag.endswith("}is"):
                            val_text = "".join(t.text for t in child.iter() if t.tag.endswith("}t") and t.text)
                    if val_text.strip():
                        row_cells[col_letters_to_idx(ref)] = val_text.strip()
                if row_cells:
                    ordered = [row_cells[k] for k in sorted(row_cells)]
                    rows_out.append(" | ".join(ordered))
            results.extend(chunk_long_text("\n".join(rows_out), f"Tab: {title}"))
    return results


def decode_pdf_literal(raw: str) -> str:
    raw = raw.replace(r"\n", "\n").replace(r"\r", "\r").replace(r"\t", "\t")
    raw = raw.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\")
    return raw


def extract_pdf(path: Path) -> list[tuple[str, str]]:
    # Prefer OS native pdftotext if installed for maximum font-encoding accuracy
    if shutil.which("pdftotext"):
        proc = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=False)
        if proc.returncode == 0 and proc.stdout.strip():
            pages = proc.stdout.split("\x0c")
            out: list[tuple[str, str]] = []
            for idx, pg in enumerate(pages, start=1):
                if pg.strip():
                    out.extend(chunk_long_text(pg, f"Page {idx}"))
            if out:
                return out

    # Pure-Python fallback: scan uncompressed and FlateDecode PDF streams
    data = path.read_bytes()
    streams = re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, flags=re.DOTALL)
    extracted_pages: list[str] = []
    for raw_stream in streams:
        decoded = raw_stream
        try:
            decoded = zlib.decompress(raw_stream)
        except zlib.error:
            pass
        text_ops = re.findall(rb"\(([^()\\]*(?:\\.[^()\\]*)*)\)\s*(?:Tj|'|\"|\])", decoded)
        if text_ops:
            pieces = [decode_pdf_literal(t.decode("latin-1", errors="ignore")) for t in text_ops]
            joined = " ".join(p.strip() for p in pieces if p.strip())
            if len(joined) > 20:
                extracted_pages.append(joined)

    if not extracted_pages:
        return []
    out = []
    for idx, page_txt in enumerate(extracted_pages, start=1):
        out.extend(chunk_long_text(page_txt, f"Page {idx}"))
    return out


def extract_markdown_or_text(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".csv":
        reader = csv.reader(io.StringIO(text))
        rows = [" | ".join(cell.strip() for cell in r if cell.strip()) for r in reader if any(r)]
        return chunk_long_text("\n".join(rows), "CSV Table")
    if path.suffix.lower() == ".json":
        try:
            parsed = json.loads(text)
            pretty = json.dumps(parsed, indent=2)
            return chunk_long_text(pretty, "JSON Document")
        except json.JSONDecodeError:
            return chunk_long_text(text, "JSON Text")

    lines = text.splitlines()
    results: list[tuple[str, str]] = []
    current_heading = "Overview"
    buf: list[str] = []
    for line in lines:
        heading_match = re.match(r"^(#{1,4})\s+(.+)$", line.strip())
        if heading_match:
            if buf:
                results.extend(chunk_long_text("\n".join(buf), f"Section: {current_heading}"))
                buf = []
            current_heading = heading_match.group(2).strip()[:90]
        else:
            buf.append(line)
    if buf:
        results.extend(chunk_long_text("\n".join(buf), f"Section: {current_heading}"))
    return results


def extract_file_chunks(path: Path) -> list[tuple[str, str]]:
    ext = path.suffix.lower()
    if ext == ".pptx":
        return extract_pptx(path)
    if ext == ".docx":
        return extract_docx(path)
    if ext == ".xlsx":
        return extract_xlsx(path)
    if ext == ".pdf":
        return extract_pdf(path)
    return extract_markdown_or_text(path)


def discover_files(folders: list[Path]) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for folder in folders:
        if not folder.exists():
            continue
        if folder.is_file() and folder.suffix.lower() in SUPPORTED_EXTS:
            found[str(folder.resolve())] = folder.resolve()
            continue
        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for fname in files:
                if fname.startswith("~$") or fname.startswith("."):
                    continue
                fpath = Path(root) / fname
                if fpath.suffix.lower() in SUPPORTED_EXTS:
                    found[str(fpath.resolve())] = fpath.resolve()
    return found


def load_index(index_path: Path) -> dict[str, Any]:
    if index_path.exists():
        return json.loads(index_path.read_text(encoding="utf-8"))
    return {"updated_at": None, "files": {}, "chunks": []}


def refresh_index(folders: list[Path], index_path: Path, force: bool = False) -> tuple[dict[str, Any], dict[str, int]]:
    state = {"updated_at": None, "files": {}, "chunks": []} if force else load_index(index_path)
    existing_files: dict[str, Any] = state.get("files", {})
    existing_chunks: list[dict[str, Any]] = state.get("chunks", [])

    current_files = discover_files(folders)
    stats = {"added": 0, "updated": 0, "removed": 0, "unchanged": 0}

    removed_paths = set(existing_files.keys()) - set(current_files.keys())
    if removed_paths:
        stats["removed"] = len(removed_paths)
        for rp in removed_paths:
            existing_files.pop(rp, None)

    kept_chunks = [c for c in existing_chunks if c["file_path"] not in removed_paths]
    new_chunks: list[dict[str, Any]] = []

    for fpath_str, fpath in sorted(current_files.items()):
        stat = fpath.stat()
        mtime = round(stat.st_mtime, 3)
        size = stat.st_size
        prev = existing_files.get(fpath_str)
        if prev and prev.get("mtime") == mtime and prev.get("size") == size:
            stats["unchanged"] += 1
            continue

        if prev:
            stats["updated"] += 1
            kept_chunks = [c for c in kept_chunks if c["file_path"] != fpath_str]
        else:
            stats["added"] += 1

        mod_iso = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime("%Y-%m-%d")
        artifact_type = classify_artifact(fpath)
        try:
            extracted = extract_file_chunks(fpath)
        except Exception as exc:  # noqa: BLE001
            print(f"Warning: Could not parse {fpath.name}: {exc}", file=sys.stderr)
            extracted = []

        existing_files[fpath_str] = {
            "file_name": fpath.name,
            "mtime": mtime,
            "size": size,
            "modified_date": mod_iso,
            "artifact_type": artifact_type,
            "chunk_count": len(extracted),
        }

        for idx, (loc, text) in enumerate(extracted):
            tokens = tokenize(f"{fpath.name} {loc} {text}")
            new_chunks.append(
                {
                    "id": f"{fpath.name}#{idx}",
                    "file_path": fpath_str,
                    "file_name": fpath.name,
                    "artifact_type": artifact_type,
                    "modified_date": mod_iso,
                    "location": loc,
                    "text": text,
                    "tokens": tokens,
                }
            )

    all_chunks = kept_chunks + new_chunks
    state["updated_at"] = datetime.now(tz=timezone.utc).isoformat()
    state["files"] = existing_files
    state["chunks"] = all_chunks

    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state, stats


def bm25_search(query: str, chunks: list[dict[str, Any]], top_k: int = 8) -> list[dict[str, Any]]:
    q_tokens = tokenize(query)
    if not q_tokens or not chunks:
        return []

    phrase = re.sub(r"\s+", " ", query.lower().strip())
    n_docs = len(chunks)
    avg_dl = sum(len(c.get("tokens", [])) for c in chunks) / max(1, n_docs)
    k1 = 1.5
    b = 0.75

    df: Counter[str] = Counter()
    for c in chunks:
        for tok in set(c.get("tokens", [])):
            df[tok] += 1

    scored: list[tuple[float, dict[str, Any]]] = []
    for c in chunks:
        c_tokens = c.get("tokens", [])
        if not c_tokens:
            continue
        tf = Counter(c_tokens)
        dl = len(c_tokens)
        score = 0.0
        for qt in q_tokens:
            if qt not in tf:
                continue
            idf = math.log(1.0 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
            freq = tf[qt]
            denom = freq + k1 * (1.0 - b + b * (dl / max(1.0, avg_dl)))
            score += idf * ((freq * (k1 + 1.0)) / denom)

        if score <= 0.0:
            continue

        haystack = f"{c['file_name']} {c['location']} {c['text']}".lower()
        if len(phrase) >= 4 and phrase in haystack:
            score *= 1.35
        if any(qt in c["file_name"].lower() or qt in c["location"].lower() for qt in q_tokens):
            score *= 1.15
        if c.get("artifact_type") == "Archive / Older Draft":
            score *= 0.85

        scored.append((round(score, 4), c))

    scored.sort(key=lambda item: (item[0], item[1].get("modified_date", "")), reverse=True)
    results: list[dict[str, Any]] = []
    for sc, ch in scored[:top_k]:
        results.append(
            {
                "score": sc,
                "file_name": ch["file_name"],
                "file_path": ch["file_path"],
                "artifact_type": ch["artifact_type"],
                "modified_date": ch["modified_date"],
                "location": ch["location"],
                "citation": f"[{ch['file_name']} — {ch['location']}]",
                "excerpt": ch["text"],
            }
        )
    return results


def resolve_folders(args: argparse.Namespace) -> list[Path]:
    cfg_path = args.out_dir / "kb-config.json"
    if getattr(args, "folders", None):
        raw_list = [p.strip() for p in args.folders.split(",") if p.strip()]
        return [Path(os.path.expanduser(p)).resolve() for p in raw_list]
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        return [Path(os.path.expanduser(p)).resolve() for p in cfg.get("folders", [])]
    return [DEFAULT_SAMPLE_DIR.resolve()]


def cmd_configure(args: argparse.Namespace) -> int:
    folders = resolve_folders(args)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = args.out_dir / "kb-config.json"
    cfg = {"folders": [str(f) for f in folders]}
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    index_path = args.out_dir / "knowledge-index.json"
    state, stats = refresh_index(folders, index_path, force=False)
    print(f"Configured {len(folders)} folder(s) -> {cfg_path.resolve()}")
    print(
        f"Indexed {len(state['files'])} file(s) ({len(state['chunks'])} searchable chunks) | "
        f"added={stats['added']}, updated={stats['updated']}, removed={stats['removed']}, unchanged={stats['unchanged']}"
    )
    return 0


def cmd_refresh(args: argparse.Namespace) -> int:
    folders = resolve_folders(args)
    index_path = args.out_dir / "knowledge-index.json"
    state, stats = refresh_index(folders, index_path, force=args.force)
    print(
        f"Refreshed index ({len(state['files'])} files, {len(state['chunks'])} chunks) | "
        f"added={stats['added']}, updated={stats['updated']}, removed={stats['removed']}, unchanged={stats['unchanged']}"
    )
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    folders = resolve_folders(args)
    index_path = args.out_dir / "knowledge-index.json"
    state = load_index(index_path)
    print(f"Configured folders: {[str(f) for f in folders]}")
    print(f"Indexed files: {len(state.get('files', {}))} | Total chunks: {len(state.get('chunks', []))}")
    for _, meta in sorted(state.get("files", {}).items(), key=lambda kv: kv[1]["file_name"]):
        print(
            f"  - {meta['file_name']} [{meta['artifact_type']}] | "
            f"modified={meta['modified_date']} | chunks={meta['chunk_count']}"
        )
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    folders = resolve_folders(args)
    index_path = args.out_dir / "knowledge-index.json"
    state, stats = refresh_index(folders, index_path, force=False)
    hits = bm25_search(args.question, state.get("chunks", []), top_k=args.top_k)

    output = {
        "question": args.question,
        "index_refresh_stats": stats,
        "indexed_file_count": len(state.get("files", {})),
        "match_count": len(hits),
        "results": hits,
    }
    if args.json:
        print(json.dumps(output, indent=2))
        return 0

    print(
        f"Index status: {len(state['files'])} files "
        f"(+{stats['added']} new, ~{stats['updated']} updated, -{stats['removed']} removed)\n"
    )
    if not hits:
        print("No matching passages found in the indexed project folders.")
        return 0

    for idx, h in enumerate(hits, start=1):
        print(f"### {idx}. {h['citation']} ({h['artifact_type']} | Updated: {h['modified_date']} | Score: {h['score']})")
        print(h["excerpt"])
        print()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Zero-dependency Project Knowledge Indexer & Search Engine (PPTX, DOCX, XLSX, PDF, MD, CSV)."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cfg = sub.add_parser("configure", help="Register project folders and build initial index")
    p_cfg.add_argument("--folders", required=True, help="Comma-separated folder paths")
    p_cfg.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_cfg.set_defaults(func=cmd_configure)

    p_ref = sub.add_parser("refresh", help="Incrementally re-index new, modified, or deleted files")
    p_ref.add_argument("--folders", default=None, help="Optional comma-separated folder paths")
    p_ref.add_argument("--force", action="store_true", help="Rebuild full index from scratch")
    p_ref.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_ref.set_defaults(func=cmd_refresh)

    p_stat = sub.add_parser("status", help="Show indexed files, artifact types, and chunk counts")
    p_stat.add_argument("--folders", default=None)
    p_stat.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_stat.set_defaults(func=cmd_status)

    p_q = sub.add_parser("query", help="Auto-refresh index and search across project documents")
    p_q.add_argument("question", help="Question or search terms")
    p_q.add_argument("--folders", default=None, help="Optional comma-separated folder paths")
    p_q.add_argument("--top-k", type=int, default=8)
    p_q.add_argument("--json", action="store_true", help="Output structured JSON")
    p_q.add_argument("--out-dir", type=Path, default=Path("./outputs"))
    p_q.set_defaults(func=cmd_query)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
