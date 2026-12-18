# Figma Setup Guide

`handoff-qa` can inspect Figma files and frames via a connected **Figma MCP server** or using a **Figma Personal Access Token**.

## Option 1: Figma MCP Server (Recommended)

If your AI client (Claude Code, Cursor, Antigravity, etc.) has the **Figma MCP server** connected, simply share a Figma file or frame URL (`https://www.figma.com/design/...?node-id=...`). The agent can inspect layers, Auto Layout properties, constraints, Variables, and export settings directly.

## Option 2: Figma Personal Access Token

1. In Figma, open **Settings → Security → Personal access tokens** and generate a token with read access (`file_content:read`).
2. Export the token in your shell environment (never commit tokens to a repository):

```bash
export FIGMA_ACCESS_TOKEN="figd_..."
```

3. Share the Figma file or frame URL with your agent, or paste exported layer/spec notes directly into the chat.
