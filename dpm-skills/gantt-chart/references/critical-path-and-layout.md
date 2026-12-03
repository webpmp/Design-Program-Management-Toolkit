# Gantt Chart Visual & Critical Path Rules

## 1. Visual Encoding Standards
* **Phases / Summary Rows:** Bold uppercase or shaded parent rows grouping child tasks (`WBS 1.0`, `WBS 2.0`).
* **Task Bars:** Horizontal bars spanning `[Start Date -> End Date]` colored by status/criticality:
  * **Critical Path Task (`Total Float == 0`):** Crimson/Coral accent (`#D9383A`) with darker fill for completed `%`.
  * **Standard Task (`Total Float > 0`):** Slate Blue (`#2B6CB0`) with darker navy fill for completed `%`.
* **Milestones (`duration == 0`):** Rendered as a distinct diamond (`◆`) in Gold/Amber (`#D97706`) on the checkpoint date.
* **Dependencies (`predecessors`):** Finish-to-Start (`FS`) arrows connecting the right edge of a predecessor bar to the left edge of its dependent successor.
* **Current-Date ("Today") Line:** Dashed vertical red line (`#E53E3E`) labeled `TODAY` across the timeline grid so tasks with `< 100%` progress to the left of `TODAY` stand out immediately as behind schedule.

## 2. Critical Path Method (CPM) Calculation
1. **Forward Pass:** Compute `Early Start (ES)` and `Early Finish (EF = ES + duration)` from project kickoff using predecessor dependencies.
2. **Backward Pass:** Starting from `Project Finish = max(EF)`, compute `Late Finish (LF)` and `Late Start (LS = LF - duration)`.
3. **Total Float:** `Float = LS - ES`. Any task or milestone with `Float == 0` is flagged `critical = true`.
