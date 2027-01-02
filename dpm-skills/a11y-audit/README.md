![A11y Audit](../../assets/cover-a11y-audit.png)

# `a11y-audit`

Automated **WCAG 2.2 accessibility auditor** for both **Figma file/frame URLs** and **live Web URLs** (or local `.html` files). Evaluates designs and pages against **Level A**, **Level AA**, or **Level AAA**, separating mandatory **ALERTS** (must fix to pass WCAG) from advisory **WARNINGS** (recommended UX and accessibility improvements).

## Usage

Once installed, your AI agent will automatically load `a11y-audit` when you ask it to audit a Figma design, live web URL, or HTML file for WCAG 2.2 accessibility compliance. You can also invoke it directly (for example, `/a11y-audit` in supported clients).

`scripts/audit_a11y.py` and `scripts/check_contrast.py` use only Python 3 standard library modules—no `pip install` required. For Figma URLs, set `export FIGMA_ACCESS_TOKEN="figd_..."` in your shell environment (or use a connected Figma MCP server).

### What to Provide
- **Audit Target:** Either a **Figma file/frame URL** (`https://www.figma.com/design/...` or `/file/...`), a **live Web URL** (`https://...`), a **local HTML file** (such as `examples/sample-page.html`), or **hex/token color pairs** for contrast checking.
- **WCAG 2.2 Conformance Level:** Specify **Level A**, **Level AA** *(standard default)*, or **Level AAA**.

### Example Prompts
- *"Run an a11y-audit on `https://example.com` at WCAG 2.2 Level AA, including a live URL ARIA tag audit."*
- *"Audit this Figma frame `https://www.figma.com/design/ABC123/Checkout?node-id=10-42` for WCAG Level AAA contrast and typography."*
- *"Check `dpm-skills/a11y-audit/examples/sample-page.html` for accessibility alerts and warnings."*
- *"Check WCAG 2.2 AA contrast for `#FFFFFF` on `#0055FF`."*

### What It Produces
Saves a structured Markdown audit report to `./outputs/a11y-audit-<source>-wcag-<level>-<date>.md` (and optional `--json` output) containing:
- **Summary Scorecard:** Target URL/file, WCAG 2.2 Level (`A` / `AA` / `AAA`), total **ALERTS** and **WARNINGS**, and overall readiness (`PASS` or `ACTION REQUIRED`).
- **ALERTS (`[ALERT]` — Must Fix):** Hard WCAG conformance failures at the chosen level (e.g., failing color contrast ratio, missing `<img alt>`, unlabeled `<input>`, missing `<html lang>`, broken `aria-labelledby` IDs, or `<10px` micro-text) with the WCAG Success Criterion, element/layer location, and required fix.
- **WARNINGS (`[WARNING]` — Recommended):** Non-blocking UX and accessibility improvements (e.g., body text `<14px–16px`, skipped heading levels, missing `<main>` landmark, generic `"Click here"` link text, or colors passing AA that fall short of AAA).

### CLI Examples

```bash
# Audit a local HTML fixture at WCAG 2.2 Level AA
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web dpm-skills/a11y-audit/examples/sample-page.html --level AA --out-dir ./outputs

# Audit a live web page at WCAG 2.2 Level AAA
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web https://example.com --level AAA --out-dir ./outputs

# Audit a Figma frame at WCAG 2.2 Level AA
FIGMA_ACCESS_TOKEN="figd_..." python3 dpm-skills/a11y-audit/scripts/audit_a11y.py figma "https://www.figma.com/design/KEY/Name?node-id=1-2" --level AA --out-dir ./outputs

# Check a single foreground/background color contrast pair
python3 dpm-skills/a11y-audit/scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"
```

## Related Guides

- [Live URL & Browser Inspection Setup Guide](./references/live-url-and-browser-setup.md) — Connect Playwright, Puppeteer, or Chrome DevTools MCP (or use the local DevTools `outerHTML` fallback) to audit live staging URLs and dynamic `aria-*` attributes.
- [Figma & Web Setup Guide](./references/figma-and-web-setup.md) — Configure `FIGMA_ACCESS_TOKEN` or Figma MCP for design file audits.
- [WCAG 2.2 Thresholds Reference](./references/wcag-22-thresholds.md) — Exact contrast ratios, font size thresholds, and conformance rules.

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=a11y-audit)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(a11y-audit)%3A%20) (requires a GitHub account)
