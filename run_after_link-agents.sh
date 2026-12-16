#!/usr/bin/env bash
# Link each harness's global instruction file to the repo's root AGENTS.md.
# A script, not symlink_ sources: chezmoi may preserve (ignore) these targets.
set -euo pipefail
repo="${CHEZMOI_SOURCE_DIR:-$HOME/linux-config}"
# A worktree holds the same policy; link the main checkout so live harnesses do
# not follow a feature branch that lags behind the canonical file.
if common=$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir 2>/dev/null); then
  repo=$(dirname "$common")
fi

link() { # source target
  if [ -e "$2" ] && [ ! -L "$2" ] && ! cmp -s "$1" "$2"; then
    echo "link-agents: $2 differs, not replaced" >&2
    return 0
  fi
  mkdir -p "$(dirname "$2")"
  ln -sfn "$1" "$2"
}

# New harness: add one line. Claude uses the @import in dot_claude/CLAUDE.md.tmpl.
link "$repo/AGENTS.md" "$HOME/.codex/AGENTS.md"
link "$repo/AGENTS.md" "$HOME/.config/opencode/AGENTS.md"
link "$repo/dot_codex/references" "$HOME/.config/opencode/references"
