# Figma & Web Audit Setup Guide

## 1. Figma Audits

### Option A: Figma Personal Access Token (REST API)
1. In Figma, go to **Account Settings -> Security -> Personal access tokens**.
2. Generate a new token with **File content (read-only)** scope.
3. Export it in your shell (never commit tokens to the repository):
   ```bash
   export FIGMA_ACCESS_TOKEN="figd_your_token_here"
   ```
4. Run the audit script against any Figma file or frame URL:
   ```bash
   python3 dpm-skills/a11y-audit/scripts/audit_a11y.py figma "https://www.figma.com/design/FILE_KEY/Title?node-id=1-2" --level AA --out-dir ./outputs
   ```

### Option B: Figma MCP Server
If your Agent Skills client has an active **Figma MCP server**, the agent can inspect frame styles, text layers, and fill colors directly without needing `FIGMA_ACCESS_TOKEN` in the shell.

---

## 2. Web Audits

### Live URLs
```bash
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web "https://example.com" --level AA --out-dir ./outputs
```

### Local HTML Files
```bash
python3 dpm-skills/a11y-audit/scripts/audit_a11y.py web dpm-skills/a11y-audit/examples/sample-page.html --level AA --out-dir ./outputs
```

### Authenticated or Client-Rendered Pages
If a page requires login or renders its DOM dynamically via JavaScript, save the rendered DOM HTML from your browser DevTools (`Elements -> Copy outerHTML`) to a local `.html` file and run the `web` audit against that file.
