---
name: glossary
description: >-
  Creates and maintains centralized project glossaries by harvesting terminology,
  standardizing acronyms and definitions, resolving conflicts, and publishing
  searchable, cross-referenceable entries across Markdown, JSON, and Plain Text.
  Harvests terms, acronyms, and project language from PRDs, specs, decks,
  research notes, and Jira exports. Adds, edits, merges, and deprecates entries
  while preserving existing definitions. Standardizes terminology with concise,
  plain-English definitions and A–Z organization. Identifies duplicate terms,
  conflicting definitions, undefined acronyms, and inconsistent language.
  Generates deterministic deep links to individual glossary entries for
  referencing in project documentation. Exports synchronized Markdown (.md),
  JSON (.json), and Plain Text (.txt) files. Use when creating a project
  glossary, building an acronym dictionary, aligning cross-functional
  terminology, harvesting terms from project documents, or maintaining a shared
  source of truth for project language.
license: Apache-2.0
metadata:
  author: design-ops
  version: "1.0"
---

# Project Glossary Builder & Multi-Format Publisher

Build, maintain, and publish scannable, a16z-style project glossaries with deterministic deep-linking across Markdown, JSON, and Plain Text.

## Workflow

1. **Determine Input & Harvest Mode**
   - **Manual / Conversational Updates:** Add, edit, merge, or deprecate individual terms from plain-English chat prompts, pasted bullet lists, or `Term: Definition` text blocks.
   - **Document Harvesting:** Scan project documents (PRDs, decks, research notes, Jira exports) to extract project-specific codenames, acronyms, and domain jargon. Flag conflicting definitions across files and confirm with the user before publishing.

2. **Apply Editorial Rules (a16z Glossary Standard)**
   - Format headings consistently:
     - `ACRONYM (Full Expansion)` when the acronym is primary (e.g., `RAG (Red/Amber/Green)`).
     - `Full Term (ACRONYM)` when the full term is primary (e.g., `Design Program Manager (DPM)`).
     - `Term / Alias` when two terms are interchangeable.
   - Keep definitions tight: **1–3 sentences**, plain English, active voice, self-contained, and context-scoped when needed. Include at most one concrete example—no bloated per-term metadata tables.
   - Preserve human-edited definitions during incremental updates unless explicitly asked to overwrite them.
   - See [editorial-style-guide.md](references/editorial-style-guide.md) for detailed writing rules.

3. **Ensure Deterministic Deep-Linking & Cross-Doc Referencing**
   - Render every term heading as an H3 (`### <Term>`) with a deterministic GitHub-Flavored Markdown anchor slug (`#<slug>`) and matching `"slug"` and `"anchor"` fields in `glossary.json`.
   - Generate ready-to-paste Markdown links (e.g., `[RAG](path/to/GLOSSARY.md#rag-redambergreen)`) or auto-link first occurrences in external Markdown docs using `scripts/build_glossary.py --link-doc <markdown_file>`.

4. **Generate Multi-Format Outputs**
   - Maintain a canonical sorted `glossary.json` as the single source of truth and deterministically render synchronized `GLOSSARY.md` and `glossary.txt` outputs:
     ```bash
     python3 scripts/build_glossary.py \
       --input path/to/glossary.json \
       --merge path/to/updates.txt \
       --out-dir path/to/output \
       --formats md,json,txt
     ```
   - See [schema-and-formats.md](references/schema-and-formats.md) for the exact JSON schema, slugification rules, and output templates.

5. **Run Quality Checks & Report**
   - Validate alphabetical order, zero duplicate terms/aliases, zero colliding anchor slugs, and valid A–Z jump-bar anchors:
     ```bash
     python3 scripts/build_glossary.py --input path/to/glossary.json --check
     ```
   - Report any circular definitions, undefined nested acronyms, or conflicting terms before finalizing.
