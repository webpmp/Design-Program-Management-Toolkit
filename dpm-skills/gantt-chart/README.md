![GANTT Chart](../../assets/cover-gantt-chart.png)

# `gantt-chart`

Generates interactive and presentation-ready Gantt charts with automated Critical Path Method (CPM) scheduling, zero-duration diamond milestones (`◆`), Finish-to-Start (`FS`) dependencies, `% Complete` progress bars, resource assignments, and a vertical current-date (`TODAY`) marker across Microsoft Office and Google Workspace formats.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r gantt-chart ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `gantt-chart` when you ask it to build a project schedule, roadmap timeline, or critical path readout. You can also invoke it directly (for example, `/gantt-chart` in supported clients).

### What to Provide

- **Target platform**: `excel` (`.xlsx`), `word` (`.docx`), `powerpoint` (`.pptx`), `sheets` (Google Sheets `.csv`), `docs` (Google Docs `.md` + `.svg`), `slides` (Google Slides `.pptx` + `.svg`), or `all`.
- **Timeline scale**: `days`, `weeks` *(default)*, `months`, or `quarters`.
- **Project tasks & milestones**: A JSON task list (such as `examples/design-system-rollout.json`), raw notes, or an existing `.xlsx`/Jira export normalized via `dpm-data-bridge`—or start with the built-in DesignOps starter schedule.

### Example Prompts

- *"Use `gantt-chart` to build a weekly Gantt chart for our Design System v2.0 rollout and export it to PowerPoint and Google Sheets."*
- *"Generate an Excel Gantt workbook with daily granularity from `examples/design-system-rollout.json` and highlight the Critical Path."*

### What It Produces

- **Vector Timeline Visual (`.svg`)**: High-resolution chart with phase/task rows, `% Complete` progress shading, `◆` diamond milestones, `FS` dependency connector lines, and a dashed red `TODAY` marker.
- **Microsoft Excel (`excel` -> `.xlsx`)**: Native OpenXML workbook with WBS hierarchy, resource owners, dependency IDs, `% Complete`, Critical Path flags, and a bucketed timeline grid.
- **Microsoft Word (`word` -> `.docx`)**: Native OpenXML executive schedule document with a structured schedule table and Critical Path summary.
- **Microsoft PowerPoint / Google Slides (`powerpoint` / `slides` -> `.pptx`)**: Native OpenXML `16:9` widescreen slide with vector task bars, progress overlays, `◆` milestone diamonds, and a vertical `TODAY` line.
- **Google Sheets (`sheets` -> `.csv`)**: Import-ready CSV pre-populated with live `=IF(...)` timeline bar formulas and `TODAY()` variance tracking.
- **Google Docs (`docs` -> `.md` + `.svg`)**: Rich Markdown schedule table paired with the vector `.svg` timeline.

## Testing Validation

The `gantt-chart` skill includes a zero-dependency Python generator:

```bash
python3 scripts/generate_gantt.py --platform powerpoint --scale weeks
python3 scripts/generate_gantt.py --platform excel --scale days --input examples/design-system-rollout.json --out-dir ./outputs
python3 scripts/generate_gantt.py --platform all --scale weeks --out-dir ./outputs
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=gantt-chart)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(gantt-chart)%3A%20) (requires a GitHub account)
