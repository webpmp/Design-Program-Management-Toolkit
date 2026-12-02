# `critique-prep`

Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r critique-prep ~/.claude/skills/
```

## Testing Validation

The `critique-prep` skill includes a zero-dependency Python pre-flight validator:

```bash
python3 scripts/validate_brief.py examples/brief-pass.md --stage wireframe
python3 scripts/validate_brief.py examples/brief-fail.md --stage high-fi --json
```
