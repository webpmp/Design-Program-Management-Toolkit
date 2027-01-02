![Critique Prep](../../assets/cover-critique-prep.png)

# `critique-prep`

Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r critique-prep ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `critique-prep` when you ask it to check critique readiness or prepare a design review agenda. You can also invoke it directly (for example, `/critique-prep` in supported clients).

### What to Provide

- **Review milestone**: Concept / Exploration, Interaction / Wireframe, Visual / High-Fi, or Handoff Readiness.
- **Design context**: Paste a PRD, design brief, Figma file notes, or Loom transcript—or point the agent to a Markdown brief file (such as `examples/brief-pass.md`).

### Example Prompts

- *"Run a critique readiness check on `examples/brief-pass.md` for our wireframe review."*
- *"Here are my Figma notes and PRD for tomorrow's high-fi critique. Is this ready for review, and can you build a 30-minute agenda?"*

### What It Produces

- **Readiness Verdict**: **Ready for Critique**, **Ready with Minor Gaps**, or **Not Ready (Reschedule Recommended)**.
- **Audit Breakdown**: Pass, Warning, and Blocker items checked against the milestone rubric.
- **Time-Boxed Agenda**: A structured 30- or 45-minute critique agenda with 2–3 focused feedback questions and a parking lot for out-of-scope items.

## Testing Validation

The `critique-prep` skill includes a zero-dependency Python pre-flight validator:

```bash
python3 scripts/validate_brief.py examples/brief-pass.md --stage wireframe
python3 scripts/validate_brief.py examples/brief-fail.md --stage high-fi --json
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=critique-prep)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(critique-prep)%3A%20) (requires a GitHub account)
