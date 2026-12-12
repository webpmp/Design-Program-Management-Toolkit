# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

Looking for copy-paste chat prompts? See the [A–Z "Just Ask in Chat" Cheat Sheet](../README.md#just-ask-in-chat-cheat-sheet).

## Available Skills

| Skill | Phase | Description |
| :--- | :--- | :--- |
| [`dpm‑data‑bridge`](./dpm-data-bridge/README.md) | Data&nbsp;Prep&nbsp;&&nbsp;Ingestion | Converts pasted Markdown tables, raw Jira/Linear CSV exports, and local Excel (`.xlsx`) workbooks into schema-compliant JSON and CSV files for downstream DPM skills. |
| [`intake‑triage`](./intake-triage/README.md) | Planning | Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation. |
| [`smart‑framework`](./smart-framework/README.md) | Planning | Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives with baselines, KPIs, an automated quality linter, and Confluence/Slack/Email/CSV outputs. |
| [`brice‑framework`](./brice-framework/README.md) | Planning | Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort), with a Python scorer, live-formula CSV generator, and Confluence/Slack/Email summaries. |
| [`gantt‑chart`](./gantt-chart/README.md) | Planning | Generates interactive and presentation-ready Gantt charts with automated Critical Path calculation, diamond milestones, Finish-to-Start dependencies, `% Complete` progress bars, resource tags, and a `TODAY` marker across Excel, Word, PowerPoint, Google Sheets, Google Docs, and Google Slides. |
| [`project‑knowledge`](./project-knowledge/README.md) | Execution | Zero-dependency project document search and synthesis skill that indexes and queries local or cloud-synced project folders (`.pptx`, `.docx`, `.xlsx`, `.pdf`, `.md`, `.csv`, `.json`) with automatic incremental refresh, BM25 ranking, pinpoint citations, and conflict detection. |
| [`critique‑prep`](./critique-prep/README.md) | Execution | Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda. |
| [`handoff‑qa`](./handoff-qa/README.md) | Execution | Audits UI specifications, Figma handoff notes, and front-end component code for design token compliance, interactive UI states, and WCAG 2.2 AA accessibility before engineering implementation. |
| [`a11y‑audit`](./a11y-audit/README.md) | Execution | Automates WCAG 2.2 accessibility audits (Level A, AA, or AAA) for Figma file/frame URLs and live web pages, separating mandatory ALERTS from recommended WARNINGS. |
| [`program‑status‑rollup`](./program-status-rollup/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report. |
| [`five‑whys`](./five-whys/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Facilitates blameless 5 Whys root cause analysis, generates collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, Markdown), and outputs platform-native follow-ups (Confluence XHTML, Slack mrkdwn, Email). |
| [`measure‑results`](./measure-results/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Conducts post-implementation impact analysis to validate whether design initiatives achieved their SMART targets and resolved root causes, with a Python delta/attainment evaluator, live-formula CSV tracker, and Confluence/Slack/Email readouts. |
| [`daily‑digest`](./daily-digest/README.md) | Monitoring&nbsp;and&nbsp;Controlling | Hands-free, read-only morning executive briefing that gathers priority emails, focus tasks, overdue requests, calendar meeting prep briefs, and 24-hour multi-repository commit activity via live MCP connectors on an OS schedule. |
| [`retro‑board`](./retro-board/README.md) | Closure | Creates platform-native retrospective boards (Google Sheets, Google Docs, Notion, Miro, FigJam) with prior-retro linking and synthesizes completed feedback into Email, Slack, Teams, or Confluence follow-ups. |

## Skill Validation Matrix

Every skill is validated independently in CI on every push and pull request to `main`:

- **Spec & Links** (`validate_skill_specs.py`): Verifies `SKILL.md` YAML frontmatter (`name`, `description`, `license`, `metadata`) and confirms all referenced files (`scripts/`, `references/`, `assets/`, `examples/`) exist.
- **Script Test** (`test_skill_scripts.py`): Runs each skill's zero-dependency Python script against its sample fixture and validates the generated outputs.

| Skill | Spec & Links | Script Test | Status |
| :--- | :--- | :--- | :--- |
| `dpm-data-bridge` | `validate_skill_specs.py` | `dpm_ingest.py` | [![Validate dpm-data-bridge](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-dpm-data-bridge.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-dpm-data-bridge.yml) |
| `intake-triage` | `validate_skill_specs.py` | `capacity_calculator.py` | [![Validate intake-triage](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-intake-triage.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-intake-triage.yml) |
| `smart-framework` | `validate_skill_specs.py` | `validate_smart.py` | [![Validate smart-framework](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-smart-framework.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-smart-framework.yml) |
| `brice-framework` | `validate_skill_specs.py` | `calculate_brice.py` | [![Validate brice-framework](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-brice-framework.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-brice-framework.yml) |
| `critique-prep` | `validate_skill_specs.py` | `validate_brief.py` | [![Validate critique-prep](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-critique-prep.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-critique-prep.yml) |
| `handoff-qa` | `validate_skill_specs.py` | `check_contrast.py` | [![Validate handoff-qa](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-handoff-qa.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-handoff-qa.yml) |
| `program-status-rollup` | `validate_skill_specs.py` | `parse_sprint_velocity.py` | [![Validate program-status-rollup](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-program-status-rollup.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-program-status-rollup.yml) |
| `five-whys` | `validate_skill_specs.py` | `generate_5whys.py` | [![Validate five-whys](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-five-whys.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-five-whys.yml) |
| `measure-results` | `validate_skill_specs.py` | `evaluate_results.py` | [![Validate measure-results](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-measure-results.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-measure-results.yml) |
| `daily-digest` | `validate_skill_specs.py` | `build_digest.py` | [![Validate daily-digest](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-daily-digest.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-daily-digest.yml) |
| `retro-board` | `validate_skill_specs.py` | `generate_retro.py` | [![Validate retro-board](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-retro-board.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-retro-board.yml) |
| `a11y-audit` | `validate_skill_specs.py` | `audit_a11y.py` | [![Validate a11y-audit](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-a11y-audit.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-a11y-audit.yml) |
| `gantt-chart` | `validate_skill_specs.py` | `generate_gantt.py` | [![Validate gantt-chart](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-gantt-chart.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-gantt-chart.yml) |

