#!/usr/bin/env python3
"""
Checks configured environment tokens and MCP readiness for retro-board platforms.

Usage:
  python3 scripts/check_connections.py
  python3 scripts/check_connections.py --json
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def check_connections() -> dict[str, dict[str, str | bool]]:
    notion_key = bool(os.environ.get("NOTION_API_KEY"))
    miro_token = bool(os.environ.get("MIRO_ACCESS_TOKEN"))
    google_creds = bool(os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"))

    return {
        "notion": {
            "configured": notion_key,
            "env_var": "NOTION_API_KEY",
            "fallback": "Notion API Block JSON (local)",
        },
        "miro": {
            "configured": miro_token,
            "env_var": "MIRO_ACCESS_TOKEN",
            "fallback": "Miro API v2 Payload JSON (local)",
        },
        "google_workspace": {
            "configured": google_creds,
            "env_var": "GOOGLE_APPLICATION_CREDENTIALS",
            "fallback": "Google Sheets CSV / Google Docs Markdown (local)",
        },
        "figjam": {
            "configured": True,
            "env_var": "N/A (CSV import)",
            "fallback": "FigJam Sticky-Note CSV (local)",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check retro-board platform connections.")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    status = check_connections()
    if args.json:
        print(json.dumps(status, indent=2))
    else:
        for platform, info in status.items():
            state = "CONNECTED" if info["configured"] else "UNCONFIGURED"
            print(f"{platform:18s}: {state:12s} (env: {info['env_var']}, fallback: {info['fallback']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
