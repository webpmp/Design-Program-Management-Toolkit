![Glossary](../../assets/cover-glossary.png)

# `glossary`

Create, harvest, incrementally update, and publish clean, scannable project glossaries across **Markdown (`GLOSSARY.md`)**, **JSON (`glossary.json`)**, and **Plain Text (`glossary.txt`)**, with **deterministic deep-linking to individual entries**.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r glossary ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `glossary` when you ask it to build, update, validate, or auto-link project glossaries, acronyms, or domain terminology. You can also invoke it directly (for example, `/glossary` in supported clients).

### What to Provide
- Source notes, meeting transcripts, PRDs, `Term: Definition` text files, or an existing `glossary.json` / `GLOSSARY.md` file you want to build from or update.
- Desired output formats (`md`, `json`, `txt`) and, if applicable, any target Markdown document (such as `docs/PRD.md`) you want scanned for first-occurrence deep-links.

### Example Prompts
- "Build a project glossary from these notes and export Markdown, JSON, and plain text."
- "Merge these new acronyms into `glossary.json` and update `GLOSSARY.md`."
- "Auto-link glossary terms in `docs/PRD.md` so readers can jump directly to definitions."
- "Check `glossary.json` for duplicate terms, colliding slugs, or broken A–Z jump links."

### What It Produces
- Clean, scannable glossaries in Markdown (`GLOSSARY.md`), JSON (`glossary.json`), and plain text (`glossary.txt`) featuring a dynamic A–Z jump-link index, alphabetical sections, and concise 1–3 sentence definitions.
- Deterministic GitHub-compatible anchor slugs (stored as `"slug"` and `"anchor"` in `glossary.json`), optional first-occurrence auto-linking in external Markdown docs, and validation checks for duplicates or slug collisions.

### CLI Examples

```bash
# Build md, json, and txt from a base glossary + incremental updates
python3 scripts/build_glossary.py \
  --input assets/sample-glossary.json \
  --merge assets/sample-updates.txt \
  --out-dir /tmp/glossary-out \
  --formats md,json,txt

# Validate an existing glossary
python3 scripts/build_glossary.py --input /tmp/glossary-out/glossary.json --check

# Preview or apply deep-links in a Markdown document
python3 scripts/build_glossary.py \
  --input /tmp/glossary-out/glossary.json \
  --link-doc docs/PRD.md
```

## Key Features

- **Clear, Consistent Glossary Format:**
  - Dynamic **A–Z jump-link index** at the top showing only letters that contain entries.
  - Alphabetical **A–Z letter sections** with `### Term (ACRONYM)` or `### Term / Alias` headings.
  - Concise, plain-English **1–3 sentence definitions** (no bloated per-term metadata tables).
- **Deterministic Entry Deep-Linking:**
  - Every term generates a GitHub-compatible heading anchor slug (e.g., `GLOSSARY.md#design-token`, `GLOSSARY.md#rag-redambergreen`) and stores `"slug"` and `"anchor"` in `glossary.json`.
  - Optional `--link-doc <file.md>` mode scans external Markdown docs and inserts first-occurrence links to matching glossary entries without touching headings, code blocks, or existing links.
- **Incremental Updates & Zero-Dependency CLI:**
  - Merge new `Term: Definition` text files, Markdown glossaries, or JSON updates into an existing `glossary.json` without losing human-edited definitions.

## Artifacts

| File | Purpose |
| :--- | :--- |
| [SKILL.md](./SKILL.md) | Agent Skill definition and workflow |
| [scripts/build_glossary.py](./scripts/build_glossary.py) | Zero-dependency Python CLI for building, merging, linking, and validating glossaries |
| [references/editorial-style-guide.md](./references/editorial-style-guide.md) | Rules for crisp 1–3 sentence definitions, acronyms, and conflict resolution |
| [references/schema-and-formats.md](./references/schema-and-formats.md) | JSON schema, GitHub slugification rules, and Markdown/text layout specs |
| [assets/sample-glossary.json](./assets/sample-glossary.json) | Sample DesignOps/product glossary fixture |
| [assets/sample-updates.txt](./assets/sample-updates.txt) | Sample incremental `Term: Definition` update fixture |

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=glossary)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(glossary)%3A%20) (requires a GitHub account)
