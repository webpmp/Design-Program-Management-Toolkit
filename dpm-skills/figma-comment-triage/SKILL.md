---
name: figma-comment-triage
description: >-
  Triages raw Figma comments into a prioritized action list (Must Do, Soon, Nitpicks,
  Conflicts) and tracks closure across runs using a persistent JSON ledger. Filters praise
  and bot noise, groups replies by thread root, detects reopened or disappeared items, and
  outputs Markdown, Slack mrkdwn, and email-ready summaries. Use when a DPM or designer
  needs to triage Figma comments, prepare a design review pre-read, or track comment
  closure over time.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Figma Comment Triage

A Figma-specific comment workflow skill for Design Program Managers. It reads raw Figma comments, triages them into a prioritized action list, and tracks closure across runs so resolved comments are reflected automatically on the next update.

> [!NOTE]
> Meeting notes and transcripts are explicitly out of scope for this skill.

## Inputs

Accept any of the following:
- **Figma file URL** (via Figma API/MCP connector if available; `GET /v1/files/:key/comments` with a personal access token scoped to `file_comments:read` only, read from `FIGMA_ACCESS_TOKEN`—never hardcode or log tokens; see `references/figma-setup.md`).
- **Exported or pasted Figma comments** (JSON, CSV, or plain text paste).
- **Previous run's ledger file (JSON)** for diffing—optional on the first run, produced as output on every run.
- **Optional page/section scope filter** to restrict a run to named pages when a file holds multiple projects or archive pages.

## Workflow

1. **Group Threads & Check Resolution**
   Figma replies sit inside a thread sharing a `parent_id`; only the root comment carries `resolved_at`. Group replies under their root before filtering, rewriting, or tiering—a thread is one item, not one item per reply. Check `resolved_at` at the thread level (root comment), never per reply, so replies on a resolved thread do not look open.

2. **Filter Noise (Without Dropping Resolved Threads)**
   Drop praise (*"I like this!"*, emoji-only), meta comments (*"Following"*, *"+1"*), and bot/system comments from the action list. Report a count of what was skipped so nothing is silently dropped. If a page/section scope filter is active, comments outside scope are excluded from triage and counted in the skipped report. Do **not** drop resolved threads—move them to the ledger.

3. **Rewrite into Action Items**
   Strip conversational fluff and rewrite each open thread as a concise, verb-first task. Preserve author, frame/layer context, comment link/ID, and original timestamp on every item.

4. **Bucket into Priority Tiers**
   Load `references/triage-rules.md` for tier classification rules:
   - **Before Next Design Review (Must Do):** Blockers, wrong specs/tokens/values, required component updates.
   - **Medium Priority (Soon):** Cross-team alignment, Design System contributions, follow-up syncs.
   - **Whenever You Have Time (Nitpicks):** Layer-name typos, minor polish.
   - **Conflicts / Needs Clarification:** Call out when two commenters contradict each other (e.g., one asks to reuse an existing component while another wants a new one built for the Design System). Never silently pick a side.

5. **Ledger & Closure Diff**
   Maintain a persistent JSON ledger of every triaged item with a stable ID (Figma comment ID when available), status (`open` / `addressed` / `verified` / `wontfix`), tier, author, frame, `first_seen`, and `last_seen`. On each run, diff against the previous ledger:
   - **New items** since last run
   - **Still open**, with aging (flag Must Do items open across 3+ runs)
   - **Newly resolved** in Figma (`resolved_at` non-null) → move to `addressed` automatically
   - **Reopened items** (was `addressed` or `resolved`, now unresolved) → flag explicitly
   - **Disappeared items** (in previous ledger, absent this run without being resolved—e.g., frame deleted) → flag as `"disappeared — frame deleted?"` (never silently mark addressed)

6. **Emit Outputs**
   Run the zero-dependency script when processing exported files:
   ```bash
   python3 scripts/triage_comments.py examples/sample-comments.json --ledger examples/previous-ledger.json --format markdown
   ```
   Produce:
   - Tiered action list (Markdown, plus `--format slack` for Slack mrkdwn and `--format email` for email-ready variants)
   - Closure summary for the review pre-read: `"N items last run — X resolved, Y still open, Z new,"` with aging flags
   - Updated ledger JSON for the next run (`--out-ledger`)
   - Skipped-noise count

## Coverage & Scope

- Figma comments are stored at the file level, each pinned to a node/frame. One pull (`GET /v1/files/:key/comments`) returns every comment across all pages and frames—group by frame for context, never scan frame by frame.
- New frames added between runs need zero setup: comments on them appear automatically in the next pull and enter the diff as new items.

## Guardrails

- Never invent feedback, authors, or resolutions. If comment state cannot be determined, mark it `unknown` rather than guessing.
- Screenshot/visual verification is out of scope for v1; `addressed` means resolved in Figma, not visually verified.
- No new work for the design team: designers keep commenting in Figma as usual; only the DPM runs or schedules the skill.
- Scheduled runs must be read-only against Figma and idempotent: re-running with no comment changes produces no diff noise.
