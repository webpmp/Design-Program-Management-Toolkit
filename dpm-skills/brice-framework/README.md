![BRICE Framework](../../assets/cover-brice-framework.png)

# `brice-framework`

Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort).

## Installation

Copy this skill folder into your agent's skills directory (for example, `.claude/skills/`, `.cursor/skills/`, or `.gemini/skills/`):

```bash
cp -r brice-framework ~/.claude/skills/
```

## Usage

Once installed, your AI agent will automatically load `brice-framework` when you ask it to score, rank, or prioritize design initiatives or facilitate roadmap planning. You can also invoke it directly (for example, `/brice-framework` in supported clients).

### What to Provide
- A list of candidate design initiatives, features, or backlog items with brief descriptions of each.
- Available context or estimates for **Business value**, **Reach**, **Impact**, **Confidence**, and **Effort** (rough T-shirt sizes or numerical scores are fine).

### Example Prompts
- "Score and rank these five Q1 design initiatives using the BRICE framework and highlight any quick wins."
- "Compare these three backlog items with BRICE, call out low-confidence assumptions, and explain what evidence we need before committing."

### What It Produces
- A structured BRICE scoring matrix ranking each item with its component scores, weighted total, and priority tier.
- A brief prioritization summary calling out trade-offs, low-confidence items that need validation, and recommended sequencing.

### CLI Examples

```bash
# Score and rank candidate initiatives from CSV
python3 scripts/calculate_brice.py score examples/roadmap-candidates.csv

# Generate a collaborative Google Sheets / Excel CSV with live formulas
python3 scripts/calculate_brice.py create-sheet --program "DesignOps Q1" --out-dir ./brice-outputs

# Save a platform-native follow-up summary (confluence, slack, or email)
python3 scripts/calculate_brice.py save-summary --program "DesignOps Q1" --channel slack --out-dir ./brice-outputs
```

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=brice-framework)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(brice-framework)%3A%20) (requires a GitHub account)
