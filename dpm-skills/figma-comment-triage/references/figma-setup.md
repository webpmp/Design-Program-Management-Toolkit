# Figma Setup Guide (`figma-comment-triage`)

This guide walks through creating a read-only Figma Personal Access Token, storing it safely, pulling comments from a Figma file, and optionally scheduling automated pre-review runs.

---

## 1. Create a Read-Only Personal Access Token

1. In Figma, navigate to **Settings → Security → Personal access tokens → Generate new token**.
2. **Token name:** Enter a descriptive name such as `figma-comment-triage`.
3. **Expiration:** Select **90 days** from the expiration options (`1 day`, `7 days`, `30 days`, `90 days`).
   - *Note:* You will need to rotate (regenerate) this token every 90 days when it expires.
4. **Scopes:** Under **Files**, select **only**:
   - **Read comments in accessible files** (`file_comments:read`)
   - Leave **all other scopes unchecked** (`Users`, `Design systems`, `Development`, `Folders`, `Webhooks`, and all other `Files` options—especially *Create, modify, and delete comments in accessible files*).
5. Click **Generate token**, copy it immediately, and store it in your environment (see Step 2).
   - **Never** commit, hardcode, or paste your token into chat history or source files.

---

## 2. Store `FIGMA_ACCESS_TOKEN` as an Environment Variable

### macOS / Linux (`~/.zshrc` or `~/.bashrc`)

Add this line to `~/.zshrc` (or `~/.bashrc`):

```bash
export FIGMA_ACCESS_TOKEN="your-figma-token-here"
```

Reload your shell and verify the variable is set **without printing its value**:

```bash
source ~/.zshrc
[ -n "$FIGMA_ACCESS_TOKEN" ] && echo "FIGMA_ACCESS_TOKEN is set" || echo "FIGMA_ACCESS_TOKEN is NOT set"
```

### Windows (PowerShell)

Set the user-level environment variable:

```powershell
[Environment]::SetEnvironmentVariable("FIGMA_ACCESS_TOKEN", "your-figma-token-here", "User")
```

Verify it is set **without printing its value** (in a new PowerShell window):

```powershell
if ($env:FIGMA_ACCESS_TOKEN) { "FIGMA_ACCESS_TOKEN is set" } else { "FIGMA_ACCESS_TOKEN is NOT set" }
```

---

## 3. Find the Figma File Key

Open your Figma file in the browser and copy the key from the URL:

- `https://www.figma.com/file/<FILE_KEY>/My-Design-File`
- `https://www.figma.com/design/<FILE_KEY>/My-Design-File`

The `<FILE_KEY>` is the alphanumeric string immediately following `/file/` or `/design/`.

---

## 4. Pull Comments Read-Only & Run Triage

Pull all comments from the file via `GET /v1/files/:key/comments` and run `triage_comments.py` against your ledger:

```bash
curl -sS -H "X-Figma-Token: $FIGMA_ACCESS_TOKEN" \
  "https://api.figma.com/v1/files/<FILE_KEY>/comments" \
  -o /tmp/figma-comments.json

python3 dpm-skills/figma-comment-triage/scripts/triage_comments.py \
  /tmp/figma-comments.json \
  --ledger ledger.json \
  --out-ledger ledger.json
```

### No-Token Fallback

If you do not have a Figma token or API access, export or paste your comments as JSON, CSV, or plain text (`author: message` per line) and run the same script:

```bash
python3 dpm-skills/figma-comment-triage/scripts/triage_comments.py \
  exported-comments.csv \
  --ledger ledger.json \
  --out-ledger ledger.json
```

---

## 5. Automated Pre-Review Scheduling

Scheduled runs are **read-only** against Figma and **idempotent**: re-running with no comment changes produces no diff noise.

### Just Ask Your Agent (Recommended)

Ask your AI agent directly, for example:

> *"Schedule `figma-comment-triage` to run every Tuesday at 8 AM for `<Figma URL>` using my ledger at `<path/to/ledger.json>`."*

- Agents with local/shell access will create the wrapper script and register it with your OS scheduler (`launchd` on macOS, `cron` on Linux, or Task Scheduler on Windows) automatically.
- Agents with built-in schedulers can run the task natively on that cadence.

### Manual Setup (if your agent does not have shell access)

Create a small wrapper script (e.g., `~/bin/run-figma-triage.sh`):

```bash
#!/usr/bin/env bash
set -euo pipefail

FILE_KEY="<FILE_KEY>"
LEDGER_PATH="$HOME/figma-triage/ledger.json"
OUT_MD="$HOME/figma-triage/latest-triage.md"
TMP_JSON="$(mktemp)"

curl -sS -H "X-Figma-Token: $FIGMA_ACCESS_TOKEN" \
  "https://api.figma.com/v1/files/${FILE_KEY}/comments" \
  -o "$TMP_JSON"

python3 /path/to/dpm-skills/figma-comment-triage/scripts/triage_comments.py \
  "$TMP_JSON" \
  --ledger "$LEDGER_PATH" \
  --out-ledger "$LEDGER_PATH" > "$OUT_MD"

rm -f "$TMP_JSON"
```

Make it executable (`chmod +x ~/bin/run-figma-triage.sh`), then schedule it using the same OS scheduler pattern as `daily-digest` (see [Triage Rules & Scheduling Guide](triage-rules.md) for `launchd`, `cron`, and Windows Task Scheduler examples):

```cron
0 8 * * 2 $HOME/bin/run-figma-triage.sh
```

---

## 6. Troubleshooting

- **`403 Forbidden`**: Your `FIGMA_ACCESS_TOKEN` is missing, expired (90-day limit), lacks the `file_comments:read` scope, or your Figma account does not have access to the target file. Regenerate the token with `file_comments:read` and re-export `FIGMA_ACCESS_TOKEN`.
- **`404 Not Found`**: The `<FILE_KEY>` is incorrect or was copied from a branch/project URL instead of the `/file/<FILE_KEY>/...` or `/design/<FILE_KEY>/...` segment.
- **Empty comments list (`"comments": []`)**: The file has no comments, or `--pages` filtered out all comments. Re-run without `--pages` to confirm.
- **Resolved replies appearing open**: In Figma's API, only the thread root carries `resolved_at`; replies have `resolved_at: null` and share `parent_id`. `triage_comments.py` evaluates `resolved_at` at the thread root level—if you pre-process comments manually, always group by `parent_id` and check `resolved_at` on the root.
