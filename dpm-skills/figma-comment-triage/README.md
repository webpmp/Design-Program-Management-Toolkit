![Figma Comment Triage](../../assets/cover-figma-comment-triage.png)

# `figma-comment-triage`

Triages raw Figma comments into a prioritized action list (Blockers, Follow-Ups, Polish, Needs Decision) and tracks closure across runs using a persistent JSON ledger.

## Usage

Once installed, your AI agent will automatically load `figma-comment-triage` when you ask it to triage Figma comments, prepare a design review pre-read, or track comment closure. You can also invoke it directly (for example, `/figma-comment-triage` in supported clients).

## What to Provide

- **Figma file URL** (when using a Figma API/MCP connector with `file_comments:read` scope) or **exported/pasted comments** (JSON, CSV, or plain text).
- **Previous ledger JSON** (optional on first run; used to compute closure diffs, aging, reopened items, and disappeared frames).
- **Optional page/section scope** if the file contains multiple projects or archive pages.

## Example Prompts

- *"Triage the comments in `examples/sample-comments.json` against `examples/previous-ledger.json` and format the summary for our design review pre-read."*
- *"Pull open comments from this Figma file, filter out praise and bot noise, and flag any Blockers that have been open for 3+ runs."*
- *"Format the triaged Figma comment action list for Slack mrkdwn."*

## What It Produces

- **Tiered Action List**: **Before Next Design Review (Blockers)**, **Medium Priority (Follow-Ups)**, **Whenever You Have Time (Polish)**, and **Needs Decision**—available in Markdown, Slack mrkdwn, and email-ready formats.
- **Closure Summary**: `"N items last run — X resolved, Y still open, Z new"` with aging flags, reopened items, and disappeared-frame warnings.
- **Updated Ledger JSON**: Persistent state file for the next run.
- **Skipped-Noise Count**: Transparent count of filtered praise, meta, bot/system, and out-of-scope comments.

## CLI Examples

```bash
# Run triage with a previous ledger and output Markdown
python3 scripts/triage_comments.py examples/sample-comments.json --ledger examples/previous-ledger.json

# Output Slack mrkdwn and write an updated ledger
python3 scripts/triage_comments.py examples/sample-comments.json --ledger examples/previous-ledger.json --format slack --out-ledger updated-ledger.json

# Filter to specific pages and output JSON
python3 scripts/triage_comments.py examples/sample-comments.json --pages "Checkout Flow" --json
```

## Related Guides

- [Figma Setup Guide](references/figma-setup.md) — Step-by-step instructions for creating a read-only `file_comments:read` token, storing `FIGMA_ACCESS_TOKEN`, pulling comments, scheduling, and troubleshooting.
- [Triage Rules & Scheduling Guide](references/triage-rules.md) — Tier classification rules, noise patterns, conflict detection heuristics, and OS scheduler setup (`launchd`, `cron`, Windows Task Scheduler).

---

## Feedback

- ⭐ **Used this skill?** [Rate it (1–5)](https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=figma-comment-triage)
- 🐛 **Found a problem?** [Report a bug](https://github.com/webpmp/Design-Program-Management-Toolkit/issues/new?template=bug-report.yml&title=%5BBug%5D%20(figma-comment-triage)%3A%20) (requires a GitHub account)
