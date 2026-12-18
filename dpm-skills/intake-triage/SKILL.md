---
name: intake-triage
description: >-
  Evaluates incoming design requests against quarterly OKRs, team bandwidth, and T-shirt sizing rules. Assigns a complexity estimate and flags missing product requirements. Calculates available designer capacity and drafts a prioritization or pushback recommendation for sprint planning. Use when a DPM or design lead reviews new intake tickets, assesses team bandwidth, or scopes ad-hoc stakeholder requests.
license: Apache-2.0
metadata:
  author: "Chris Adkins <webpmp@gmail.com>"
  repository: "https://github.com/webpmp/Design-Program-Management-Toolkit"
  version: "1.0"
---

# Design Capacity & Intake Triage

Protect design team focus and prevent unvetted scope creep by evaluating incoming requests against strategic alignment, upstream readiness, and sprint capacity before committing design hours.

## Workflow

1. **Audit Upstream Requirements**
   Check the incoming request (Jira/Linear ticket, Slack message, or brief) for four mandatory inputs:
   - **Problem Statement & User Impact:** Clear pain point backed by data, support tickets, or user research (not just a UI solution request like "add a button").
   - **OKR / Roadmap Alignment:** Explicit tie to a current quarterly goal or committed initiative.
   - **Target Timeline / Launch Window:** Requested delivery date and engineering build dependency.
   - **Product Owner:** Named PM or stakeholder accountable for sign-off.

   If 2 or more inputs are missing, classify the ticket as **Needs Clarification (Returned to Sender)** and draft polite, specific questions to unblock intake.

2. **Determine T-Shirt Size & Lead Time**
   Read `references/tshirt-sizing-matrix.md` and map the request to **XS**, **S**, **M**, **L**, or **XL** based on user-flow complexity, design system reuse, and research needs.

3. **Calculate Team Capacity (If Roster / Allocation Data Provided)**
   If the user provides a JSON roster or capacity snapshot, run:
   `python3 scripts/capacity_calculator.py <path-to-intake.json> --size <XS|S|M|L|XL> --json`
   Use the script's output to determine whether the requested sprint has sufficient unallocated design hours.

4. **Issue Triage Recommendation**
   Populate `assets/triage-decision-template.md` with one of four outcomes:
   - **Accept into Current/Next Sprint:** High OKR alignment, complete requirements, and sufficient capacity.
   - **Backlog / Future Sprint:** Valid request, but current sprint capacity is saturated.
   - **Needs Clarification:** Missing PRD, user problem, or success metrics; hold until PM updates ticket.
   - **Decline / Defer:** Off-roadmap "quick favor" with low strategic impact or unrealistic deadline.

## Guardrails
- **Zero-Terminal User Experience:** Never instruct the user to open a terminal, run `python3` commands, or type CLI flags. Ask plain-English questions in chat (or accept dragged-and-dropped files and folders), and execute all `scripts/*.py` commands silently behind the scenes on the user's behalf.

- **Protect Maker Time:** Flag requests with turnaround times shorter than the minimum lead time defined in `references/tshirt-sizing-matrix.md` as **Rush Risks** requiring explicit trade-offs (i.e., what gets deprioritized).
- **Constructive Pushback:** Frame declines and deferrals around trade-offs, OKR priorities, and capacity numbers rather than subjective preference.
- **No Unscoped Commits:** Never recommend committing a designer to an **L** or **XL** initiative without a discovery/research spike first.
