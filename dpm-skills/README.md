# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

## Available Skills

| Skill | Description | Tested |
| :--- | :--- | :--- |
| [`critique-prep`](./critique-prep) | Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda. | |
| [`handoff-qa`](./handoff-qa) | Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. | |
| [`program-status-rollup`](./program-status-rollup) | Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. | |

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
