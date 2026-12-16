# Jarvis per-guild capabilities

## Purpose

Restrict Jarvis in the `hevin` guild (`430798446723727367`) to reminders only,
while the PC `Jarvis` guild (`1582831201968980202`) keeps full agent, command,
approval, and reminder behavior. Policy must extend to future capabilities and
guilds without hardcoding guild IDs in the bridge.

## Context And Scope

- `dot_local/share/jarvis/bridge.ts` currently authorizes only by owner plus
  `access.json.channels`; every allowed channel can run commands, approvals,
  and agent turns.
- `dot_local/share/jarvis/contract.md` and `docs/jarvis.md` define config and
  operator behavior.
- Live `~/.config/jarvis/access.json` includes hevin `#jarvis`
  (`1582846931049128007`); `channels.json` maps it to full opencode defaults.
- Scope: add optional `policies.guilds` / `policies.channels` capability
  policy, enforce in message and interaction handlers, document, test, apply
  live config, restart bridge, run live probes.

## Decisions And Assumptions

- Capabilities: `remind`, `commands`, `agent`, `approvals`.
- `access.json.policies` shape:
  `{"guilds": {"<guildId>": {"capabilities": [...]}}, "channels": {"<channelId>": {"capabilities": [...]}}}`.
- Resolution precedence: channel policy (thread id, then parent channel id)
  over guild policy over default all capabilities. Unknown capability names
  are ignored; explicit empty/invalid policy list denies all capabilities.
- Command mapping: `remind` needs `remind`; `approve`/`deny` need `approvals`;
  all other commands need `commands`. Plain messages need `agent`.
- Disallowed requests are ignored or refused without spawning agents,
  approving actions, or running non-reminder commands.
- Existing config without `policies` keeps full behavior for backwards
  compatibility; live config explicitly marks hevin reminders-only and PC
  guild full.
- Pre-existing dirty worktree belongs to other work; stage only this task's
  files.

## Checklist

- [x] Add RED tests for capability resolution, command mapping, and removal of
  full control in hevin.
- [x] Implement policy helpers and gate message/interaction handlers.
- [x] Update `contract.md`, `docs/jarvis.md`, and smoke-test notes.
- [x] Run `bun test` in `dot_local/share/jarvis`.
- [x] Update live `~/.config/jarvis/access.json`, apply source via `rf`,
  restart bridge, and run `jarvis test claude`, `jarvis test opencode`, and
  `jarvis doctor --plain`.
- [x] Commit and push only task changes, preserving unrelated dirty files.

## Risks And Rollback

- Risk: policy typo silently grants full access on missing entry. Live config
  sets both guilds explicitly and tests cover configured deny.
- Risk: existing allowed channels rely on default full. Documented and
  preserved.
- Rollback: remove `policies` from `access.json` and restart bridge, or revert
  the source commit.

## Verification Evidence

- RED: `bun test bridge.test.ts` failed with `Export named 'capabilitiesFor'
  not found`.
- GREEN: `cd dot_local/share/jarvis && bun test` -> 88 pass, 0 fail, 340
  expect calls across 4 files.
- Live config resolution script: `hevin ["remind"] remind true status false
  agent false`; `pc ["agent","approvals","commands","remind"] ... agent true`.
- `fish -lc refresh-config` -> `REFRESH COMPLETE`; installed bridge matches
  source.
- `jarvis restart` + `jarvis doctor --plain` -> all 18 checks passed.
- `jarvis test claude --plain` -> PASS, resumed yes, edit allowed, sudo denied.
- `jarvis test opencode --plain` -> PASS, resumed yes, edit allowed, sudo
  denied.
- Journal shows `jarvis bridge online` after restart.
- Follow-up: policy guilds now sync slash commands on bridge startup, filtered
  by capabilities; restricted guilds omit admin-only visibility. Added
  `buildCommands(..., { adminOnly:false })` test and 89->90 tests pass.
- Live Discord API check: hevin guild commands show `remind` and `r` only,
  without `default_member_permissions: "8"`; PC guild keeps its full set.
- Bridge startup journal: `synced 22 commands to guild
  1582831201968980202` and `synced 2 commands to guild 430798446723727367`.
- Re-ran `jarvis doctor --plain` (18/18) and both live probes (PASS) after the
  command-sync change.
