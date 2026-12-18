---
name: ui-screenshot
description: >-
  Builds, runs, and visually verifies automated browser screenshot suites for any web application. Supports selective screen capture (--screen=<ID>) and flexible viewport options (--orientation=<landscape|portrait|mobile|all>, or any comma-separated combination like landscape,portrait or landscape,mobile). Enforces content-aware readiness predicates, atomic PNG writes, and mandatory visual QA inspection across desktop and mobile layouts. Use when asked to automate UI screenshots, capture landscape, portrait, or mobile viewports, write Playwright screenshot scripts, or generate documentation and visual QA screenshots.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# UI Screenshot Automation & Visual QA

Build, run, and visually verify automated browser screenshot suites for any web application without altering production app behavior.

## Workflow

1. **Initial Assessment**
   Before writing or running any screenshot automation:
   * **Framework & Dev Server:** Identify the app's framework, dev server command, and base URL/port (e.g., `http://localhost:3000`, `http://localhost:5173`).
   * **Existing Browser Tooling:** Check `package.json` and the repo for existing Playwright or Puppeteer dependencies and scripts. Prefer the existing setup before suggesting new installs.
   * **Target Routes & UI States:** List the screens/routes and interactive states (modals, drawers, tabs, populated forms) to capture, assigning each a stable `screen` ID.
   * **Viewport & Orientation Needs:** Determine whether `landscape` (default `1440x900`), `portrait` (default `1200x1600`), `mobile` (default `390x844`), `all`, or custom per-screen dimensions are required.
   * **Async Loading Indicators:** Identify spinners (`.animate-spin`, `[aria-busy="true"]`), skeleton loaders (`.animate-pulse`, `[data-skeleton]`), streaming responses, charts/canvases, or CSS/Web Animations that must settle before capture.

2. **Automation Script Architecture**
   Scaffold or update a configurable screenshot runner (see `examples/screenshot-config.example.ts` and `references/playwright-patterns.md`):
   * **CLI Flags:** Support `--screen=<ID>` (selective single-screen regeneration), `--orientation=<landscape|portrait|mobile|all>` or a comma-separated list such as `landscape,mobile` (default `landscape`; `all` captures `landscape`, `portrait`, and `mobile` in parallel, and multi-orientation runs include the orientation suffix such as `<name>-landscape.png`, `<name>-portrait.png`, `<name>-mobile.png`), and `--help` (prints valid screen IDs and exits `0`).
   * **Pre-Flight Server Check:** Run `fetch(baseUrl)` before launching the browser. If unreachable, fail fast with a clear, actionable error telling the user how to start the dev server.
   * **Atomic File Writes & PNG Validation:** Verify PNG magic-byte signature (`89 50 4E 47 0D 0A 1A 0A`) and minimum byte size (`> 1024` bytes). Write to `<filename>.tmp` first and rename atomically so failed runs never corrupt existing screenshots.
   * **Non-Zero Exit Code:** Exit with a non-zero code if any screen fails readiness, PNG validation, or capture.

3. **Content-Aware Readiness (Core Requirement)**
   Never rely on arbitrary fixed sleeps (`waitForTimeout`) as the primary wait mechanism. Read `references/readiness-strategies.md` for full patterns:
   * **Zero Spinners & Skeletons:** Wait for loading spinners (`.animate-spin`, `[aria-busy="true"]`) and skeleton loaders (`.animate-pulse`, `[data-skeleton]`) to reach zero count.
   * **Screen-Specific Predicates:** Use `waitForModuleContentReady` to verify meaningful DOM/text content has rendered (e.g., table rows > 0, streaming output stabilized, chart/canvas mounted).
   * **Fonts, Images & Animations:** Wait for `document.fonts.ready`, visible `<img>` elements (`complete && naturalWidth > 0` + `img.decode()`), and running Web Animations (`element.getAnimations()`) to finish.
   * **Explicit Timeouts & Errors:** Enforce explicit timeouts and throw descriptive errors naming the failing screen ID and unmet condition—never capture a half-loaded screen silently.

4. **Capture & Selective Regeneration**
   * Support full-suite runs (`npm run screenshots`) and single-screen re-runs (`npm run screenshots -- --screen=<ID> --orientation=portrait`).
   * Keep all automation external to production app code; never add screenshot-only branches or flags to application components.

5. **Mandatory Visual QA Inspection & Audit**
   Do not trust exit code `0` alone.
   * Run the zero-dependency Python audit helper to verify file existence, PNG headers, minimum size, and `IHDR` pixel dimensions:
     `python3 scripts/audit_screenshots.py --manifest <manifest.json> --dir <output-dir> --format markdown`
   * Inspect the generated PNG files directly against `references/visual-qa-checklist.md`:
     * No lingering skeletons, spinners, or loading placeholders.
     * No missing, empty, or truncated API/async data.
     * No clipped, overlapping, or horizontally overflowing layouts in `landscape`, `portrait`, or `mobile` (`390x844`).
     * On `mobile`: no touch-target clipping, collapsed nav/hamburger menus work cleanly, and no safe-area or sticky-footer overlap.
     * No broken images, fallback system fonts, or mid-transition animation frames.

6. **Reporting**
   Present a concise summary containing:
   * **Screens Captured:** List of screen IDs, orientations, and viewport dimensions.
   * **Readiness Predicates:** Summary of DOM/content checks applied per screen.
   * **Visual QA Findings:** Any layout, data, or rendering issues spotted (and fixed).
   * **Files Created/Modified:** Paths to runner scripts, configs, and generated PNGs.
   * **Validation Status:** Output of `scripts/audit_screenshots.py` and runner exit status.
