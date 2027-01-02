![Intake Triage](../../assets/cover-intake-triage.png)

# `intake-triage`

Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r intake-triage ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `intake-triage` when you ask it to triage a new design request, size an intake ticket, or check team capacity. You can also invoke it directly (for example, `/intake-triage` in supported clients).

### What to Provide

- **Incoming request**: Paste a Jira/Linear ticket, Slack request, or brief (ideally with problem statement, OKR alignment, target timeline, and product owner).
- **Team capacity (optional)**: Point the agent to a JSON roster/allocation file (such as `examples/roster-sprint-24.json`).

### Example Prompts

- *"Triage this incoming design request against our Q4 OKRs and `examples/roster-sprint-24.json`."*
- *"Size this Slack request and draft a constructive pushback response if we don't have sprint capacity."*

### What It Produces

- **Upstream Readiness Check**: Flags missing requirements (problem statement, OKR tie-in, timeline, or owner) and drafts clarifying questions if needed.
- **T-Shirt Size & Capacity Check**: Assigns `XS`–`XL` complexity and checks available sprint hours.
- **Triage Recommendation**: Issues an **Accept**, **Backlog / Future Sprint**, **Needs Clarification**, or **Decline / Defer** decision with trade-off rationale.

## Testing Capacity Calculator

The `intake-triage` skill includes a zero-dependency Python sprint capacity calculator:

```bash
python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size M
python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size L --json
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=intake-triage)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(intake-triage)%3A%20) (requires a GitHub account)
