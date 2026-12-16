# Project Glossary Builder & Multi-Format Publisher (`glossary`)

Create, harvest, incrementally update, and publish clean, scannable project glossaries across **Markdown (`GLOSSARY.md`)**, **JSON (`glossary.json`)**, and **Plain Text (`glossary.txt`)**, with **deterministic deep-linking to individual entries**.

## Key Features

- **a16z-Inspired Editorial Format:**
  - Dynamic **A–Z jump-link index** at the top showing only letters that contain entries.
  - Alphabetical **A–Z letter sections** with `### Term (ACRONYM)` or `### Term / Alias` headings.
  - Concise, plain-English **1–3 sentence definitions** (no bloated per-term metadata tables).
- **Deterministic Entry Deep-Linking:**
  - Every term generates a GitHub-compatible heading anchor slug (e.g., `GLOSSARY.md#design-token`, `GLOSSARY.md#rag-redambergreen`) and stores `"slug"` and `"anchor"` in `glossary.json`.
  - Optional `--link-doc <file.md>` mode scans external Markdown docs and inserts first-occurrence links to matching glossary entries without touching headings, code blocks, or existing links.
- **Incremental Updates & Zero-Dependency CLI:**
  - Merge new `Term: Definition` text files, Markdown glossaries, or JSON updates into an existing `glossary.json` without losing human-edited definitions.

## Plain-English Chat Prompts

- *"Build a project glossary from these notes and export Markdown, JSON, and plain text."*
- *"Merge these new acronyms into `glossary.json` and update `GLOSSARY.md`."*
- *"Auto-link glossary terms in `docs/PRD.md` so readers can jump directly to definitions."*
- *"Check `glossary.json` for duplicate terms, colliding slugs, or broken A–Z jump links."*

## CLI Usage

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

## Artifacts

| File | Purpose |
| :--- | :--- |
| [SKILL.md](./SKILL.md) | Agent Skill definition and workflow |
| [scripts/build_glossary.py](./scripts/build_glossary.py) | Zero-dependency Python CLI for building, merging, linking, and validating glossaries |
| [references/editorial-style-guide.md](./references/editorial-style-guide.md) | Rules for crisp 1–3 sentence definitions, acronyms, and conflict resolution |
| [references/schema-and-formats.md](./references/schema-and-formats.md) | JSON schema, GitHub slugification rules, and Markdown/text layout specs |
| [assets/sample-glossary.json](./assets/sample-glossary.json) | Sample DesignOps/product glossary fixture |
| [assets/sample-updates.txt](./assets/sample-updates.txt) | Sample incremental `Term: Definition` update fixture |
