# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

## Available Skills

| Skill | Description | Tested |
| :--- | :--- | :--- |
| [`critique-prep`](./critique-prep) | Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda. | |
| [`handoff-qa`](./handoff-qa) | Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. | |
| [`program-status-rollup`](./program-status-rollup) | Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. | |
| [`intake-triage`](./intake-triage) | Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation. | |

## Installation

Copy any skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r critique-prep ~/.claude/skills/
```

## Testing `critique-prep` Validation

The `critique-prep` skill includes a zero-dependency Python pre-flight validator:

```bash
python3 critique-prep/scripts/validate_brief.py critique-prep/examples/brief-pass.md --stage wireframe
python3 critique-prep/scripts/validate_brief.py critique-prep/examples/brief-fail.md --stage high-fi --json
```

## Testing `intake-triage` Capacity Calculator

The `intake-triage` skill includes a zero-dependency Python sprint capacity calculator:

```bash
python3 intake-triage/scripts/capacity_calculator.py intake-triage/examples/roster-sprint-24.json --size M
python3 intake-triage/scripts/capacity_calculator.py intake-triage/examples/roster-sprint-24.json --size L --json
```
