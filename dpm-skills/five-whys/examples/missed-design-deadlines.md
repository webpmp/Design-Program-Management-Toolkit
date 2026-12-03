# Example: Missed Design Deadlines (5 Whys)

* **Problem Statement:** 60% of Q2 design handoffs missed their scheduled engineering kickoff dates by 3+ days.

## Causal Chain

1. **Why 1:** Why did design handoffs miss their scheduled engineering kickoff dates?
   * **Answer:** Final high-fidelity mocks were still undergoing scope revisions during the final week before handoff.
2. **Why 2:** Why were scope revisions happening during the final week?
   * **Answer:** Product requirements and edge-case states were added after the wireframe sign-off milestone.
3. **Why 3:** Why were requirements added after wireframe sign-off?
   * **Answer:** Engineering and PM stakeholders did not review the PRD edge-case checklist until high-fidelity critique.
4. **Why 4:** Why wasn't the PRD edge-case checklist reviewed earlier?
   * **Answer:** There is no mandatory PRD completeness gate before a project enters the high-fidelity design phase.
5. **Why 5 (Root Cause):** Why is there no mandatory PRD completeness gate?
   * **Answer:** The intake-to-critique workflow lacks a formal definition-of-ready (DoR) checklist co-owned by PM, Design, and Engineering.

## Analysis & Next Steps

* **Root Cause:** Absence of a cross-functional Definition of Ready (DoR) gate prior to high-fidelity design.
* **Recommended Action:** Introduce a 5-minute DoR check at wireframe sign-off using `critique-prep` before advancing to high-fi.
* **Desired Outcome:** Zero late-stage scope surprises during handoff week.
* **How Success Will Be Measured:** On-time handoff rate (target: >=90%), late-stage scope change count.
* **Key Takeaway:** The bottleneck wasn't design velocity—it was an un-gated handoff between wireframe sign-off and high-fi execution.
