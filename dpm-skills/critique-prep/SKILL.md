---
name: critique-prep
description: >-
  Audits design briefs, PRDs, and Figma file notes against team review standards before
  a design critique session. Identifies missing research, edge-case states, and unclear
  feedback prompts. Generates a structured, time-boxed critique agenda. Use when a
  designer or DPM prepares for a design review, requests a critique readiness check, or
  asks to structure a review agenda.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Design Critique & Review Readiness Gatekeeper

Evaluate design artifacts prior to scheduled critique sessions to ensure reviewers have the context required to give high-signal feedback.

## Workflow

1. **Identify the Review Milestone**
   Determine which stage the work falls into based on user input:
   * **Concept / Exploration:** Early problem framing, divergent flows, low-fidelity sketches.
   * **Interaction / Wireframe:** End-to-end user flows, information architecture, edge cases.
   * **Visual / High-Fi:** Component usage, brand alignment, responsive breakpoints, accessibility.
   * **Handoff Readiness:** Final specs, redlines, states (empty, loading, error), engineering sign-off.
   If the milestone is ambiguous, ask the user before proceeding.

2. **Run Pre-Flight Brief Validation (If File Provided)**
   If the user provides a path to a Markdown brief, execute:
   `python3 scripts/validate_brief.py <path-to-brief.md> --stage <milestone> --json`
   Include any returned `blockers` and `warnings` directly in your readiness audit.

3. **Load the Readiness Rubric**
   Read `references/critique-rubric.md` to retrieve the mandatory checklist items for the identified milestone.

4. **Audit Provided Materials**
   Inspect any pasted PRD text, Figma file descriptions, Loom transcripts, or design notes against the rubric:
   * **Pass:** Artifact explicitly covers the requirement.
   * **Warning:** Mentioned briefly, but lacks supporting rationale or detail.
   * **Blocker:** Missing entirely (e.g., no user problem statement, no feedback questions, or missing error states at High-Fi).

5. **Generate Readiness Verdict & Agenda**
   * Assign a status: **Ready for Critique**, **Ready with Minor Gaps**, or **Not Ready (Reschedule Recommended)** if 2+ Blockers exist.
   * Populate `assets/critique-agenda-template.md` using the audited context.
   * Draft 2–3 sharp, non-leading feedback questions tailored to the milestone (preventing bikeshedding on colors during a wireframe review).

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

* **No UI Redesigning:** Do not critique the visual aesthetics or propose UI solutions yourself. Focus strictly on *whether the artifact is ready for human critique*.
* **Respect Time-Boxing:** Keep total agenda allocation within 30 or 45 minutes unless the user specifies a longer session.
* **Flag Scope Creep:** If the designer includes screens unrelated to the stated review goal, move them to the "Out of Scope / Parking Lot" section of the agenda.
