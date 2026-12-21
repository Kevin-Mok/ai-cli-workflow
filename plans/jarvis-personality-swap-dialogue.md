# Jarvis personality version swapping and two-persona dialogue

## Purpose And Outcome

Let Kevin select a historical version of any personality for mention chat and
let `kevin-dialogue` choose two personalities with independent versions. Slash
options use prefilled personality choices and dynamic version autocomplete.

## Scope

- Extend bridge Git helpers to list personality versions newest-first, resolve
  the commit for a version, and load the historical `personas/<name>.md` blob
  without touching the private checkout's working tree.
- Extend `/personality` (`/p`) with an optional `version` autocomplete option;
  persist `personality_version` in sessions, channel bindings, status, and chat
  conversations (including group chat), and reset conversation sessions when
  the version changes.
- Isolate versioned chat homes (`chat-home-<personality>-<version>`) and load
  the selected version's persona content per turn.
- Add `--personality-1`/`--p1`, `--personality-2`/`--p2`, `--version-1`/`--v1`,
  and `--version-2`/`--v2` to `kevin-dialogue` (defaults: `me` latest for both).
  Keep legacy `--persona`/`JARVIS_ME_PERSONA_FILE` latest-file behavior.
- Prompt both speakers with their own voice notes, keep `Kevin 1:` / `Kevin 2:`
  labels, and include selected personalities/versions in `--json` output.
- Update tests, docs, contract, smoke checklist, private repo README, then
  apply live, restart Jarvis, verify, commit/fetch-rebase/push intended files.

## Assumptions And Decisions

- Version identifiers are explicit manual tags
  `personas/<name>/v<major>.<minor>.<patch>`; commits never bump versions.
  Historical content is read with
  `git show personas/<name>/<version>:personas/<name>.md`.
- Omitting a version selects the current latest file (including file/env
  overrides), preserving existing behavior.
- Slash command `/personality name` has prefilled `jarvis|me|leo` choices;
  its optional `version` option uses autocomplete and accepts exact version ids.
- No new Discord slash command is added for dialogue; the existing CLI command
  is extended directly.
- Pre-existing dirty/untracked linux-config files stay untouched.

## Checklist

- [x] Add RED tests for version history/content, `/personality` version
  swapping, autocomplete choices, chat version isolation, and two-persona
  dialogue CLI behavior.
- [x] Implement bridge version resolution, command wiring, persistence, and
  autocomplete handling.
- [x] Extend `kevin-dialogue` flags, version loading, prompt, and JSON output.
- [x] Update setup-server test, docs, contract, smoke checklist, private README.
- [x] Run Bun/Python suites, apply managed files live, verify Jarvis/Discord
  registration, commit/fetch-rebase/push intended changes only.

## Verification

- `bun test bridge.test.ts chat.test.ts group-chat.test.ts setup-server.test.ts`:
  133 pass, 0 fail.
- `python3 -m unittest tests/test_kevin_dialogue.py`: 18 tests OK.
- `bun test` in `dot_local/share/jarvis`: 251 pass, 1 skip, 0 fail across 12
  files.
- `chezmoi apply` synced the five managed files live; `jarvis restart` logged
  `jarvis bridge online` and command sync for both guilds (28 and 24 commands).
- `jarvis test claude --plain` and `jarvis test opencode --plain`: PASS.

## Risks And Rollback

- Historical reads require git history in the private checkout; missing history
  returns an actionable error/unavailable state without mutating files.
- Versioned chat homes add additional private state directories; existing
  unversioned homes are unchanged.
- Rollback: revert the bridge/dialogue/docs/test/plan commit and private README
  commit; pending version fields are optional and ignored when unset.
