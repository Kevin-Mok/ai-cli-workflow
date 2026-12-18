# Jarvis: Discord resume command opens completed session

Purpose: make the resume command Jarvis posts in Discord reopen the existing
harness session in its interactive UI, showing the completed turn, without
sending a new `continue` prompt that starts more agent work.

## Context

- `dot_local/share/jarvis/bridge.ts` builds the resume command in
  `resumeCommand()`, used by turn replies and `wsg` check-ins.
- OpenCode currently gets `opencode run -s <id> -m ... "continue"`, which is
  headless and starts a fresh assistant turn.
- Verified live: `opencode -s <id>` in the session workdir opens the TUI on the
  completed session and adds no messages to the session.
- Protected pre-existing dirty work: `README.md`, `data/usage-history.json`,
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`,
  `dot_agents/skills/postmortem-memory/sources.json`,
  `dot_config/opencode/opencode.json`, `dot_local/bin/executable_ai-pace`,
  `scripts/executable_volmix`, `tests/test_ai_pace_lanes.py`, and untracked
  `docs/postmortem/2026-12-17-ai-pace-free-tokens-hidden.md`. Do not stage.

## Decisions

- OpenCode resume command becomes
  `cd <workdir> && opencode -s <sessionId>`.
- Claude (`claude --resume <id>`) and other harness commands stay unchanged.
- The command reopens the session only; it must not include `run` or
  `"continue"`.

## Checklist

- [x] Record protected dirty state.
- [x] Add failing unit and e2e expectations for the new OpenCode command.
- [x] Implement the minimal `resumeCommand()` change.
- [x] Update `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`, and `contract.md`.
- [x] Run focused and full tests, live probes, refresh-config, and restart.
- [x] Commit only task files and push.

## Risks and rollback

- Opening the TUI requires an interactive terminal, which is the intended
  copy-paste use. Revert the commit to restore `opencode run ... "continue"`.

## Verification

- RED: new expectations failed before implementation (5 fail, 101 pass, 106
  tests; received old `opencode run ... "continue"` commands).
- GREEN: `cd dot_local/share/jarvis && bun test`: 106 pass, 0 fail, 434
  expects across 5 files.
- `bash tests/scripts/executable_jarvis_test.sh`: all launcher tests passed.
- `jarvis test opencode --plain`: STATUS PASS, RESUMED yes, EDIT allowed,
  SUDO denied.
- `jarvis test claude --plain`: STATUS PASS, RESUMED yes, EDIT allowed,
  SUDO denied.
- Manual `tmux` run of `cd /home/kevin/.local/state/jarvis/home && opencode -s
  ses_d795c6f23ffeNVmEb2TI2yTc3p` showed the completed turn and left session
  message count unchanged (`before=39 after=39`).
- `fish -ic refresh-config`: REFRESH COMPLETE. Live
  `~/.local/share/jarvis/bridge.ts` contains `opencode -s`.
- `jarvis restart`: service active, bridge online at 21:06:33, 22+2 commands
  synced. `jarvis status`: state active, guild 1582831201968980202.

## Review notes

- Scope is limited to the OpenCode resume command and its docs/tests. Claude
  and generic harness resume commands are unchanged.
- Old resume messages already posted in Discord keep the old `continue`
  command; turns posted after the live restart use `opencode -s <id>`.
- Rollback: revert this commit and run `refresh-config` + `jarvis restart`.
