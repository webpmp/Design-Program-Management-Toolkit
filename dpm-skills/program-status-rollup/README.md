![Program Status Rollup](../../assets/cover-program-status-rollup.png)

# `program-status-rollup`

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

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=program-status-rollup)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(program-status-rollup)%3A%20) (requires a GitHub account)
