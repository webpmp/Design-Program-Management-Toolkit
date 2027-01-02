![Project Knowledge](../../assets/cover-project-knowledge.png)

# `project-knowledge`

Search across your project folders to answer questions from user research reports, meeting notes, scope documents, product requirement documents (PRDs), spreadsheets, and presentation decks—with automatic incremental refresh whenever files are added, updated, or deleted.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r project-knowledge ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `project-knowledge` when you ask it to search, query, or synthesize project documents and folders. You can also invoke it directly (for example, `/project-knowledge` in supported clients)—or simply drag and drop your project folder into your AI chat (or paste the folder path) and ask in plain English.

### What to Provide
- One or more local or cloud-synced project folders (Google Drive, OneDrive, Dropbox, or Box) containing docs such as `.pptx`, `.docx`, `.xlsx`, `.pdf`, `.md`, `.csv`, `.json`, or `.txt`.
- Your specific question in plain English—such as a decision check, conflict scan, risk summary, or status update.

### Example Prompts
- "Search my Q1 Checkout project folder [drag folder here] for mobile usability findings and flag any conflicts with the PRD."
- "What did we decide about the navigation redesign in last week's meeting notes? Cite the exact page or slide."
- "Summarize all open risks and scope changes across these project docs [drag folder here]."
- "Check if any new files were added to my Design System folder since yesterday and update my summary."

### What It Produces
- Direct answers grounded in your project files with exact pinpoint citations (slide number, spreadsheet tab, PDF page, or document heading).
- Conflict-aware summaries that tag artifact types (`PRD / Scope Spec`, `User Research`, `Meeting Notes`, `Metrics / Data Sheet`, `Archive / Older Draft`) and prioritize newer specs over older notes.

### CLI Examples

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

## Key Capabilities

* **Zero External Python Dependencies:** Parses PowerPoint (`.pptx`), Word (`.docx`), Excel (`.xlsx`), PDF (`.pdf`), Markdown (`.md`), CSV (`.csv`), JSON (`.json`), and plain text (`.txt`) using only Python's standard library.
* **Automatic Incremental Refresh:** Fingerprints every file by path, size, and modification timestamp (`mtime`). Whenever you ask a question, new and edited files are indexed automatically in milliseconds and deleted files are purged.
* **Exact Pinpoint Citations:** Indexes by structural boundary so every answer cites the exact slide number (`Slide 14`), spreadsheet tab (`Tab: Usability Findings`), PDF page (`Page 6`), or document heading (`Section: Scope & Timeline`).
* **Artifact Classification & Conflict Awareness:** Tags files (`PRD / Scope Spec`, `User Research`, `Meeting Notes`, `Metrics / Data Sheet`, `Archive / Older Draft`) and tracks modification dates so newer PRDs take precedence over older meeting notes when decisions change.
* **Works With Local & Cloud-Synced Folders:** Index one or multiple folders—including locally synced Google Drive, OneDrive, Dropbox, or Box project directories.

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

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=project-knowledge)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(project-knowledge)%3A%20) (requires a GitHub account)
