# Confluence Storage Format (XHTML) — Paste or Push via Confluence REST API

```xml
<h2>Measure Results Impact Readout: [Initiative Title] ([Evaluation Period])</h2>
<ac:structured-macro ac:name="info">
  <ac:rich-text-body>
    <p><strong>Objective:</strong> [1-sentence objective statement]</p>
  </ac:rich-text-body>
</ac:structured-macro>

<h3>Baseline vs. Post-Implementation Results</h3>
<table>
  <tbody>
    <tr>
      <th>KPI / Metric</th>
      <th>Baseline (Before)</th>
      <th>Results (After)</th>
      <th>Net Impact</th>
      <th>Status</th>
    </tr>
    <tr>
      <td><strong>[Metric 1]</strong></td>
      <td>[5 business days]</td>
      <td>[3.5 business days]</td>
      <td><strong>[-30% (-1.5 days)]</strong></td>
      <td>Target Met</td>
    </tr>
  </tbody>
</table>

<h3>Analysis &amp; Key Takeaway</h3>
<p><strong>Analysis:</strong> [Narrative summarizing impact and root cause validation]</p>
<p><strong>Key Takeaway:</strong> [Strategic takeaway demonstrating DesignOps / DPM business value]</p>

<h3>Next Steps (Continuous Improvement)</h3>
<ac:task-list>
  <ac:task>
    <ac:task-id>1</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body>[Next Step 1] — Owner: @[Name]</ac:task-body>
  </ac:task>
  <ac:task>
    <ac:task-id>2</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body>[Next Step 2] — Owner: @[Name]</ac:task-body>
  </ac:task>
</ac:task-list>
```
