---
name: project-knowledge
description: >-
  Zero-dependency project document search and synthesis skill that indexes and queries local or
  cloud-synced project folders (Google Drive, OneDrive, Dropbox, Box, or local repositories)
  containing PowerPoint presentations (.pptx), Word documents (.docx), Excel workbooks (.xlsx),
  PDF files (.pdf), Markdown (.md), CSV (.csv), and text files. Automatically detects and
  re-indexes new, modified, or deleted files via file fingerprinting before every query, ranks
  results with BM25 keyword and exact-phrase scoring, pinpoints exact slide numbers, worksheet
  tabs, page numbers, or section headings, and flags version conflicts between older meeting
  notes and newer PRDs. Use whenever answering questions across user research reports, meeting
  notes, scope documents, product requirement documents, or project artifacts.
license: Apache-2.0
metadata:
  author: design-ops
  version: "1.0"
---

# Project Knowledge Search & Synthesis (`project-knowledge`)

Search, cross-reference, and synthesize answers from project folders containing user research reports, meeting notes, scope documents, PRDs, spreadsheets, and slide decks—using zero external Python dependencies and automatic incremental refresh whenever files are added, updated, or removed.

## Workflow

1. **Configure Project Folders (One-Time or Whenever Adding Directories)**
   - Check if `outputs/kb-config.json` exists. If not, register the user's project directories (local folders or locally synced Google Drive, OneDrive, Dropbox, or Box paths):
     `python3 scripts/project_kb.py configure --folders "<dir1>,<dir2>" --out-dir ./outputs`
   - To inspect indexed files and chunk counts at any time:
     `python3 scripts/project_kb.py status --out-dir ./outputs`

2. **Auto-Refresh & Query on Every Question**
   - Always run `query` directly—the script automatically compares file modification timestamps (`mtime`) and byte sizes against `outputs/knowledge-index.json`, re-indexing only new or edited files and purging deleted files before searching:
     `python3 scripts/project_kb.py query "<user question>" --top-k 8 --out-dir ./outputs`
   - You can also force a full rebuild if needed:
     `python3 scripts/project_kb.py refresh --force --out-dir ./outputs`

3. **Synthesize Answer with Pinpoint Citations & Conflict Checks**
   - Answer the user's question directly using only the retrieved evidence chunks.
   - Cite the exact source file, artifact type, and structural location on every claim:
     - Presentations (`.pptx`): `[Deck.pptx — Slide 12]`
     - Spreadsheets (`.xlsx`, `.csv`): `[Metrics.xlsx — Tab: Usability]`
     - PDF & Word Docs (`.pdf`, `.docx`): `[Checkout-PRD.pdf — Page 4]` or `[Scope.docx — Section: Timeline]`
     - Markdown/Text (`.md`, `.txt`): `[2026-11-18-Critique.md — ## Navigation Decision]`
   - **Version & Conflict Detection:** Compare `modified_date` and artifact types across matching chunks. If an older meeting note or archived draft conflicts with a newer PRD or scope document, explicitly highlight both sources, note the dates, and prioritize the newer authoritative spec.
   - If the folders contain no relevant evidence, state clearly what is missing rather than guessing.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Strict Read-Only Access:** Never modify, rename, move, or delete any user files inside indexed project folders. Write index state strictly inside `./outputs/`.
- **Zero External Python Dependencies:** `scripts/project_kb.py` uses only Python standard library modules (`zipfile`, `xml.etree.ElementTree`, `zlib`, `re`, `math`, `json`, `csv`, `pathlib`).
- **Automatic Freshness:** Never skip the incremental refresh step when answering a question—new or edited files in synced folders must be picked up automatically.
