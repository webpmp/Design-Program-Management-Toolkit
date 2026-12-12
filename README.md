![Design Program Management Toolkit](assets/cover-iso.png)
# Design Program Management Toolkit

Practical AI agent skills, templates, and frameworks for Design Program Managers. Built to streamline team operations, automate status reporting, and connect design execution to business outcomes.

## What's Inside

* **No Terminal AI Skills (`dpm-skills/`):** Automated workflows spanning the full project lifecycle, from intake triage and Gantt roadmaps to WCAG accessibility audits, document research synthesis, and daily morning briefings.
* **Frameworks & Templates:** Customizable starting points for design process flows, program reviews, and team alignment.

---

## Install (No Terminal Required)

1. **Download:** Click the green **Code** button at the top of this page, choose **Download ZIP**, and unzip the folder.
2. **Install:**
   * **Mac:** Double click **`Install-DPM-Skills.command`** *(if macOS warns about an unverified developer, right click the file and select **Open**)*.
   * **Windows:** Double click **`Install-DPM-Skills.bat`**.
3. **Run in Chat:** Open Claude, Gemini, Cursor, or Codex. Your AI handles setup, file parsing, and scheduling behind the scenes.

## Just Ask in Chat

Type a question in plain English, drag and drop a file or folder into your chat, or prefix your prompt with `/skill-name` if your client supports slash commands:

| Skill | What It Does | Just Say This in Chat |
| :--- | :--- | :--- |
| **`a11y-audit`** | Runs automated WCAG 2.2 AA accessibility audits across Figma exports or live web pages | *"Run a WCAG 2.2 accessibility audit on this component spec [drag file or paste URL] and group fixes by severity."* |
| **`brice-framework`** | Scores and ranks design initiatives using BRICE (Business impact, Reach, Impact, Confidence, Effort) | *"Score and rank these 8 design requests using BRICE and show me the top 3 quick wins."* |
| **`critique-prep`** | Structures design critique agendas, reviewer prompts, and decision logs | *"Prepare a 45-minute design critique agenda for our Checkout v2 prototype using these research notes."* |
| **`daily-digest`** | Sends a read-only morning briefing with priority emails, tasks, meeting prep, and 24-hour GitHub/GitLab commits | *"Set up my daily morning digest with Gmail, Linear, Google Calendar, and my GitHub repos delivered to Teams at 7:30 AM."* |
| **`dpm-data-bridge`** | Cleans and normalizes messy Jira, Asana, Linear, CSV, or Excel exports into a unified program dataset | *"Clean up this Jira export [drag CSV/XLSX here] and standardize the dates, owners, and statuses."* |
| **`five-whys`** | Facilitates 5 Whys root-cause analysis to diagnose recurring design or delivery bottlenecks | *"Run a 5 Whys root-cause analysis on why our design-to-dev handoff slipped by two weeks."* |
| **`gantt-chart`** | Builds interactive HTML and Markdown Gantt roadmaps with milestones, dependencies, and critical paths | *"Turn this project schedule [drag file here] into an interactive Gantt chart and highlight any overdue milestones."* |
| **`handoff-qa`** | Runs pre-implementation design-to-engineering handoff QA checks for specs, tokens, and edge cases | *"Check this Figma handoff spec [drag file or paste link] for missing states, tokens, or engineering edge cases."* |
| **`intake-triage`** | Triages incoming design requests, checks completeness, and recommends sizing/routing | *"Triage this incoming design request [paste request] and tell me what information is missing before kickoff."* |
| **`measure-results`** | Evaluates post-launch UX and business metrics against initial program goals | *"Compare our post-launch checkout metrics [drag CSV here] against our Q1 PRD targets."* |
| **`program-status-rollup`** | Rolls up multi-workstream health (RAG status), risks, and executive highlights | *"Roll up this week's workstream updates [drag file or paste notes] into an executive status summary."* |
| **`project-knowledge`** | Searches PRDs, research decks, Word docs, PDFs, and spreadsheets with pinpoint slide/page citations | *"Search my Q1 Checkout project folder [drag folder here] for mobile usability findings and flag any conflicts with the PRD."* |
| **`retro-board`** | Synthesizes team retrospective feedback into themes, root causes, and concrete action owners | *"Organize these raw retro notes [paste notes] into themes with concrete action items and owners."* |
| **`smart-framework`** | Turns vague design goals into Specific, Measurable, Achievable, Relevant, and Time-bound objectives | *"Turn this Q2 design goal [paste goal] into a SMART objective with measurable key results."* |

Want to see how these skills map to each DesignOps project phase? Browse the full [DesignOps Lifecycle Catalog (`dpm-skills/README.md`)](dpm-skills/README.md).

## Frameworks

**[Data-Informed Decision Making Frameworks](frameworks/data-informed-decision-making-frameworks.md)**

A practical guide to applying four complementary frameworks to Design Program Management:

- **BRICE:** Evaluate and prioritize initiatives based on business value, reach, impact, confidence, and effort.
- **SMART:** Define clear, measurable objectives.
- **5 Whys:** Diagnose problems and identify root causes.
- **Measure Results:** Evaluate outcomes, track progress, and identify opportunities for improvement.

The goal is to help Design Program Managers use structured frameworks and data to make better decisions, prioritize resources, and demonstrate business impact.

## Feedback

Built for Design Program Managers, UX Program Managers, DesignOps/CreativeOps leads, and cross-functional program managers.

Feedback is welcome, including bug reports, suggestions, and ideas for improvements. If you encounter an issue or see an opportunity to make these resources more useful, please share your feedback to help improve the resources for the Design Program Management community.
