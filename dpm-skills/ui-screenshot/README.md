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

### Viewport & Orientation Options

Use `--orientation=<value>` to capture a single preset, all three presets, or any comma-separated combination:

| Option | Viewport | Use Case |
| :--- | :--- | :--- |
| `landscape` | `1440x900` | Default desktop documentation view |
| `portrait` | `1200x1600` | Tall vertical dashboards, tables, and feeds |
| `mobile` | `390x844` | Standard mobile layout and responsive QA |
| `all` | All 3 presets | Captures `landscape`, `portrait`, and `mobile` in one run |
| Comma-separated (e.g., `landscape,portrait`) | Custom mix | Captures any subset (e.g., `landscape,portrait`, `landscape,mobile`, `portrait,mobile`) |

```bash
# Capture a single screen in desktop landscape (default)
npm run screenshots -- --screen=dashboard

# Capture mobile only (390x844)
npm run screenshots -- --screen=dashboard --orientation=mobile

# Capture any custom combination
npm run screenshots -- --screen=dashboard --orientation=landscape,portrait
npm run screenshots -- --screen=dashboard --orientation=landscape,mobile

# Capture all three viewports (landscape, portrait, and mobile)
npm run screenshots -- --screen=dashboard --orientation=all

# List valid screen IDs
npm run screenshots -- --help
```

When capturing multiple orientations (`all` or a comma-separated list), output filenames include the orientation suffix (for example, `dashboard-landscape.png`, `dashboard-portrait.png`, `dashboard-mobile.png`) so captures do not overwrite each other.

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

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=ui-screenshot)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(ui-screenshot)%3A%20) (requires a GitHub account)
