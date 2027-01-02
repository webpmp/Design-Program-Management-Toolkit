![Measure Results](../../assets/cover-measure-results.png)

# `measure-results`

Conducts post-implementation impact analysis (Monitoring & Controlling phase) to validate whether design initiatives and DesignOps process changes achieved their defined SMART targets and resolved root causes.

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r measure-results ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `measure-results` when you ask it to run post-launch reviews, quarterly business reviews (QBRs), or program ROI evaluations. You can also invoke it directly (for example, `/measure-results` in supported clients).

### What to Provide

- **Initiative & Objective**: What change was rolled out and what it was designed to improve.
- **Baseline & Post-Implementation Metrics**: Starting metrics vs. post-launch results (or a JSON payload such as `examples/design-review-metrics.json`).
- **SMART Targets (Optional)**: Defined goal thresholds to score attainment.

### Example Prompts

- *"Score `examples/design-review-metrics.json` and draft a Confluence impact readout."*
- *"Compare our Q1 baseline (5d approval time, 40% delayed) against post-launch results (3.5d, 20% delayed) and generate a Slack summary."*

### What It Produces

- **Quantitative Delta & Attainment Report** via `scripts/evaluate_results.py` (`TARGET_MET`, `IMPROVED_PARTIAL`, `TARGET_MISSED`, relative `%` change, and percentage-point `pp` shifts).
- **Collaborative KPI Measurement Sheet** (`.csv` with live Excel/Google Sheets formulas).
- **Platform-Native Executive Readouts** for Confluence (Storage Format XHTML), Slack (`mrkdwn`), and Email saved to `./measure-outputs/`.

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=measure-results)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(measure-results)%3A%20) (requires a GitHub account)
