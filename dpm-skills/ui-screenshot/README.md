![UI Screenshot](../../assets/cover-ui-screenshot.png)

# `ui-screenshot`

Automatically captures screenshots of websites and web applications, waits until pages have finished loading, and checks that the screenshots look correct. Supports capturing individual pages or entire applications in landscape or portrait format.

## When to Use

* Automating documentation, release-note, or design-review screenshot suites.
* Capturing consistent `landscape` (`1440x900`) and `portrait` (`1200x1600`) viewports across routes and interactive UI states.
* Replacing flaky `sleep()`-based Playwright/Puppeteer scripts with content-aware readiness checks.
* Auditing generated PNGs for valid headers, dimensions, and visual regressions.

## Just Ask in Chat

* *"Capture landscape and portrait screenshots of our app's key screens and check them for visual issues."*
* *"Capture landscape and portrait screenshots of the dashboard and settings modal, then visually QA them."*
* *"Audit the screenshots in `docs/images/` against `manifest.json` and report any dimension or size issues."*

## CLI Usage

### Runner Example (Node / TypeScript)

```bash
# Capture all screens in default landscape (1440x900)
npm run screenshots

# Regenerate a single screen in portrait (1200x1600)
npm run screenshots -- --screen=dashboard --orientation=portrait

# Capture both landscape and portrait in parallel
npm run screenshots -- --orientation=both

# List valid screen IDs
npm run screenshots -- --help
```

### Zero-Dependency Python Audit Helper

```bash
python3 scripts/audit_screenshots.py \
  --manifest assets/sample-manifest.json \
  --dir assets/sample-screenshots \
  --format markdown
```

## Inputs & Outputs

| Artifact | Purpose |
| :--- | :--- |
| `examples/screenshot-config.example.ts` | Framework-agnostic Playwright runner template with CLI parsing, pre-flight check, readiness predicates, and atomic PNG writes. |
| `scripts/audit_screenshots.py` | Zero-dependency Python CLI that validates PNG magic bytes, minimum file size, and `IHDR` pixel dimensions against a manifest. |
| `references/readiness-strategies.md` | Patterns for async APIs, streaming text, Web Animations, charts/canvases, and iframes. |
| `references/playwright-patterns.md` | Reusable TypeScript helpers (`waitForFontsAndImages`, `waitForNoSpinners`, `waitForModuleContentReady`, `isValidPng`, `parseArgs`). |
| `references/visual-qa-checklist.md` | Concrete visual inspection rubric for `landscape` and `portrait` captures. |
