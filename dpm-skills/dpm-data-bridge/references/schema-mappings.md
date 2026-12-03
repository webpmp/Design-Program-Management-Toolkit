# Downstream Skill Target Schemas

Use these schemas when normalizing `.xlsx`, Jira/Linear CSVs, or pasted Markdown tables:

| Target Skill | Expected Format | Required Columns / Keys |
| :--- | :--- | :--- |
| **`program-status-rollup`** | CSV | `id`, `title`, `owner`, `status`, `due_date` (`YYYY-MM-DD`), `added_mid_sprint` (`true/false`), `is_handoff` (`true/false`) |
| **`brice-prioritizer`** | CSV | `initiative`, `owner`, `business_importance` (`1-5`), `reach` (`1-5`), `impact` (`0.25-3.0`), `confidence` (`0.5-1.0`), `effort` (person-weeks), `rationale` |
| **`measure-results`** | JSON | `{"initiative": "...", "evaluation_period": "...", "metrics": [{"name": "...", "baseline": 0, "actual": 0, "target": 0, "unit": "%", "direction": "lower_is_better"}]}` |
| **`intake-triage`** | JSON | `{"sprint": "...", "sprint_weeks": 2, "requested_lead_days": 10, "designers": [{"name": "...", "specialty": "...", "weekly_hours": 40, "committed_hours": 32, "pto_hours": 0}]}` |
