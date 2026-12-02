# `program-status-rollup`

![Status: Untested](https://img.shields.io/badge/status-untested-yellow)

Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r program-status-rollup ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `program-status-rollup` when you ask it to summarize sprint health, prepare a weekly program update, or generate a leadership readout. You can also invoke it directly (for example, `/program-status-rollup` in supported clients).

### What to Provide

- **Sprint data (optional)**: A CSV export from Jira, Linear, or Asana.
- **Qualitative updates**: Paste Slack threads, meeting notes, or Figma comment summaries.

### Example Prompts

- *"Generate a weekly RAG status report from this Jira CSV export as of 2026-12-02 and these Slack notes."*
- *"Synthesize these sprint updates into an executive readout highlighting blockers and upcoming handoffs."*

### What It Produces

- **Executive TL;DR**: A 2-sentence summary justifying the overall **GREEN**, **AMBER**, or **RED** status.
- **Blockers & Risks**: Named DRIs, target resolution dates, and path-to-green mitigation plans.
- **Wins & Upcoming Handoffs**: Completed milestones and design-to-engineering handoffs scheduled for the next 7–14 days.

## Testing Sprint Velocity Parser

The `program-status-rollup` skill includes a zero-dependency Python sprint velocity parser:

```bash
python3 scripts/parse_sprint_velocity.py <path-to-tasks.csv> --as-of YYYY-MM-DD --json
```
