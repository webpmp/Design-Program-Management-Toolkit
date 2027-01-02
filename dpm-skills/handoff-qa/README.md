![Handoff QA](../../assets/cover-handoff-qa.png)

# `handoff-qa`

Audits Figma files, UI specifications, and handoff deliverables for **developer-readiness and file hygiene**—covering layer/frame naming, Auto Layout and responsive constraints, detached components and hidden layers, design tokens/Variables vs. raw values, UI states and edge cases, redlines/dev annotations, and exportable asset readiness.

> **Looking for WCAG 2.2, color contrast, or ARIA auditing?** Use the dedicated [`a11y-audit`](../a11y-audit/README.md) skill for accessibility compliance.

## Usage

Once installed, your AI agent will automatically load `handoff-qa` when you ask it to audit Figma specs for engineering handoff or run a pre-dev file hygiene check. You can also invoke it directly (for example, `/handoff-qa` in supported clients).

### What to Provide
- **Figma file/frame URL or handoff specs**: Share a Figma design URL (via Figma MCP), pasted spec notes, component definitions, or token/Variable mappings.
- **Target breakpoints & states (optional)**: Specify supported viewport sizes, responsive rules, or interactive states to verify.

### Example Prompts
- *"Audit this Figma frame for developer-readiness: check layer naming, Auto Layout constraints, detached components, and hidden layers."*
- *"Review these Figma handoff notes for raw hex/magic pixel values instead of semantic design tokens/Variables."*
- *"Check this component spec for missing UI states (`Hover`, `Focus`, `Disabled`, `Loading`, `Empty`, `Error`), edge-case truncation, and dev annotations."*
- *"Verify that all icons and illustrations in this handoff frame are export-ready (`SVG`/`@2x` PNG) with clean vector paths."*

### What It Produces
- **Handoff Verdict**: **Approved for Dev** or **Action Required Before Handoff**.
- **File Hygiene & Token Audit**: Flags generic layer names (`Frame 124`), missing Auto Layout/constraints, detached components, hidden layers, raw hex/magic pixel values, missing UI states, and incomplete redlines or export settings.
- **Developer Handoff Manifest**: A signed-off summary with categorized Blockers vs. Enhancements and explicit engineering notes.

### CLI Examples

`handoff-qa` is a prompt-and-reference-driven skill with no required CLI scripts.

## Related Guides

- [Figma Setup Guide](./references/figma-setup.md) — Configure `FIGMA_ACCESS_TOKEN` or Figma MCP for design file audits.
- [Design Token Rules](./references/design-token-rules.md) — Semantic token/Variable naming, spacing scale, and override rules.
- [Accessibility Audit (`a11y-audit`)](../a11y-audit/README.md) — Dedicated WCAG 2.2, color contrast, and live URL ARIA tag auditing.

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=handoff-qa)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(handoff-qa)%3A%20) (requires a GitHub account)
