# `handoff-qa`

![Status: Untested](https://img.shields.io/badge/status-untested-yellow)

Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r handoff-qa ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `handoff-qa` when you ask it to audit specs for engineering handoff or run a pre-dev QA check. You can also invoke it directly (for example, `/handoff-qa` in supported clients).

### What to Provide

- **UI specs or code**: Paste Figma handoff notes, component definitions, or CSS/React snippets.
- **Colors or tokens (optional)**: Provide foreground/background hex pairs or a JSON token palette to run automated WCAG contrast checks.

### Example Prompts

- *"Audit these Figma handoff notes and React component props for missing states and token compliance before we hand off to engineering."*
- *"Check WCAG 2.2 AA contrast for `#FFFFFF` on `#0055FF` and review this modal spec for keyboard and focus-state gaps."*

### What It Produces

- **Handoff Verdict**: **Approved for Dev** or **Action Required Before Handoff**.
- **State & Token Audit**: Flags missing interactive states (`Default`, `Hover`, `Focus`, `Active`, `Disabled`, `Loading`, `Empty`, `Error`), raw hex/magic pixel values, and touch-target or overflow issues.
- **Developer Handoff Manifest**: A signed-off summary with contrast results, ARIA/keyboard expectations, and reduced-motion notes.

## Testing Contrast Checker

The `handoff-qa` skill includes a zero-dependency Python WCAG contrast checker:

```bash
python3 scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"
```
