![Five Whys](../../assets/cover-five-whys.png)

# `five-whys`

Facilitates blameless 5 Whys root cause analysis for Design Program Managers and product teams, generates collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, Markdown), and outputs platform-native follow-up summaries (Confluence Storage Format XHTML, Slack `mrkdwn`, and Email).

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r five-whys ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `five-whys` when you ask it to facilitate a 5 Whys root cause analysis, investigate recurring delays or missed handoffs, or generate a 5 Whys worksheet. You can also invoke it directly (for example, `/five-whys` in supported clients).

### What to Provide
- A clear problem statement describing the recurring issue, delay, missed handoff, or bottleneck you want to investigate.
- Relevant context such as recent project timelines, symptoms, affected teams, or raw session notes (rough details are fine—the analysis will stay blameless and flag any gaps).

### Example Prompts
- "Facilitate a 5 Whys analysis on why our design handoffs are consistently slipping by 3+ days."
- "Generate a Miro and Google Sheets 5 Whys worksheet for our Q3 design critique bottlenecks."
- "Summarize our 5 Whys session into Confluence XHTML and Slack mrkdwn follow-ups."

### What It Produces
- A structured, blameless 5 Whys causal chain leading to actionable countermeasures and collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, or Markdown).
- Platform-native follow-up summaries formatted for Confluence Storage Format XHTML, Slack `mrkdwn`, or email.

### CLI Examples

```bash
# Generate 5 Whys worksheets across all supported platforms
python3 scripts/generate_5whys.py create --topic "Missed Design Deadlines" --platform all --out-dir ./5whys-outputs
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=five-whys)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(five-whys)%3A%20) (requires a GitHub account)
