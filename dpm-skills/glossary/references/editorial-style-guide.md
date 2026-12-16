# Editorial Style Guide

Follow these rules to keep project glossaries crisp, scannable, and consistent with the **a16z AI Glossary** editorial standard.

## 1. Term Heading Patterns

- **Acronym-first:** Use `ACRONYM (Full Expansion)` when the acronym is what people say in meetings and Slack (e.g., `RAG (Red/Amber/Green)`, `PRD (Product Requirements Document)`).
- **Term-first:** Use `Full Term (ACRONYM)` when the full phrase is primary and the acronym is secondary (e.g., `Design Program Manager (DPM)`).
- **Aliases:** Use `Primary Term / Alias` when two terms are used interchangeably (e.g., `Design Critique / Design Review`).

## 2. Writing Crisp Definitions (1–3 Sentences)

- **Sentence 1 (What it is):** Define the term directly in plain English using active voice. Avoid circular phrasing (e.g., don't define "Design Token" as "A token used in design").
- **Sentence 2 (Why it matters / context):** Explain how the team uses it or what problem it solves. Scope to the project or org when a term has a specific local meaning.
- **Sentence 3 (Optional example):** Include at most one concrete example if it clarifies the concept. Never add bloated per-term metadata tables.

## 3. Resolving Conflicting Terminology

When harvesting terms from multiple docs (PRDs, decks, Jira):
1. Flag any term with two or more conflicting definitions.
2. Present both variants to the user with their source documents.
3. Merge into a single canonical entry—or split into context-scoped entries (e.g., `Release Gate (Design)` vs. `Release Gate (Engineering)`)—only after confirmation.

## 4. Incremental Updates

- Preserve human-edited definitions during `--merge` updates unless explicitly instructed to overwrite.
- Avoid introducing undefined nested acronyms inside a definition; if an acronym is used, ensure it also has its own glossary entry.
