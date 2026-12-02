# `intake-triage`

Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r intake-triage ~/.claude/skills/
```

## Testing Capacity Calculator

The `intake-triage` skill includes a zero-dependency Python sprint capacity calculator:

```bash
python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size M
python3 scripts/capacity_calculator.py examples/roster-sprint-24.json --size L --json
```
