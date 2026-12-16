# Schema & Output Formats

## 1. Canonical JSON Schema (`glossary.json`)

`glossary.json` is the single source of truth, stored as UTF-8 JSON with 2-space indentation.

```json
{
  "title": "Project Glossary",
  "generated_at": "2026-12-16T15:00:00Z",
  "term_count": 2,
  "letters": ["D", "R"],
  "terms": [
    {
      "term": "Design Token",
      "definition": "A named, platform-agnostic variable storing a visual design decision such as color, spacing, or typography. Teams use tokens to keep Figma libraries and production code synchronized.",
      "slug": "design-token",
      "anchor": "#design-token"
    },
    {
      "term": "RAG (Red/Amber/Green)",
      "definition": "A traffic-light status indicator used in weekly program rollups to communicate schedule, scope, or quality health. Red signals a blocker requiring escalation, Amber signals manageable risk, and Green signals on-track delivery.",
      "slug": "rag-redambergreen",
      "anchor": "#rag-redambergreen"
    }
  ]
}
```

## 2. GitHub-Compatible Anchor Slugification

Every `### <Term>` heading in `GLOSSARY.md` maps deterministically to a GitHub-Flavored Markdown anchor:
1. Convert the heading text to lowercase.
2. Replace spaces with hyphens (`-`).
3. Strip all characters except ASCII letters (`a-z`), digits (`0-9`), hyphens (`-`), and underscores (`_`).
4. Store the result as `"slug"` and `"#<slug>"` as `"anchor"` in `glossary.json`.

## 3. Markdown Layout (`GLOSSARY.md`)

- **Title:** `# <Glossary Title>`
- **Jump Bar:** Dynamic A–Z index showing only letters that have entries, e.g.:
  `[D](#d) · [R](#r)`
- **Letter Sections:** `## A` through `## Z` (only active letters).
- **Entries:** `### <Term>` followed by a blank line and the 1–3 sentence definition.

## 4. Plain Text Layout (`glossary.txt`)

- **Header:** Uppercase title and underline.
- **Letter Dividers:** `=== A ===`
- **Entries:** `<TERM> — <Definition>` separated by blank lines.
