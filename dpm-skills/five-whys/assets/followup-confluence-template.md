# Confluence Storage Format (XHTML) — Paste or Push via Confluence REST API

```xml
<h2>5 Whys Root Cause Analysis: [Problem Title] ([YYYY-MM-DD])</h2>
<table>
  <tbody>
    <tr>
      <th>Facilitator (DPM)</th>
      <td>[DPM Name]</td>
    </tr>
    <tr>
      <th>Participants</th>
      <td>[Team / Roles]</td>
    </tr>
    <tr>
      <th>Linked Retro / Ticket</th>
      <td><a href="[Linked URL]">View Source Retrospective / Ticket</a></td>
    </tr>
  </tbody>
</table>

<ac:structured-macro ac:name="info">
  <ac:rich-text-body>
    <p><strong>Problem Statement:</strong> [Clear, observable operational bottleneck]</p>
  </ac:rich-text-body>
</ac:structured-macro>

<h3>Causal Chain</h3>
<ol>
  <li><strong>Why 1:</strong> [Question]<br /><em>Answer:</em> [System/process observation]</li>
  <li><strong>Why 2:</strong> [Question]<br /><em>Answer:</em> [System/process observation]</li>
  <li><strong>Why 3:</strong> [Question]<br /><em>Answer:</em> [System/process observation]</li>
  <li><strong>Why 4:</strong> [Question]<br /><em>Answer:</em> [System/process observation]</li>
  <li><strong>Why 5:</strong> [Question]<br /><em>Answer:</em> [Underlying systemic root cause]</li>
</ol>

<h3>Analysis &amp; Next Steps</h3>
<table>
  <tbody>
    <tr>
      <th>Root Cause</th>
      <td>[1–2 sentence synthesis of the systemic gap]</td>
    </tr>
    <tr>
      <th>Desired Outcome</th>
      <td>[What improves once countermeasures are implemented]</td>
    </tr>
    <tr>
      <th>How Success Will Be Measured</th>
      <td>[Concrete leading/lagging metrics]</td>
    </tr>
    <tr>
      <th>Key Takeaway</th>
      <td>[Contrast between surface symptom and systemic root cause]</td>
    </tr>
  </tbody>
</table>

<h3>Recommended Countermeasures (Action Items)</h3>
<ac:task-list>
  <ac:task>
    <ac:task-id>1</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body><strong>[Recommended Action 1]</strong> — Owner: @[Name] | Due: <time datetime="[YYYY-MM-DD]" /></ac:task-body>
  </ac:task>
  <ac:task>
    <ac:task-id>2</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body><strong>[Recommended Action 2]</strong> — Owner: @[Name] | Due: <time datetime="[YYYY-MM-DD]" /></ac:task-body>
  </ac:task>
</ac:task-list>
```
