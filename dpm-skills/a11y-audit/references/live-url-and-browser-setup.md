# Live URL & Browser Inspection Setup Guide

Use this guide when a user wants `handoff-qa` to inspect live staging URLs, rendered DOM trees, or dynamic `aria-*` attributes, or when working locally without a browser MCP server.

## 1. Live Browser MCP Connections (Recommended for JS-Rendered Apps & ARIA Audits)

A plain HTTP fetch only sees initial server-rendered HTML and misses attributes added dynamically by React, Vue, or other JavaScript frameworks. To let your AI client open a real browser, inspect the rendered accessibility tree, and audit live elements, enable a browser MCP server in your client settings (Claude Code, Cursor, Gemini CLI, or VS Code):

* **Playwright MCP:**
  1. Register the Playwright MCP server in your AI client configuration (requires Node.js on your machine).
  2. Once enabled, ask your agent to navigate to a URL, capture the rendered accessibility snapshot (roles, names, labels, and states), and run the `handoff-qa` audit against it.
  3. Ideal for verifying dynamic `aria-*` tags, focus order, modal focus trapping, and interactive states (`Hover`, `Focus`, `Disabled`, `Error`).
* **Puppeteer / Chrome DevTools MCP:**
  1. Enable a Puppeteer or Chrome DevTools MCP server in your client configuration.
  2. Use it when you need to inspect computed styles, DOM nodes, console warnings, or live contrast ratios on staging pages.
* **Built-In Client Web Fetch (Static HTML Only):**
  1. If your client already includes a built-in web fetch or browse tool, you can pass a public URL directly with zero setup.
  2. Note that static fetches only see the initial HTML payload and may miss client-side JavaScript changes or pages behind authentication.

## 2. Local Fallback (No MCP Required)

When auditing a page in your local browser without configuring an MCP server:

* **Copy Rendered HTML (`outerHTML`):**
  1. Open the page in **Chrome DevTools** → **Elements** tab.
  2. Right-click `<html>` (or the specific component container you want audited) and select **Copy → Copy outerHTML**.
  3. Paste the markup into your chat with `/handoff-qa`. Because it comes from the live DOM, it includes all JS-generated `aria-*` attributes, roles, and states.
* **Offline Contrast Check:**
  * Run the bundled zero-dependency checker for any foreground/background hex pair:
    `python3 scripts/check_contrast.py --fg "#FFFFFF" --bg "#0055FF"`
