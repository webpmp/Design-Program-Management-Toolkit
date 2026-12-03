# Gantt Chart (`gantt-chart`)

![Status: Untested](https://img.shields.io/badge/Status-Untested-yellow)

Generates interactive and presentation-ready Gantt charts with automated Critical Path Method (CPM) scheduling, zero-duration diamond milestones (`◆`), Finish-to-Start (`FS`) dependencies, `% Complete` progress bars, resource assignments, and a vertical current-date (`TODAY`) marker across Microsoft Office and Google Workspace formats.

## Platform Selection Matrix

| Target Platform | Flag (`--platform`) | Native Output Generated |
| :--- | :--- | :--- |
| **Excel** | `excel` | Native OpenXML `.xlsx` workbook with timeline grid, progress `%`, resource tags, Critical Path flags, and `◆` milestone markers. |
| **Google Sheets** | `sheets` | Import-ready `.csv` pre-populated with live `=IF(...)` timeline bar formulas and `TODAY()` variance tracking. |
| **PowerPoint** | `powerpoint` | Native OpenXML `.pptx` widescreen (`16:9`) slide with vector task bars, progress fill, `◆` diamond milestones, and red vertical `TODAY` line. |
| **Google Slides** | `slides` | Google Slides-ready `.pptx` + vector `.svg` visual timeline. |
| **Word** | `word` | Native OpenXML `.docx` project schedule document with structured table and Critical Path summary. |
| **Google Docs** | `docs` | Rich Markdown schedule table + vector `.svg` chart ready to paste or push via Google Workspace MCP. |
| **All Platforms** | `all` | Generates all 6 platform outputs plus the vector `.svg` timeline. |

## CLI Usage

```bash
# Generate a PowerPoint Gantt deck using the built-in DesignOps starter schedule
python3 scripts/generate_gantt.py --platform powerpoint --scale weeks

# Generate an Excel workbook with daily granularity from a custom JSON file
python3 scripts/generate_gantt.py --platform excel --scale days --input examples/design-system-rollout.json --out-dir ./outputs

# Generate all 6 platform outputs at once
python3 scripts/generate_gantt.py --platform all --scale weeks --out-dir ./outputs
```

## Agent Usage

Ask your AI coding assistant:
> "Use `gantt-chart` to build a weekly Gantt chart for our Design System v2.0 rollout and export it to PowerPoint and Google Sheets."
