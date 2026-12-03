# Platform Output Guide

## Microsoft Office (`.xlsx`, `.docx`, `.pptx`)
- **Excel (`excel`)**: Produces a native OpenXML `.xlsx` workbook with inline strings, WBS hierarchy, resource owners, dependency IDs, `% Complete`, Critical Path flags, and a bucketed timeline grid (`█` for critical tasks, `▓` for standard tasks, `◆` for milestones).
- **Word (`word`)**: Produces a native OpenXML `.docx` document containing the project title, `TODAY` reference date, Critical Path sequence summary, and a structured schedule table.
- **PowerPoint (`powerpoint`)**: Produces a `16:9` widescreen `.pptx` slide with vector rectangles for task bars, filled progress overlays, `◆` diamond shapes for milestones, and a vertical red `TODAY` marker.

## Google Workspace (`sheets`, `docs`, `slides`)
- **Google Sheets (`sheets`)**: Produces a `.csv` file with live `=IF(AND(...))` timeline bar formulas and `=IF(...)` variance checks against the `TODAY` cell (`$B$2`). Import via **File > Import** in Google Sheets.
- **Google Docs (`docs`)**: Produces a Markdown schedule table paired with a high-resolution `.svg` visual timeline.
- **Google Slides (`slides`)**: Produces a Google Slides-compatible `.pptx` deck plus the vector `.svg` timeline.
