![Handoff QA](../../assets/cover-handoff-qa.png)

# `handoff-qa`

Audits UI specifications, Figma handoff notes, and front-end component code (or live URLs in browser-enabled agents) for design token compliance, interactive UI states, ARIA semantics, and WCAG 2.2 AA accessibility before handoff or during implementation QA.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r handoff-qa ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `handoff-qa` when you ask it to audit specs for engineering handoff or run a pre-dev QA check. You can also invoke it directly (for example, `/handoff-qa` in supported clients).

### What to Provide
- **UI specs, markup, or code**: Paste Figma handoff notes, component definitions, HTML/JSX, or CSS/React snippets (or share a live URL if your AI client has web-browsing or DOM-inspection access). See the [Live URL & Browser Inspection Setup Guide](./references/live-url-and-browser-setup.md)
- **Colors or tokens (optional)**: Provide foreground/background hex pairs or a JSON token palette to run automated WCAG contrast checks.

### Example Prompts
- "Audit these Figma handoff notes and React component props for missing states and token compliance before we hand off to engineering."
- "Check WCAG 2.2 AA contrast for `#FFFFFF` on `#0055FF` and review this modal spec for keyboard and focus-state gaps."
- "Inspect `https://example.com/checkout` (or this pasted HTML) for missing ARIA labels, landmark roles, accessible form errors, and heading-level skips."
- "Review this responsive navigation drawer for touch-target sizes, `prefers-reduced-motion` support, focus trapping, and Escape-key dismissal."

### What It Produces
- **Handoff Verdict**: **Approved for Dev** or **Action Required Before Handoff**.
- **State, Token & Accessibility Audit**: Flags missing interactive states (`Default`, `Hover`, `Focus`, `Active`, `Disabled`, `Loading`, `Empty`, `Error`), raw hex/magic pixel values, missing ARIA tags/roles, keyboard-navigation traps, and touch-target or overflow issues.
- **Developer Handoff Manifest**: A signed-off summary with contrast results, ARIA/keyboard expectations, and reduced-motion notes.

### CLI Examples

The `handoff-qa` skill includes a zero-dependency Python WCAG contrast checker:

```bash
python3 scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"
```

## Related Guides

- [Live URL & Browser Inspection Setup Guide](./references/live-url-and-browser-setup.md) — Connect Playwright, Puppeteer, or Chrome DevTools MCP (or use the local DevTools `outerHTML` fallback) to audit live staging URLs and dynamic `aria-*` attributes.
