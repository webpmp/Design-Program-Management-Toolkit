# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

## Available Skills

| Skill | Phase | Description |
| :--- | :--- | :--- |
| [`intake‑triage`](./intake-triage/README.md) | Planning | Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation. |
| [`smart‑framework`](./smart-framework/README.md) | Planning | Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives with baselines, KPIs, an automated quality linter, and Confluence/Slack/Email/CSV outputs. |
| [`brice‑framework`](./brice-framework/README.md) | Planning | Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort), with a Python scorer, live-formula CSV generator, and Confluence/Slack/Email summaries. |
| [`critique‑prep`](./critique-prep/README.md) | Execution | Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda. |
| [`handoff‑qa`](./handoff-qa/README.md) | Execution | Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. |
| [`program‑status‑rollup`](./program-status-rollup/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. |
| [`five‑whys`](./five-whys/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Facilitates blameless 5 Whys root cause analysis, generates collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, Markdown), and outputs platform-native follow-ups (Confluence XHTML, Slack mrkdwn, Email). |
| [`measure‑results`](./measure-results/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Conducts post-implementation impact analysis to validate whether design initiatives achieved their SMART targets and resolved root causes, with a Python delta/attainment evaluator, live-formula CSV tracker, and Confluence/Slack/Email readouts. |
| [`retro‑board`](./retro-board/README.md) | Closure | Creates platform-native retrospective boards (Google Sheets, Google Docs, Notion, Miro, FigJam) with prior-retro linking and synthesizes completed feedback into Email, Slack, Teams, or Confluence follow-ups. |
| [`dpm‑data‑bridge`](./dpm-data-bridge/README.md) | Data&nbsp;Bridge *(Status:&nbsp;Untested)* | Converts pasted Markdown tables, raw Jira/Linear CSV exports, and local Excel (`.xlsx`) workbooks into schema-compliant JSON and CSV files for downstream DPM skills. |
