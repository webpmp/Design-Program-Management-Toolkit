---
name: handoff-qa
description: >-
  Audits UI specifications, Figma handoff notes, front-end component code, and live URLs/DOM snapshots for design token compliance, interactive UI states, ARIA semantics, keyboard navigation, and WCAG 2.2 AA accessibility. Calculates color contrast ratios across UI states and token pairings and generates a signed-off handoff manifest. Use when a DPM, designer, engineer, or QA reviewer prepares specs for handoff, conducts a pre-dev QA check, or audits built UI components and live pages.

license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.1"
---

# UI Handoff & Accessibility Auditor

Eliminate late-sprint engineering escalations and visual QA defects by auditing design deliverables, component code, and live pages for complete UI states, semantic token usage, ARIA/keyboard accessibility, and WCAG 2.2 AA compliance prior to developer handoff.

## Workflow

1. **Load Handoff & Accessibility Standards**
   Read `references/wcag-aa-checklist.md` and `references/design-token-rules.md` to retrieve mandatory verification criteria for interactive states, tokens, and accessibility. If the user provides a live URL or asks about browser inspection setup, also read `references/live-url-and-browser-setup.md`.

2. **Run Color Contrast Verification (If Hex/Token Pairs Provided)**
   If the user provides foreground/background hex colors or a JSON token palette, run:
   `python3 scripts/check_contrast.py <path-to-pairs.json> --json`
   (Or run a single-pair check via `python3 scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"`.)
   Flag any pair failing **4.5:1** for normal text or **3.0:1** for large text/UI components as a **Handoff Blocker**.

3. **Audit UI States & Token Hygiene**
   Inspect any pasted Figma spec notes, component definitions, or CSS/React snippets:
   - **State Completeness:** Verify explicit designs/specs exist for `Default`, `Hover`, `Focus`, `Active`, `Disabled`, `Loading`, `Empty`, and `Error` states.
   - **Token Usage:** Flag raw hex codes, magic pixel spacing (`13px`, `17px`), or arbitrary z-index values where semantic design tokens should be used.
   - **Responsive & Edge Cases:** Verify text truncation/overflow behavior, minimum touch targets (24×24px WCAG 2.2 AA / 44×44px mobile), and `prefers-reduced-motion` fallbacks.

4. **Audit ARIA, Semantics & Keyboard Accessibility (Specs, Code, or Live URL)**
   When provided with HTML/JSX, React components, pasted rendered `outerHTML`, or a live URL (via a browser MCP server such as Playwright/Puppeteer):
   - **Accessible Names & Labels:** Verify buttons, icon-only controls, links, and form inputs have clear accessible names (`<label>`, `aria-label`, or `aria-labelledby`).
   - **Semantic HTML & Roles:** Confirm native elements (`<nav>`, `<main>`, `<header>`, `<button>`, `<a>`) are used before falling back to `role="..."`. Flag misused or redundant ARIA roles and skipped heading levels.
   - **Dynamic Widget States:** Check modals, tabs, accordions, dropdowns, and toggles for matching state and relationship attributes (`aria-expanded`, `aria-selected`, `aria-checked`, `aria-controls`, `aria-hidden`).
   - **Errors & Live Regions:** Confirm inline form validation uses `aria-invalid` / `aria-describedby` and async status updates use `aria-live` (`polite` or `assertive`) where appropriate.
   - **Keyboard & Focus Flow:** Verify logical tab order, visible focus indicators, focus trapping inside modals/drawers, and `Escape`-key dismissal.
   - **Static vs. Live Caveat:** If a URL was fetched as static HTML (no JavaScript execution), explicitly note that dynamically injected `aria-*` attributes could not be verified and point to `references/live-url-and-browser-setup.md` for Playwright/Puppeteer MCP or the DevTools `outerHTML` fallback.

5. **Generate Developer Handoff Manifest**
   Populate `assets/handoff-manifest-template.md` with:
   - Overall handoff verdict (**Approved for Dev** vs. **Action Required Before Handoff**).
   - Verified token & contrast table.
   - Categorized findings (Blockers vs. Enhancements) covering UI states, token hygiene, ARIA/semantics, and keyboard flow.
   - Explicit engineering notes on edge cases, motion/reduced-motion fallbacks, and ARIA/keyboard expectations.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.
- **No Silent Assumptions:** If an interactive component (e.g., modal, dropdown, form input) lacks an `Error` or `Focus` state in the specs, mark it as a **Blocker**—never assume engineering will invent the fallback.
- **Flag Unapproved Token Overrides:** If a designer uses a one-off color or spacing value outside the system scale, require an explicit note explaining why a new token or override is justified.
- **Distinguish AA vs. AAA:** Enforce **WCAG 2.2 Level AA** as the mandatory release gate; note Level AAA failures only as optional enhancements.
- **Verify Live vs. Static Scope:** Never claim a JS-rendered page is "ARIA clean" if it was only inspected via static HTML fetch without browser execution.
