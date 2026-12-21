# Jarvis personality versions

## Purpose And Outcome

Expose per-personality versions from the private
`~/coding/jarvis-personalities` checkout through Discord, with a slash command
that lists all versions or one personality. Versions are explicit manual Git
tags (`personas/<name>/v<major>.<minor>.<patch>`) created only when Kevin gives
a version number; commits never bump versions automatically.

## Scope

- Resolve each version from manual tags `personas/<name>/v<major>.<minor>.<patch>`
  in the personalities checkout (`JARVIS_PERSONALITIES_DIR` overrides), taking
  the highest semver tag; return unavailable when no tag or git history exists.
- Add `/version` (alias `/v`) with optional `name` choice
  (`jarvis|me|leo`); no argument lists all three, ephemeral like `/status`.
- Wire the command through `commands.json`, `applyCommand`, and `runCommand`;
  keep capability filtering (`commands` capability) and DM `!version` fallback.
- Update tests, docs, contract, smoke checklist, and plan. Update the private
  repo README version/live-wiring notes without touching persona content.

## Assumptions And Decisions

- Version is manual: editing or committing persona files never changes the
  reported version. Create a tag only when Kevin explicitly supplies the number.
- Version identifiers accept any `v<major>.<minor>.<patch>` such as `v1.1.0`;
  historical content is loaded from `git show personas/<name>/<version>:personas/<name>.md`.
- Missing git checkout or no matching tag reports `unavailable`.
- Preserve pre-existing dirty/untracked linux-config work; stage only intended
  files.

## Checklist

- [x] Add RED tests for manual tag version lookup and `/version` command behavior.
- [x] Implement manual tag lookup in bridge/commands and `kevin-dialogue`.
- [x] Update setup-server command test, docs, contract, smoke tests.
- [x] Update private repo README version/live-wiring notes.
- [x] Run Bun and Python tests, apply managed files live, verify Jarvis/Discord
  command registration, commit/fetch-rebase/push intended changes only.

## Risks And Rollback

- Tag lookup runs per `/version` invocation; failure is fail-safe to
  `unavailable` without affecting chat state.
- Existing dirty linux-config files (`docs/smoke-tests.md`, untracked `docs/*`,
  `cap-*`, `os`, `subprocess`, `sys`, tailscale/twitter files) stay untouched.
- Rollback: revert bridge/commands/docs/test/plan commit and private README doc
  commit; no version tags were created, so no snapshot state changes.

## Verification

- `cd dot_local/share/jarvis && bun test bridge.test.ts group-chat.test.ts chat.test.ts setup-server.test.ts` -> 134 pass, 0 fail.
- Full `bun test` -> 260 pass, 1 skip, 1 unrelated fail in `cap.test.ts` from pre-existing dirty cap/tweet work; untouched here.
- `python3 -B -m unittest tests/test_kevin_dialogue.py` -> 25 tests OK.
- Applied live via scoped `chezmoi apply` plus the contract versioning hunks; `jarvis restart && jarvis doctor --plain` -> all 20 checks passed; journal shows `jarvis bridge online` and synced 28 + 33 commands.
- Live `personalityVersions()` -> `{"jarvis":null,"me":null,"leo":null}` (no tags exist); live `kevin-dialogue --dry-run` succeeded with `version_1: null`.
- Gen Z `me.md` rewrite is live through the config symlink; no version tag created.
