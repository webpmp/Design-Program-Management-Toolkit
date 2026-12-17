---
name: handoff-qa
description: >-
  Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. Calculates color contrast ratios across UI states and token pairings. Generates a signed-off developer handoff manifest. Use when a DPM or designer prepares final specs for engineering handoff or conducts a pre-dev QA check.
license: Apache-2.0
metadata:
  author: design-ops
  version: "1.0"
---

# Design-to-Engineering Handoff & Accessibility Auditor

Eliminate late-sprint engineering escalations and visual QA defects by auditing design deliverables for complete UI states, semantic token usage, and WCAG AA accessibility prior to developer handoff.

## Workflow

1. **Load Handoff & Accessibility Standards**
   Read both `references/wcag-aa-checklist.md` and `references/design-token-rules.md` to retrieve mandatory verification criteria for interactive states, tokens, and accessibility.

2. **Run Color Contrast Verification (If Hex/Token Pairs Provided)**
   If the user provides foreground/background hex colors or a JSON token palette, run:
   `python3 scripts/check_contrast.py <path-to-pairs.json> --json`
   (Or run a single-pair check via `python3 scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"`.)
   Flag any pair failing **4.5:1** for normal text or **3.0:1** for large text/UI components as a **Handoff Blocker**.

3. **Audit UI States & Token Hygiene**
   Inspect any pasted Figma spec notes, component definitions, or CSS/React snippets:
   - **State Completeness:** Verify explicit designs/specs exist for `Default`, `Hover`, `Focus`, `Active`, `Disabled`, `Loading`, `Empty`, and `Error` states.
   - **Token Usage:** Flag raw hex codes, magic pixel spacing (`13px`, `17px`), or arbitrary z-index values where semantic design tokens should be used.
   - **Responsive & Edge Cases:** Verify text truncation/overflow behavior, minimum touch targets (24×24px WCAG 2.2 AA / 44×44px mobile), and keyboard tab order.

4. **Generate Developer Handoff Manifest**
   Populate `assets/handoff-manifest-template.md` with:
   - Overall handoff verdict (**Approved for Dev** vs. **Action Required Before Handoff**).
   - Verified token & contrast table.
   - Explicit engineering notes on edge cases, motion/reduced-motion fallbacks, and ARIA/keyboard expectations.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **No Silent Assumptions:** If an interactive component (e.g., modal, dropdown, form input) lacks an `Error` or `Focus` state in the specs, mark it as a **Blocker**—never assume engineering will invent the fallback.
- **Flag Unapproved Token Overrides:** If a designer uses a one-off color or spacing value outside the system scale, require an explicit note explaining why a new token or override is justified.
- **Distinguish AA vs. AAA:** Enforce **WCAG 2.2 Level AA** as the mandatory release gate; note Level AAA failures only as optional enhancements.
