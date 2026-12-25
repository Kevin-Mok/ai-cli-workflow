#!/bin/bash
# Mirror ~/.agents/skills into ~/.claude/skills; logic lives in the tracked script so
# the daily skills-update timer runs the same code.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
if [ -x "$HOME/scripts/link-claude-skills" ]; then
    exec "$HOME/scripts/link-claude-skills"
fi
exec bash "$repo/scripts/executable_link-claude-skills"
