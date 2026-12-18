![DPM Skills](../assets/cover-dpm-skills.png)

# DPM Skills

A collection of portable, [Agent Skills](https://agentskills.io)-compatible workflows for Design Program Managers and DesignOps teams. Compatible with Claude Code, Cursor, Gemini CLI, VS Code, and other Agent Skills clients.

---

<div align="center" style="padding: 28px 20px; border: 1px solid #58a6ff; border-radius: 10px;">

<h2>Build Your Own DPM Skills Collection</h2>

<p><strong>Choose the skills you need. Create a toolkit that's yours.</strong></p>

<p>Select individual skills and download them together in one customized ZIP package.</p>
<h3>
<a href="https://webpmp.github.io/Design-Program-Management-Toolkit/">
Select DPM Skills
</a>
</h3>
</div>
<hr/>

---

## Installation (No Terminal Required)

### 1. Download the Repository

1. Click the green **Code** button at the top of the GitHub repository.
2. Select **Download ZIP**.
3. Extract the downloaded ZIP file.

### 2. Run the Installer

Choose the installer for your operating system:

* **Mac:** Double-click **`Install-DPM-Skills.command`**. If macOS displays a security warning about an unverified developer, right-click the file and select **Open**.
* **Windows:** Double-click **`Install-DPM-Skills.bat`**.

The installer copies all skills into your local AI client folders automatically. Follow any on-screen instructions.

---

## Using DPM Skills

Once installed, just talk to your AI assistant in plain English—or drag and drop documents, spreadsheets, project folders, or Figma links directly into your chat:

* *"Evaluate this incoming design request against our Q1 OKRs and current team bandwidth."*
* *"Turn this project schedule into an interactive Gantt chart and highlight the critical path."*
* *"Search my Q1 Checkout project folder for mobile usability findings and flag any conflicts with the PRD."*
* *"Roll up this week's Jira updates and Figma threads into an executive RAG status report."*
* *"Pull the open comments from this Figma file, filter out the noise, and sort them into Blockers, Follow-Ups, and Polish."*
* *"Compare our post-launch checkout metrics against the targets in our PRD."*

You can also prefix any prompt with `/skill-name` if your AI client supports slash commands. Each skill folder includes its own README with supported inputs and additional examples.

Looking for copy-paste prompts for every skill? See the [A–Z "Just Ask in Chat" Cheat Sheet](../README.md#just-ask-in-chat).

---

<h2>Available Skills</h2>

<table width="100%">
  <thead>
    <tr>
      <th align="left" width="22%">Skill</th>
      <th align="left" width="20%">Phase</th>
      <th align="left" width="58%">Description</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="./dpm-data-bridge/README.md"><code>dpm-data-bridge</code></a></td>
      <td>Data Prep &amp; Ingestion</td>
      <td>Converts pasted Markdown tables, raw Jira/Linear CSV exports, and local Excel (<code>.xlsx</code>) workbooks into schema-compliant JSON and CSV files for downstream DPM skills.</td>
    </tr>
    <tr>
      <td><a href="./intake-triage/README.md"><code>intake-triage</code></a></td>
      <td>Planning</td>
      <td>Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules, and drafts a prioritization or pushback recommendation.</td>
    </tr>
    <tr>
      <td><a href="./smart-framework/README.md"><code>smart-framework</code></a></td>
      <td>Planning</td>
      <td>Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives with baselines, KPIs, an automated quality linter, and Confluence/Slack/Email/CSV outputs.</td>
    </tr>
    <tr>
      <td><a href="./brice-framework/README.md"><code>brice-framework</code></a></td>
      <td>Planning</td>
      <td>Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort), with a Python scorer, live-formula CSV generator, and Confluence/Slack/Email summaries.</td>
    </tr>
    <tr>
      <td><a href="./gantt-chart/README.md"><code>gantt-chart</code></a></td>
      <td>Planning</td>
      <td>Generates interactive and presentation-ready Gantt charts with automated Critical Path calculation, diamond milestones, Finish-to-Start dependencies, <code>% Complete</code> progress bars, resource tags, and a <code>TODAY</code> marker across Excel, Word, PowerPoint, Google Sheets, Google Docs, and Google Slides.</td>
    </tr>
    <tr>
      <td><a href="./project-knowledge/README.md"><code>project-knowledge</code></a></td>
      <td>Execution</td>
      <td>Zero-dependency project document search and synthesis skill that indexes and queries local or cloud-synced project folders (<code>.pptx</code>, <code>.docx</code>, <code>.xlsx</code>, <code>.pdf</code>, <code>.md</code>, <code>.csv</code>, <code>.json</code>) with automatic incremental refresh, BM25 ranking, pinpoint citations, and conflict detection.</td>
    </tr>
    <tr>
      <td><a href="./glossary/README.md"><code>glossary</code></a></td>
      <td>Execution</td>
      <td>Creates, harvests, incrementally updates, and publishes clean, searchable project glossaries across Markdown (<code>GLOSSARY.md</code>), JSON (<code>glossary.json</code>), and Plain Text (<code>glossary.txt</code>) with direct links to individual entries.</td>
    </tr>
    <tr>
      <td><a href="./critique-prep/README.md"><code>critique-prep</code></a></td>
      <td>Execution</td>
      <td>Audits design briefs, PRDs, and Figma notes against milestone standards before a design critique and generates a time-boxed review agenda.</td>
    </tr>
    <tr>
      <td><a href="./handoff-qa/README.md"><code>handoff-qa</code></a></td>
      <td>Execution</td>
      <td>Audits Figma files, UI specifications, and handoff deliverables for developer-readiness and file hygiene (layer naming, Auto Layout/constraints, detached components, design tokens/Variables, UI states, redlines, and exportable assets).</td>
    </tr>
    <tr>
      <td><a href="./a11y-audit/README.md"><code>a11y-audit</code></a></td>
      <td>Execution</td>
      <td>Automates WCAG 2.2 accessibility audits (Level A, AA, or AAA) for Figma file/frame URLs and live web pages—including color contrast and live URL ARIA tag audits—separating mandatory ALERTS from recommended WARNINGS.</td>
    </tr>
    <tr>
      <td><a href="./ui-screenshot/README.md"><code>ui-screenshot</code></a></td>
      <td>Execution</td>
      <td>Automatically captures screenshots of websites and web applications, waits until pages have finished loading, and checks that the screenshots look correct. Supports capturing individual pages or entire applications in <code>landscape</code>, <code>portrait</code>, <code>mobile</code>, or <code>all</code> formats.</td>
    </tr>
    <tr>
      <td><a href="./figma-comment-triage/README.md"><code>figma-comment-triage</code></a></td>
      <td>Execution</td>
      <td>Triages raw Figma comments into a prioritized action list (Blockers, Follow-Ups, Polish, Needs Decision) and tracks closure across runs using a persistent JSON ledger.</td>
    </tr>
    <tr>
      <td><a href="./program-status-rollup/README.md"><code>program-status-rollup</code></a></td>
      <td>Monitoring and Controlling</td>
      <td>Synthesizes raw Jira/Linear ticket exports, Figma comment threads, and sprint updates into an executive-ready Red/Amber/Green (RAG) DesignOps program status report.</td>
    </tr>
    <tr>
      <td><a href="./five-whys/README.md"><code>five-whys</code></a></td>
      <td>Monitoring and Controlling</td>
      <td>Facilitates blameless 5 Whys root cause analysis, generates collaborative worksheets (Google Sheets CSV, Notion JSON, Miro JSON, Markdown), and outputs platform-native follow-ups (Confluence XHTML, Slack mrkdwn, Email).</td>
    </tr>
    <tr>
      <td><a href="./measure-results/README.md"><code>measure-results</code></a></td>
      <td>Monitoring and Controlling</td>
      <td>Conducts post-implementation impact analysis to validate whether design initiatives achieved their SMART targets and resolved root causes, with a Python delta/attainment evaluator, live-formula CSV tracker, and Confluence/Slack/Email readouts.</td>
    </tr>
    <tr>
      <td><a href="./daily-digest/README.md"><code>daily-digest</code></a></td>
      <td>Monitoring and Controlling</td>
      <td>Hands-free, read-only morning executive briefing that gathers priority emails, focus tasks, overdue requests, calendar meeting prep briefs, and 24-hour multi-repository commit activity via live MCP connectors on an OS schedule.</td>
    </tr>
    <tr>
      <td><a href="./retro-board/README.md"><code>retro-board</code></a></td>
      <td>Closure</td>
      <td>Creates platform-native retrospective boards (Google Sheets, Google Docs, Notion, Miro, FigJam) with prior-retro linking and synthesizes completed feedback into Email, Slack, Teams, or Confluence follow-ups.</td>
    </tr>
  </tbody>
</table>



---

## Skill Validation Matrix

Every skill is validated independently in CI on every push and pull request to `main`:

* **Spec & Links** (`validate_skill_specs.py`): Verifies `SKILL.md` YAML frontmatter (`name`, `description`, `license`, `metadata`) and confirms all referenced files (`scripts/`, `references/`, `assets/`, `examples/`) exist.
* **Script Test** (`test_skill_scripts.py`): Runs each skill's zero-dependency Python script against its sample fixture and validates the generated outputs.

| Skill | Spec & Links | Script Test | Status |
| :--- | :--- | :--- | :--- |
| `dpm-data-bridge` | `validate_skill_specs.py` | `dpm_ingest.py` | [![Validate dpm-data-bridge](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-dpm-data-bridge.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-dpm-data-bridge.yml) |
| `intake-triage` | `validate_skill_specs.py` | `capacity_calculator.py` | [![Validate intake-triage](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-intake-triage.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-intake-triage.yml) |
| `smart-framework` | `validate_skill_specs.py` | `validate_smart.py` | [![Validate smart-framework](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-smart-framework.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-smart-framework.yml) |
| `brice-framework` | `validate_skill_specs.py` | `calculate_brice.py` | [![Validate brice-framework](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-brice-framework.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-brice-framework.yml) |
| `gantt-chart` | `validate_skill_specs.py` | `generate_gantt.py` | [![Validate gantt-chart](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-gantt-chart.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-gantt-chart.yml) |
| `project-knowledge` | `validate_skill_specs.py` | `project_kb.py` | [![Validate project-knowledge](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-project-knowledge.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-project-knowledge.yml) |
| `critique-prep` | `validate_skill_specs.py` | `validate_brief.py` | [![Validate critique-prep](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-critique-prep.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-critique-prep.yml) |
| `handoff-qa` | `validate_skill_specs.py` | — | [![Validate handoff-qa](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-handoff-qa.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-handoff-qa.yml) |
| `a11y-audit` | `validate_skill_specs.py` | `audit_a11y.py`, `check_contrast.py` | [![Validate a11y-audit](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-a11y-audit.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-a11y-audit.yml) |
| `program-status-rollup` | `validate_skill_specs.py` | `parse_sprint_velocity.py` | [![Validate program-status-rollup](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-program-status-rollup.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-program-status-rollup.yml) |
| `five-whys` | `validate_skill_specs.py` | `generate_5whys.py` | [![Validate five-whys](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-five-whys.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-five-whys.yml) |
| `measure-results` | `validate_skill_specs.py` | `evaluate_results.py` | [![Validate measure-results](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-measure-results.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-measure-results.yml) |
| `daily-digest` | `validate_skill_specs.py` | `build_digest.py` | [![Validate daily-digest](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-daily-digest.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-daily-digest.yml) |
| `retro-board` | `validate_skill_specs.py` | `generate_retro.py` | [![Validate retro-board](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-retro-board.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-retro-board.yml) |
| `ui-screenshot` | `validate_skill_specs.py` | `audit_screenshots.py` | [![Validate ui-screenshot](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-ui-screenshot.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-ui-screenshot.yml) |
| `glossary` | `validate_skill_specs.py` | `build_glossary.py` | [![Validate glossary](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-glossary.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-glossary.yml) |
| `figma-comment-triage` | `validate_skill_specs.py` | `triage_comments.py` | [![Validate figma-comment-triage](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-figma-comment-triage.yml/badge.svg?branch=main)](https://github.com/webpmp/Design-Program-Management-Toolkit/actions/workflows/validate-figma-comment-triage.yml) |
