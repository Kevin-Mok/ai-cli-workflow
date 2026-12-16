# OpenCode session tab terminal cleanup

## Purpose and observable outcome

Closing an OpenCode (`oc`) session tab must terminate every persistent terminal
opened for that session. After the tab disappears, the terminal process is gone
and `GET /api/experimental/session/{sessionID}/terminal` returns an empty list.

## Current context and scope

- OpenCode v2.5.1 TUI stores session tabs in `context.ui.tabs` and exposes the
  reactive `tabs.list()` through the TUI plugin API.
- Built-in tab close and context-menu/mouse close paths all remove the tab from
  the reactive tabs store. They do not delete the session or its persistent
  PTYs.
- The server exposes session-scoped persistent terminals at
  `/api/experimental/session/{sessionID}/terminal` and deletion at
  `/api/experimental/persistent-pty/{ptyID}`.
- Pre-existing dirty workspace is preserved; this change only adds the plugin,
  its test, config wiring, plan, and relevant smoke-test documentation.

## Assumptions and decisions

- "Terminals open in a session" means persistent PTY terminals listed by the
  session terminal endpoint, which is the terminal surface used by the TUI.
- Interception at the keymap command only would miss tab context-menu and mouse
  close paths, so cleanup observes tab removal from `context.ui.tabs.list()`.
- Only tabs that transition from present to absent trigger cleanup; initial tab
  hydration and enabling/disabling tabs never kill terminals.
- Cleanup failures are logged, never thrown into the TUI.

## Implementation checklist

- [x] Add failing unit tests for closed-tab diffing and per-session terminal
  removal.
- [x] Add TUI plugin `session-terminal-cleanup` that watches reactive tabs and
  removes all persistent terminals for removed sessions.
- [x] Wire the plugin in `dot_config/opencode/cli.json`.
- [x] Add OpenCode smoke-test documentation.
- [x] Run unit tests and actual isolated OpenCode TUI/service verification.
- [ ] Check diff, privacy gate, and commit/push in scope.

## Risks and edge cases

- Tabs disabled: reset tracking without cleanup.
- Session deleted: server already cascades terminal deletion; cleanup is harmless.
- Reopened closed tab: terminals were intentionally killed on close.
- Async removal race: list each session once on removal and swallow individual
  remove failures so other terminals still get cleaned up.

## Verification

- `python3 -m unittest tests.test_opencode_session_terminal_cleanup`
- Real isolated OpenCode server/TUI: create session + persistent terminal, close
  session tab, verify terminal process/API entry gone.
- `python3 scripts/executable_privacy-gate check --plain` before commit.

## Progress and evidence

- Unit checks: `python3 -m unittest tests.test_opencode_session_terminal_cleanup tests.test_opencode_title_spinner` passed 11 tests.
- Live isolated OpenCode 2.5.1 verification under `/tmp/opencode/session-cleanup-home` with service on port 49375: created session `ses_d7fde04d6ffe9gvT29X4OzzyUI` and persistent terminal `pty_persistent_4030985044469852` (`sleep 300`, PID 26772), opened the session tab in tmux TUI, pressed `Alt+Q`; tab closed, terminal API returned `{"data":[]}`, no `sleep 300` process remained, and the session still existed.
- Isolated service stopped and tmux server killed afterward; main OpenCode service was not touched.
- Plan created before implementation; implementation and live verification complete. Pending commit/privacy gate.
