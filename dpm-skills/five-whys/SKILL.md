---
name: five-whys
description: >-
  Facilitates blameless 5 Whys root cause analysis for Design Program Managers and product teams. Guides interactive step-by-step questioning and challenges person-blaming answers in favor of systemic process causes. Generates collaborative 5 Whys worksheets in Google Sheets CSV, Notion JSON, Miro JSON, or Markdown. Exports platform-native summaries for Confluence Storage Format XHTML, Slack mrkdwn, and Email saved to ./5whys-outputs/. Use when a DPM investigates recurring delays, missed handoffs, quality regressions, or retrospective bottlenecks.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.1"
---

# 5 Whys Root Cause Analysis Facilitator & Multi-Channel Post-Mortem Synthesizer

Guide Design Program Managers and cross-functional teams beyond surface symptoms to uncover systemic, process, and organizational root causes—and distribute the findings in native formats for Confluence, Slack, and Email.

## Mode A: Interactive 5 Whys Facilitation (Single-User or Live Group)

1. **Lock In a Crisp, Data-Backed Problem Statement**
   - Ask for the specific operational bottleneck or symptom (e.g., *"Design projects are consistently missing scheduled delivery dates"*).
   - Reject vague statements (*"Communication is bad"*) or disguised solutions (*"We need more designers"*). Rewrite them into observable facts backed by available data.

2. **Run Iterative, Blameless Questioning (`Why 1` through `Why N`)**
   Read `references/facilitation-guardrails.md` and enforce these rules at every step:
   - **One Step at a Time (Interactive Mode):** Present `Why N` based strictly on the previous answer and ask the user/team to supply or validate the answer before advancing.
   - **Systems Over Individuals:** If an answer blames a person (*"The PM didn't send the PRD"*), reframe neutrally toward the missing system, handoff gate, or role clarity (*"Why was design work started without a finalized PRD gate?"*).
   - **Allow Branching Causes:** If two distinct factors contributed, document Branch A and Branch B separately rather than forcing a single linear path.
   - **Stop When Actionable (3 to 7 Whys):** Stop once you reach a systemic cause within the organization's sphere of influence.

3. **Synthesize Analysis & Generate Platform-Native Follow-Ups**
   - Populate `assets/5whys-postmortem-template.md` with the full causal chain and **Analysis & Next Steps** (`Root Cause`, `Recommended Action`, `Desired Outcome`, `How Success Will Be Measured`, `Key Takeaway`).
   - Ask which follow-up channel(s) the DPM wants to publish to (or default to **Confluence + Slack** if unspecified) and load the matching template from `assets/`:
     - **Confluence:** `assets/followup-confluence-template.md` *(Confluence Storage Format XHTML with `<ac:task-list>` and `<ac:structured-macro>`)*
     - **Slack:** `assets/followup-slack-template.md` *(Strict Slack `mrkdwn` — no raw Markdown tables or `#` headings)*
     - **Email:** `assets/followup-email-template.md` *(Subject line + rich-text/HTML-ready summary)*
   - Save the generated follow-up file(s) to `./5whys-outputs/<topic>-5whys-<date>-followup-<channel>.<xml|txt|md>` via:
     `python3 scripts/generate_5whys.py save-summary --topic "<Topic>" --channel "<confluence|slack|email>" --out-dir ./5whys-outputs`
   - Display the populated output inside a fenced copy/paste block in chat and report the saved file path.

## Mode B: Generate a Collaborative 5 Whys Worksheet

When the DPM wants a shared document/board for a live team session:

1. **Ask for Target Platform & Topic**
   - **Platforms:** `sheets` (Google Sheets / Excel CSV), `notion` (Notion API Block JSON), `miro` (Miro API v2 horizontal causal chain), `markdown` (Docs / GitHub), or `all`.
   - **Optional Retro Link:** Ask if this 5 Whys stems from a `retro-board` action item so it can be cross-linked.

2. **Generate the Board**
   Run:
   `python3 scripts/generate_5whys.py create --topic "<Problem Topic>" --platform "<sheets|notion|miro|markdown|all>" --retro-link "<Optional URL>" --out-dir ./5whys-outputs`
   Report the exact file path(s) created in `./5whys-outputs/`.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Platform-Native Syntax Only:** Never output raw Markdown tables for Slack, and always use Confluence Storage Format XHTML (`<ac:task-list>`) when Confluence is requested.
- **No Premature Solutions:** Do not recommend process fixes or tools during Whys 1–4. Keep focus strictly on diagnosis until the root cause is validated.
- **Zero Blame Language:** Never record individual names as root causes in generated boards or summaries.
- **Never Auto-Send or Auto-Post:** Always present follow-up summaries for copy/paste review first.
