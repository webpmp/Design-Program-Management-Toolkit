---
name: handoff-qa
description: >-
  Audits Figma files, UI specifications, and handoff deliverables for developer-readiness and file hygiene before engineering handoff. Verifies consistent layer and frame naming, Auto Layout and responsive constraints, detached components and hidden layers, design tokens/Variables vs. raw values, UI states and edge cases, redlines and dev annotations, and exportable asset readiness. Generates a signed-off developer handoff manifest. Use when a DPM, designer, or engineer prepares Figma specs for handoff or conducts a pre-dev QA check. (For WCAG 2.2 accessibility, color contrast, and ARIA auditing, use a11y-audit.)

license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.2"
---

# Figma Developer-Readiness & Handoff QA Auditor

Eliminate late-sprint engineering escalations and visual QA defects by auditing Figma files and UI specifications for file hygiene, Auto Layout & responsive constraints, semantic design tokens/Variables, complete UI states, redlines/dev annotations, and exportable asset readiness prior to developer handoff.

> **Accessibility Note:** WCAG 2.2 compliance, color contrast, and live URL ARIA tag auditing are handled by the dedicated [`a11y-audit`](../a11y-audit/SKILL.md) skill.

## Workflow

1. **Load Handoff & Design Token Standards**
   Read `references/design-token-rules.md` to retrieve mandatory verification criteria for design tokens/Variables, spacing scales, and interactive state coverage. If the user needs help connecting Figma, refer to `references/figma-setup.md`.

2. **Audit Figma File Hygiene & Structure**
   Inspect the Figma file/frames (via Figma MCP or pasted spec/layer details) for:
   - **Layer & Frame Naming:** Flag generic names (`Frame 124`, `Group 42`, `Rectangle 8`, `Vector`) and verify semantic, developer-friendly naming conventions.
   - **Auto Layout & Responsive Constraints:** Confirm frames use Auto Layout with explicit gap, padding, and resizing (`Hug`, `Fill`, `Fixed`) rather than absolute positioning; verify responsive constraints (`Left & Right`, `Scale`, `Center`) across breakpoints.
   - **Detached Components & Hidden Layers:** Flag detached library instances that break token/component parity and hidden layers (`opacity: 0` or visibility off) that should be removed or explicitly documented.

3. **Audit Design Tokens, UI States & Edge Cases**
   Inspect component definitions, Figma Variables, or CSS/React handoff snippets:
   - **Design Tokens / Variables vs. Raw Values:** Flag raw hex codes, magic pixel spacing (`13px`, `17px`), or arbitrary z-index values where semantic design tokens/Variables should be bound.
   - **UI States & Edge Cases:** Verify explicit designs/specs exist for `Default`, `Hover`, `Focus`, `Active`, `Disabled`, `Loading`, `Empty`, and `Error` states, plus text truncation/overflow behavior and minimum/maximum content bounds.

4. **Audit Redlines, Dev Annotations & Exportable Assets**
   - **Redlines & Dev Annotations:** Confirm interaction notes, animation/transition timings, z-index/layering rules, and edge-case behaviors are annotated for engineering.
   - **Exportable Asset Readiness:** Verify icons, illustrations, and media have clean vector paths, flattened/outlined strokes where needed, and proper export settings (`SVG`, `PNG @2x/@3x`, `WebP`) without rasterized text.

5. **Generate Developer Handoff Manifest**
   Populate `assets/handoff-manifest-template.md` with:
   - Overall handoff verdict (**Approved for Dev** vs. **Action Required Before Handoff**).
   - File hygiene & token/Variable compliance summary.
   - Categorized findings (Blockers vs. Enhancements) covering layer naming, Auto Layout/constraints, detached components, UI states, redlines, and exportable assets.
   - Explicit engineering notes on edge cases and responsive behavior.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute any `scripts/*.py` commands silently behind the scenes on the user's behalf.
- **No Silent Assumptions:** If an interactive component (e.g., modal, dropdown, form input) lacks an `Error` or `Focus` state in the specs, mark it as a **Blocker**—never assume engineering will invent the fallback.
- **Flag Unapproved Token Overrides:** If a designer uses a one-off color or spacing value outside the system scale, require an explicit note explaining why a new token or override is justified.
- **Route Accessibility Checks to `a11y-audit`:** Do not perform WCAG 2.2, color contrast, or ARIA audits inside `handoff-qa`; direct users to `a11y-audit` for accessibility compliance.
