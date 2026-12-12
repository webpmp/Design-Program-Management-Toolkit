![A11y Audit](../../assets/cover-a11y-audit.png)

# `a11y-audit`

Automated **WCAG 2.2 accessibility auditor** for both **Figma file/frame URLs** and **live Web URLs** (or local `.html` files). Evaluates designs and pages against **Level A**, **Level AA**, or **Level AAA**, separating mandatory **ALERTS** (must fix to pass WCAG) from advisory **WARNINGS** (recommended UX and accessibility improvements).

## Setup

### Web Audits (No Setup Required)
`scripts/audit_a11y.py` uses only Python 3 standard library modules (`urllib.request`, `html.parser`, `json`, `re`, `pathlib`)—no `pip install` required.

### Figma Audits
Set your Figma Personal Access Token in your shell environment (never commit tokens to the repository):

```bash
export FIGMA_ACCESS_TOKEN="figd_..."
```

Alternatively, if you are using an Agent Skills client with a **Figma MCP server** connected, the agent can inspect Figma frames and styles directly. See `references/figma-and-web-setup.md` for full setup details.

## Usage

### What to Provide
- **Audit Target:** Either a **Figma file/frame URL** (`https://www.figma.com/design/...` or `/file/...`), a **live Web URL** (`https://...`), or a **local HTML file** (such as `examples/sample-page.html`).
- **WCAG 2.2 Conformance Level:** Specify **Level A**, **Level AA** *(standard default)*, or **Level AAA**.

### Example Prompts
- *"Run an a11y-audit on `https://example.com` at WCAG 2.2 Level AA."*
- *"Audit this Figma frame `https://www.figma.com/design/ABC123/Checkout?node-id=10-42` for WCAG Level AAA contrast and typography."*
- *"Check `dpm-skills/a11y-audit/examples/sample-page.html` for accessibility alerts and warnings."*

### What It Produces
Saves a structured Markdown audit report to `./outputs/a11y-audit-<source>-wcag-<level>-<date>.md` (and optional `--json` output) containing:
- **Summary Scorecard:** Target URL/file, WCAG 2.2 Level (`A` / `AA` / `AAA`), total **ALERTS** and **WARNINGS**, and overall readiness (`PASS` or `ACTION REQUIRED`).
- **ALERTS (`[ALERT]` — Must Fix):** Hard WCAG conformance failures at the chosen level (e.g., failing color contrast ratio, missing `<img alt>`, unlabeled `<input>`, missing `<html lang>`, broken `aria-labelledby` IDs, or `<10px` micro-text) with the WCAG Success Criterion, element/layer location, and required fix.
- **WARNINGS (`[WARNING]` — Recommended):** Non-blocking UX and accessibility improvements (e.g., body text `<14px–16px`, skipped heading levels, missing `<main>` landmark, generic `"Click here"` link text, or colors passing AA that fall short of AAA).

### CLI Usage

```bash
# Audit a local HTML fixture at WCAG 2.2 Level AA
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web dpm-skills/a11y-audit/examples/sample-page.html --level AA --out-dir ./outputs

# Audit a live web page at WCAG 2.2 Level AAA
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web https://example.com --level AAA --out-dir ./outputs

# Audit a Figma frame at WCAG 2.2 Level AA
FIGMA_ACCESS_TOKEN="figd_..." python3 dpm-skills/a11y-audit/scripts/audit_a11y.py figma "https://www.figma.com/design/KEY/Name?node-id=1-2" --level AA --out-dir ./outputs
```
