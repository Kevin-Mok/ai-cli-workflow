# Jarvis personality versions

## Purpose And Outcome

Expose per-personality versions from the private
`~/coding/jarvis-personalities` checkout through Discord, with a slash command
that lists all versions or one personality. Every commit touching
`personas/<name>.md` produces a new major version automatically, so the current
`jarvis` history reports `v2.0.0` while `me` and `leo` report `v1.0.0`.

## Scope

- Derive each version from `git rev-list --count HEAD -- personas/<name>.md` in
  the personalities checkout (`JARVIS_PERSONALITIES_DIR` overrides), formatted
  as `v<count>.0.0`; return unavailable when git history is missing.
- Add `/version` (alias `/v`) with optional `name` choice
  (`jarvis|me|leo`); no argument lists all three, ephemeral like `/status`.
- Wire the command through `commands.json`, `applyCommand`, and `runCommand`;
  keep capability filtering (`commands` capability) and DM `!version` fallback.
- Update tests, docs, contract, smoke checklist, and plan. Update the private
  repo README version/live-wiring notes without touching persona content.

## Assumptions And Decisions

- Version is derived from committed history only; uncommitted persona edits do
  not change the reported version until committed.
- Each commit touching a persona increments the major number (`v2.0.0` ->
  `v3.0.0`) with minor/patch at zero; existing history makes `jarvis` `v2.0.0`.
- Missing git checkout or zero touching commits reports `unavailable`.
- Preserve pre-existing dirty/untracked linux-config work; stage only intended
  files.

## Checklist

- [x] Add RED tests for version derivation and `/version` command behavior.
- [x] Implement version derivation and command in bridge/commands.json.
- [x] Update setup-server command test, docs, contract, smoke tests.
- [x] Update private repo README version/live-wiring notes.
- [x] Run Bun and Python tests, apply managed files live, verify Jarvis/Discord
  command registration, commit/fetch-rebase/push intended changes only.

## Risks And Rollback

- Git lookup runs per `/version` invocation; failure is fail-safe to
  `unavailable` without affecting chat state.
- Existing dirty linux-config files (`docs/smoke-tests.md`, untracked `docs/*`,
  `cap-*`, `os`, `subprocess`, `sys`, tailscale/twitter files) stay untouched.
- Rollback: revert bridge/commands/docs/test/plan commit and private README doc
  commit; versions are read-only derived data with no state migration.

## Verification

- `cd dot_local/share/jarvis && bun test` -> 247 pass, 1 skip, 0 fail.
- `python3 -m unittest tests/test_kevin_dialogue.py` -> 15 tests OK.
- Applied managed files live via scoped `chezmoi apply`; `jarvis restart &&
  jarvis doctor --plain` -> 20/20 OK; journal shows `synced 28 commands` (was
  26), confirming `/version` and `/v` registration.
- Live check `personalityVersions()` -> `{"jarvis":"v2.0.0","me":"v1.0.0","leo":"v1.0.0"}`.
