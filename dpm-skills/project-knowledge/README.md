# Project Knowledge Search & Synthesis (`project-knowledge`)

Search across your project folders to answer questions from user research reports, meeting notes, scope documents, product requirement documents (PRDs), spreadsheets, and presentation decks—with automatic incremental refresh whenever files are added, updated, or deleted.

---

## Key Capabilities

* **Zero External Python Dependencies:** Parses PowerPoint (`.pptx`), Word (`.docx`), Excel (`.xlsx`), PDF (`.pdf`), Markdown (`.md`), CSV (`.csv`), JSON (`.json`), and plain text (`.txt`) using only Python's standard library.
* **Automatic Incremental Refresh:** Fingerprints every file by path, size, and modification timestamp (`mtime`). Whenever you ask a question, new and edited files are indexed automatically in milliseconds and deleted files are purged.
* **Exact Pinpoint Citations:** Indexes by structural boundary so every answer cites the exact slide number (`Slide 14`), spreadsheet tab (`Tab: Usability Findings`), PDF page (`Page 6`), or document heading (`Section: Scope & Timeline`).
* **Artifact Classification & Conflict Awareness:** Tags files (`PRD / Scope Spec`, `User Research`, `Meeting Notes`, `Metrics / Data Sheet`, `Archive / Older Draft`) and tracks modification dates so newer PRDs take precedence over older meeting notes when decisions change.
* **Works With Local & Cloud-Synced Folders:** Index one or multiple folders—including locally synced Google Drive, OneDrive, Dropbox, or Box project directories.

---

## Supported File Formats

| Format | Extensions | Structural Citation Boundary |
| :--- | :--- | :--- |
| **Presentations** | `.pptx` | Slide number + speaker notes (`Slide 1`, `Slide 2`) |
| **Word Documents** | `.docx` | Document headings (`Section: <Heading>`) |
| **Excel Workbooks** | `.xlsx` | Worksheet tab names (`Tab: <Sheet Name>`) |
| **PDF Documents** | `.pdf` | Page number (`Page 1`, `Page 2`) |
| **Markdown & Notes** | `.md`, `.markdown`, `.txt` | Markdown headings (`Section: <Heading>`) |
| **Tabular & Data** | `.csv`, `.json` | Table / JSON blocks |

---

## Quick Start

```bash
# 1. Register one or more project folders (local or cloud-synced)
python3 scripts/project_kb.py configure \
  --folders "./examples/sample-project" \
  --out-dir ./outputs

# 2. Ask a question (automatically refreshes new/modified files before searching)
python3 scripts/project_kb.py query "What were the top checkout usability findings and target launch scope?" \
  --out-dir ./outputs

# 3. Inspect all indexed files, artifact classifications, and chunk counts
python3 scripts/project_kb.py status --out-dir ./outputs
```
