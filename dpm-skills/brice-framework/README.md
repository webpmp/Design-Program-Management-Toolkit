# `brice-framework`

![Status: Untested](https://img.shields.io/badge/status-untested-yellow)

Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort).

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r brice-framework ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `brice-framework` when you ask it to score, rank, or prioritize design initiatives or facilitate roadmap planning. You can also invoke it directly (for example, `/brice-framework` in supported clients).

### CLI Examples

```bash
# Score and rank candidate initiatives from CSV
python3 scripts/calculate_brice.py score examples/roadmap-candidates.csv

# Generate a collaborative Google Sheets / Excel CSV with live formulas
python3 scripts/calculate_brice.py create-sheet --program "DesignOps Q1" --out-dir ./brice-outputs

# Save a platform-native follow-up summary (confluence, slack, or email)
python3 scripts/calculate_brice.py save-summary --program "DesignOps Q1" --channel slack --out-dir ./brice-outputs
```
