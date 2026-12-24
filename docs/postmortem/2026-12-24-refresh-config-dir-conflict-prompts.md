# refresh-config stopped on chezmoi directory conflict prompts (stale source dirs and saved state)

## Symptom and impact

`refresh-config` repeatedly stopped with:

```
🔄 Local drift detected; preserving and retrying
❌ Apply stopped; review local differences privately with chezmoi diff.
```

The private log showed non-interactive prompts ending in EOF:

```
.agents/skills/gh-fix-ci has changed since chezmoi last wrote it (overwrite/all-overwrite/skip/quit)? chezmoi: .agents/skills/gh-fix-ci: EOF
```

After that prompt was cleared, the same failure moved to `.config/opencode`, then
`.local/bin` and `.local/share/applications`. Every full refresh aborted without
deploying anything, so managed configuration stayed stale. This recurs the drift
blocker already recorded in
[`2026-12-23-fish-alias-refresh-4min.md`](2026-12-23-fish-alias-refresh-4min.md).

## Lookup record

Searched tracked postmortem memory before remediation:

- `search "refresh-config Apply stopped local drift retrying chezmoi diff"` matched
  `local-fish-shortcut-deploy-path` (status `verified_fix`). Not applicable:
  this incident needs a real apply that also deploys a managed fish function,
  and the failure is the apply itself, not shortcut deployment.
- `search "has changed since chezmoi last wrote it overwrite skip quit EOF"`
  returned only the same shortcut finding; `fix-search` held no refresh or
  chezmoi-conflict entry.
- `search "empty source dir __pycache__ chezmoi prompt skill cull"` matched
  `local-external-prompt-parser-contract` (conflict-line parsing only), not the
  cause.
- The 2026-12-23 report documents the identical `.agents/skills/gh-fix-ci` `DA`
  prompt as pre-existing drift but never repaired it. No applicable verified fix
  existed, so a fresh reproducer and root-cause pass were required.

## Evidence

- `chezmoi status` showed `DA .agents/skills/gh-fix-ci`,
  `DA .agents/skills/imagegen`, `DA .agents/skills/ui-ux-pro-max`, plus
  `MM .config/opencode`, `MM .local/bin`, `MM .local/share/applications`.
- The three skill directories were gone from `~/.agents/skills`, yet still
  managed because the chezmoi source kept empty directories with only
  `scripts/__pycache__`. `git ls-files` returned 0 files for all three; commit
  `bc0360c9 refactor(skills): cull approved overlaps` removed their tracked
  sources, leaving empty untracked directories behind.
- `chezmoi diff` for `.config/opencode`, `.local/bin` and
  `.local/share/applications` printed only a directory-level header and no
  file-level `diff --git` lines, so their contents already matched the source;
  only the saved write state was stale. `.local/bin` gained new unmanaged
  binaries (Blood drop-ins) and the other directories gained local files.
- `chezmoi apply --dry-run -v` reproduced the prompt without applying anything,
  proving the block was the saved-state comparison, not content drift.

## Cause

1. A skill cull deleted live destinations but left empty `__pycache__`-only
   directories in the chezmoi source. Chezmoi still managed them, saw deleted
   destinations, and asked for overwrite confirmation.
2. New files inside managed directories (`.local/bin`, `.local/share/applications`,
   local files in `.config/opencode`) changed destination directory state. The
   directory contents still matched the source, so the only needed repair was
   refreshing chezmoi's saved state.
3. `refresh-config` runs `chezmoi apply --no-tty </dev/null` and cannot answer
   prompts. Its single retry sees the identical failure and stops, so any one
   stale directory blocks the whole refresh.

## Remedy

`scripts/executable_fix-chezmoi-conflict-prompts` handles both causes:

1. Prunes untracked source directories under `dot_agents/skills/` that contain
   no regular files besides `__pycache__`.
2. Loops over dry-run prompts; when `chezmoi diff` shows no file-level changes,
   resets saved state with a scoped `chezmoi apply --force` for that directory.
   It refuses and reports `REVIEW` when real file differences exist.

Run `scripts/executable_fix-chezmoi-conflict-prompts` to preview and
`scripts/executable_fix-chezmoi-conflict-prompts --apply` to repair, then
`refresh-config` again.

## Verification

- After the repairs, `chezmoi apply --exclude scripts,externals,remove --no-tty
  --dry-run </dev/null` printed no prompts.
- `fish -c 'refresh-config'` completed with
  `🔄 [start] source shortcuts` and `✅ REFRESH COMPLETE`.
- `chezmoi status` no longer lists the culled skill directories.
- The helper script itself exited 0 with `chezmoi has no conflict prompts` on a
  clean tree.

## Remaining limits

- The script only resets directory state when contents already match the source.
  Real file differences still require `chezmoi diff` review and `chezmoi merge`;
  the script exits 1 instead of overwriting them.
- Pruning is limited to empty untracked skill directories; other stale
  untracked source paths still need manual review.
- `refresh-config` itself still cannot answer prompts, so a future directory
  state change can reintroduce this failure until the helper runs first.
