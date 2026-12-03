# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

## Planning

| Skill&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description | Tested |
| :--- | :--- | :--- |
| [`intake‑triage`](./intake-triage/README.md) | Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation. | Untested |

## Execution

| Skill&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description | Tested |
| :--- | :--- | :--- |
| [`critique‑prep`](./critique-prep/README.md) | Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda. | Untested |
| [`handoff‑qa`](./handoff-qa/README.md) | Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. | Untested |

## Monitoring and Controlling

| Skill&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description | Tested |
| :--- | :--- | :--- |
| [`program‑status‑rollup`](./program-status-rollup/README.md) | Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. | Untested |
| [`five‑whys`](./five-whys/README.md) | Facilitates blameless 5 Whys root cause analysis, generates collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, Markdown), and outputs platform-native follow-ups (Confluence XHTML, Slack mrkdwn, Email). | Untested |

## Closure

| Skill&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description | Tested |
| :--- | :--- | :--- |
| [`retro‑board`](./retro-board/README.md) | Creates platform-native retrospective boards (Google Sheets, Google Docs, Notion, Miro, FigJam) with prior-retro linking and synthesizes completed feedback into Email, Slack, Teams, or Confluence follow-ups. | Untested |
