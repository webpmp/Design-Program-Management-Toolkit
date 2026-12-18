---
name: measure-results
description: >-
  Conducts post-implementation impact analysis (Monitoring & Controlling phase) to validate whether design initiatives and DesignOps process changes achieved their defined SMART targets and resolved root causes. Calculates baseline-vs-post-launch deltas (% change, percentage-point shifts, and target attainment) via evaluate_results.py. Synthesizes Analysis, Next Steps, and Key Takeaway into platform-native executive readouts for Confluence XHTML, Slack mrkdwn, and Email saved to ./measure-outputs/. Use when a DPM runs post-launch reviews, quarterly business reviews (QBRs), or program ROI evaluations.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Measure Results: Post-Implementation Impact & Outcome Validation

Close the continuous-improvement loop in the Monitoring and Controlling phase by comparing post-implementation telemetry against pre-launch baselines and SMART targets—proving DesignOps business value and feeding learnings into the next cycle.

## Workflow

1. **Gather Objective, Baseline & Post-Implementation Data**
   Extract or ask the user for:
   - **Initiative Title & Objective:** What change was rolled out? *(If linked to a `smart-goals` spec or `five-whys` analysis, import the baseline, SMART target, and original root cause.)*
   - **Baseline (Before Implementation):** Starting metrics (e.g., cycle time, delay rate, on-time delivery %, adoption rate).
   - **Results (After Implementation Window):** Post-launch metrics over the defined evaluation period (e.g., after 1 quarter or 3 sprints).
   - **Target Values (Optional):** Defined SMART goal thresholds to score attainment.

2. **Compute Quantitative Deltas & Target Attainment**
   When structured metrics or a JSON payload are provided, run:
   `python3 scripts/evaluate_results.py score <path-to-metrics.json> --json`
   Verify:
   - **Relative % Change** (e.g., `5.0d -> 3.5d` = `-30.0%` reduction in turnaround time; `40% -> 20%` = `-50.0%` relative reduction in delayed projects).
   - **Percentage-Point (`pp`) Shift** for rate/percentage metrics (e.g., `65% -> 80%` on-time delivery = `+15.0 pp`).
   - **Target Status:** `TARGET_MET`, `IMPROVED_PARTIAL`, or `TARGET_MISSED`.

3. **Validate Root Cause & Formulate Next Steps**
   Read `references/outcome-validation-rubric.md` and populate `assets/results-evaluation-template.md`:
   - **Analysis:** Clear narrative explaining what moved, by how much, and whether the original root cause was eliminated.
   - **Next Steps:** Concrete operational actions (e.g., standardize across remaining teams, investigate residual bottlenecks, gather qualitative designer/stakeholder feedback, schedule next quarterly review).
   - **Key Takeaway:** Strategic takeaway demonstrating the business and operational value of Design Program Management.

4. **Generate Multi-Channel Readouts & Save Artifacts**
   - **Collaborative Measurement Sheet (Optional):** Run:
     `python3 scripts/evaluate_results.py create-sheet --program "<Program / Quarter>" --out-dir ./measure-outputs`
     to create a Google Sheets / Excel `.csv` with live delta and `%` change formulas.
   - **Executive / Stakeholder Readout:** Ask which channel(s) the DPM wants to publish the impact readout in (**Confluence**, **Slack**, or **Email**), populate the matching template from `assets/`, save it via:
     `python3 scripts/evaluate_results.py save-summary --program "<Initiative>" --channel "<confluence|slack|email>" --out-dir ./measure-outputs`
     and display it inside a fenced copy/paste block in chat.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Distinguish `% Change` vs. `Percentage Points (pp)`:** Always report both relative reduction (e.g., *"cut delayed projects in half / -50%"*) and absolute percentage-point shifts (e.g., *"+15 percentage points"*) accurately without conflating the two.
- **Account for Confounding Factors:** Note any external changes (e.g., team headcount shifts, holiday freezes, scope reductions) alongside telemetry so leadership gets an honest, credible readout.
- **Feed Forward into Continuous Improvement:** If residual delays or partial target attainment remain, explicitly recommend triggering `five-whys` on the remaining bottleneck or updating `smart-goals` for the next quarter.
- **Platform-Native Formatting:** Use Confluence Storage Format XHTML (`<table>`, `<ac:structured-macro>`) for Confluence and strict Slack `mrkdwn` (`*bold*`, `•` bullets) for Slack.
