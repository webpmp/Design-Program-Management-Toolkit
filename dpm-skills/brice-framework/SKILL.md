---
name: brice-framework
description: >-
  Evaluates, scores, and ranks competing design projects, DesignOps initiatives, or feature requests using the quantitative BRICE framework (Business Importance, Reach, Impact, Confidence, Effort). Runs a Python BRICE calculator and leaderboard generator (calculate_brice.py) with scoring calibration guardrails. Generates collaborative Google Sheets CSV templates with live formulas and platform-native summaries for Confluence XHTML, Slack mrkdwn, and Email saved to ./brice-outputs/. Use when a DPM facilitates roadmap planning, backlog refinement, or initiative prioritization.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# BRICE Quantitative Prioritization & Roadmap Scorer

Bring objectivity and transparency to roadmap planning and backlog refinement by scoring competing design initiatives across **Business Importance**, **Reach**, **Impact**, **Confidence**, and **Effort**.

## Formula

`BRICE Score = (Business Importance × Reach × Impact × Confidence) / Effort`

## Workflow

1. **Gather Candidate Initiatives & Context**
   Collect the list of competing projects, DesignOps improvements, or feature requests (from user input, `intake-triage` tickets, `five-whys` countermeasures, or a CSV file). Confirm the scoring scale with `references/brice-scoring-rubric.md`:
   - **Business Importance (`1` to `5`):** Strategic alignment with organizational OKRs.
   - **Reach (`1` to `5` or impacted users/teams per quarter):** Breadth of user or team impact.
   - **Impact (`0.25` minimal to `3.0` massive):** Degree of improvement on user experience or delivery velocity.
   - **Confidence (`0.50` / 50% to `1.00` / 100%):** Certainty backed by research, analytics, or past project data.
   - **Effort (`1` to `10` person-weeks):** Total cross-functional effort required.

2. **Run Quantitative Scoring & Ranking**
   - **For Single-Initiative Evaluation:** Populate `assets/brice-decision-template.md` with qualitative rationale + numeric scores for each BRICE dimension, **Priority Recommendation**, **Desired Outcome**, and **Success Measurement**.
   - **For Multi-Initiative Ranking (CSV):** Run:
     ```bash
     python3 scripts/calculate_brice.py score <path-to-candidates.csv> --json
     ```
     Sort initiatives descending by net BRICE score and assign priority tiers (`P0` through `P3`).

3. **Generate Collaborative Workshop Sheet (Optional)**
   When facilitating a live scoring session with PM, Design, and Engineering leads, run:
   ```bash
   python3 scripts/calculate_brice.py create-sheet --program "<Roadmap / Quarter>" --out-dir ./brice-outputs
   ```
   This generates a Google Sheets / Excel `.csv` pre-loaded with live formulas so stakeholders can score candidates live.

4. **Generate Platform-Native Alignment Follow-Ups**
   Ask which channel(s) the DPM wants to publish the prioritization decision in (**Confluence**, **Slack**, or **Email**), populate the matching template from `assets/`, save it via:
   ```bash
   python3 scripts/calculate_brice.py save-summary --program "<Roadmap / Quarter>" --channel "<confluence|slack|email>" --out-dir ./brice-outputs
   ```
   and display the result in a fenced copy/paste block in chat.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Enforce Confidence Penalties:** Never assign `100%` (`1.0`) confidence to an initiative that lacks user research, quantitative telemetry, or historical data. Cap intuition-only estimates at `50%` (`0.50`).
- **Include Cross-Functional Effort:** Ensure **Effort** accounts for Design, Design Systems, Research, and Engineering review/build time—not design hours alone.
- **Platform-Native Syntax Only:** Use Confluence Storage Format XHTML (`<table>`, `<ac:structured-macro>`) for Confluence and strict Slack `mrkdwn` (`*bold*`, `•` bullets) for Slack.
