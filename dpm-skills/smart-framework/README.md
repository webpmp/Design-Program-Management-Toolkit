![DPM SMART Framework](../../assets/cover-smart-framework.png)

# `smart-framework`

Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives (**S**pecific, **M**easurable, **A**chievable, **R**elevant, **T**ime-bound) complete with Baseline, Desired Outcome, and Success Measurement KPIs.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r smart-framework ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `smart-framework` when you ask it to draft, refine, or validate SMART objectives, quarterly goals, or OKR-ready program plans. You can also invoke it directly (for example, `/smart-framework` in supported clients).

### What to Provide
- Rough program ideas, quarterly initiatives, problem statements, or 5 Whys countermeasures you want to turn into clear objectives.
- Available context such as current baseline metrics, target outcomes, constraints, stakeholders, or target deadlines (rough estimates are fine—gaps will be flagged).

### Example Prompts
- "Turn these three rough Q1 DesignOps initiatives into SMART objectives with baseline metrics, desired outcomes, and KPIs."
- "Review this drafted goal for reducing design review delays, validate it against SMART criteria, and tighten any vague measures or timelines."

### What It Produces
- Structured SMART objectives broken down by **Specific**, **Measurable**, **Achievable**, **Relevant**, and **Time-bound**, complete with Baseline, Desired Outcome, and Success Measurement KPIs.
- Planning-ready outputs including a quarterly SMART CSV/Markdown tracker and optional platform-native follow-up summaries for Confluence, Slack, or email.

### CLI Examples

```bash
# Validate a drafted SMART goal
python3 scripts/validate_smart.py examples/reduce-design-review-delays.md

# Generate a quarterly SMART planning CSV and Markdown tracker
python3 scripts/generate_smart_plan.py create --program "DesignOps Q1" --quarter "Q1 2027"

# Save a platform-native follow-up summary (confluence, slack, or email)
python3 scripts/generate_smart_plan.py save-summary --program "DesignOps Q1" --channel slack < summary.txt
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=smart-framework)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(smart-framework)%3A%20) (requires a GitHub account)
