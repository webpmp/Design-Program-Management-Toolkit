# DesignOps Program RAG Status Rubric

Use these thresholds to assign consistent Red / Amber / Green health ratings across programs.

| Status | Schedule & Handoff Health | Blocker & Scope Thresholds | Leadership Action Required |
| :--- | :--- | :--- | :--- |
| **GREEN** | ≥ 85% of sprint design tasks on track; all design-to-eng handoffs scheduled on or before target dates. | 0 critical blockers; mid-sprint scope additions ≤ 10% of planned points/tasks. | None — informational update only. |
| **AMBER** | 65–84% on track, OR 1–2 non-critical handoffs slipping by 2–4 business days with an active recovery plan. | 1+ active dependency blockers (e.g., pending PRD sign-off or research readout) OR scope creep > 15%. | Awareness or minor cross-functional alignment needed. |
| **RED** | < 65% on track, OR a milestone/launch-blocking design handoff is slipping by ≥ 1 sprint. | Unresolved blocker > 5 business days with no owner, OR severe resource shortfall / unapproved scope expansion. | Immediate escalation, trade-off decision, or rescoping required. |

## Escalation Triggers (Auto-Escalate to AMBER or RED)

- **Late Handoff Risk:** Engineering sprint starts within 3 business days and required UI specs are still in `In Progress` or `Blocked`.
- **Silent Slippage:** Any task past its `due_date` with no status movement in 4+ days.
