# Jarvis personalities channel and dialogue server selector

## Scope

- Enable the existing Jarvis personality feature set in the Jarvis server
  `#personalities` channel (`1584594448732393673`): channel allowlist plus a
  channel policy with `remind`, `commands`, `agent`, `approvals`, and
  `group-chat`. Slash commands `/personality` and `/version` are already
  registered guild-wide for the Jarvis and hevin servers; the channel policy
  grants `commands` there. `group-chat` takes precedence over private `chat`
  when both are listed, so only `group-chat` is configured to avoid the
  startup conflict warning.
- Add a `--server NAME` option to `kevin-dialogue` that selects a destination
  channel from the private `~/.config/jarvis/kevin-dialogue.json` `servers`
  map (`{"jarvis": "<id-or-name>", "hevin": "<id-or-name>"}`). Precedence:
  `--channel` > `--server` > `JARVIS_KEVIN_CHANNEL` > config `channel`.

## Assumptions and decisions

- Live `access.json` and `kevin-dialogue.json` are machine-local, mode 0600,
  never committed; backups are created before editing.
- Server lookup is case-insensitive and fails actionably with the configured
  server list when the name is missing or the `servers` map is empty.
- `--json` reports the selected `server` name (or `null`) alongside
  `channel_id`, personalities, versions, topics, and messages.
- `--dry-run` still never needs a token or resolves a channel id; it validates
  the requested `--server` name and reports it.

## Checklist

- [x] Add RED tests in `tests/test_kevin_dialogue.py` for server selection,
  `--channel` override, unknown server errors, and dry-run JSON.
- [x] Implement `--server` and `servers` config loading/validation in
  `dot_local/bin/executable_kevin-dialogue`.
- [x] Update `docs/jarvis.md`, `docs/smoke-tests.md`,
  `docs/jarvis-smoke-tests.md`, and `dot_local/share/jarvis/contract.md`.
- [x] Update live private `access.json` (channel allowlist + policy) and
  `kevin-dialogue.json` (`servers` map), then scoped `chezmoi apply` for the
  script and contract.
- [x] Verify focused tests, live dry-runs for both servers, Discord command
  registration, and bridge restart/reload state.
- [x] Commit intended files only and push via fetch-rebase-push.

## Follow-up

- [x] Default `kevin-dialogue` speakers load the latest tagged personality
  version (`personas/<name>/v...`) rather than untagged working-tree edits;
  personas with no tags still fall back to the checkout/config file, and the
  legacy explicit persona file override stays file-based. Covered by
  `test_default_uses_latest_tagged_version_not_untagged_edits`.
- [x] Expand the default random topic pool to well-known 2010-2026 popular Gen Z
  memes, spanning early-2010s classics through 2026-era slang, while keeping
  the no-repeat 0600 topic state behavior.

## Alias

- [x] Install `personality-talk` as a symlink alias for `kevin-dialogue`
  (`dot_local/bin/symlink_personality-talk`) so both command names run the same
  script with identical flags, config, defaults, and output.

## Verification

- RED: `python3 -m unittest tests/test_kevin_dialogue.py` failed with
  `unrecognized arguments: --server` and missing `server` JSON field.
- GREEN: `python3 -m unittest tests/test_kevin_dialogue.py` passes 28 tests.
- Live: `kevin-dialogue --dry-run --server jarvis --messages 2 --topic smoke --json`
  and `--server hevin` exit 0; Discord guild command listings include
  `personality`, `p`, and `version`; installed script and contract match source.
- Live unknown server: `kevin-dialogue --dry-run --server nope ...` exits 1 with
  the configured server list (`hevin, jarvis`).
- Bridge: `systemctl --user is-active jarvis-bridge.service` returns `active`
  after `jarvis restart`; live `access.json` carries the `#personalities`
  channel allowlist entry and policy.
- Jarvis Bun suite: `bun test` in `dot_local/share/jarvis` passes 262 tests
  (1 skipped). Installed script matches source after scoped `chezmoi apply`.
