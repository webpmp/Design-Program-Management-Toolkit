#!/bin/bash
set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="$REPO_DIR/dpm-skills"

if [ ! -d "$SKILLS_SRC" ]; then
  osascript -e 'display dialog "Could not find the dpm-skills folder next to this installer. Make sure you extracted the full ZIP or cloned the repository." buttons {"OK"} default button "OK" with icon stop with title "DPM Skills Installer"'
  exit 1
fi

TARGETS=(
  "$HOME/.claude/skills"
  "$HOME/.gemini/skills"
  "$HOME/.codex/skills"
  "$HOME/.cursor/skills"
  "$HOME/.agents/skills"
)

INSTALLED_COUNT=0
for SKILL_PATH in "$SKILLS_SRC"/*; do
  if [ -d "$SKILL_PATH" ] && [ -f "$SKILL_PATH/SKILL.md" ]; then
    SKILL_NAME="$(basename "$SKILL_PATH")"
    for DEST_ROOT in "${TARGETS[@]}"; do
      mkdir -p "$DEST_ROOT"
      rm -rf "$DEST_ROOT/$SKILL_NAME"
      cp -R "$SKILL_PATH" "$DEST_ROOT/$SKILL_NAME"
    done
    INSTALLED_COUNT=$((INSTALLED_COUNT + 1))
  fi
done

MSG="Installed $INSTALLED_COUNT DesignOps skills into your AI assistant folders (Claude, Gemini, Codex, and Cursor).\n\nYou can close this window and start asking your AI assistant in plain English—no terminal commands required."
echo -e "\n$MSG\n"
osascript -e "display dialog \"$MSG\" buttons {\"Done\"} default button \"Done\" with title \"DPM Skills Installed\"" 2>/dev/null || true
