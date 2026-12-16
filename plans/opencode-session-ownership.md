# OpenCode active session ownership

## Purpose and observable outcome

One OpenCode TUI terminal owns each active session at a time. When another
terminal opens or navigates onto a session already owned by a live TUI
process, the duplicate terminal closes instead of showing the same session.
This also covers closing an OpenCode session tab when the tab it falls back to
is already active in another terminal.

## Current context and relevant files

- OpenCode v2.5.1 shares persisted session tabs in
  `~/.local/state/opencode/latest/tui/tabs.json`, so multiple TUI processes can
  list and navigate the same sessions.
- The TUI plugin context exposes the reactive current route through
  `context.ui.router.current()` and has no `app.exit` API.
- Each TUI runs in its own process. Kitty terminals expose `KITTY_LISTEN_ON`
  and `KITTY_WINDOW_ID` to the TUI, and the repo config enables socket remote
  control (`allow_remote_control socket-only`, `listen_on unix:/tmp/kitty`).
- Existing session terminal cleanup plugin:
  `dot_config/opencode/plugins/session-terminal-cleanup/`.
- OpenCode plugin wiring: `dot_config/opencode/cli.json`.
- Kitty config: `dot_config/kitty/kitty.conf`.
- Pre-existing dirty work is protected and excluded from this change:
  `data/usage-history.json`, `docs/audio/README.md`, `docs/smoke-tests.md`
  (unrelated Cava edits), postmortem-memory files, Cava/volmix files, and
  untracked Cava/volmix plans/postmortems.

## Assumptions and decisions

- "Open session" means the session currently routed in an OpenCode TUI, not
  every session listed in the shared tab store. All TUIs share the tab list;
  only the active session is displayed and needs exclusive ownership.
- Ownership is stored per session in a local state directory using an atomic
  hard-link claim, keyed by process PID plus a random instance token. Dead,
  stale, or malformed ownership records are reclaimed.
- Closing the active tab navigates to the fallback session; the reactive route
  effect releases the closed session and checks the fallback. If another live
  terminal owns the fallback, the current terminal closes.
- Closing a duplicate terminal uses Kitty remote control
  (`close-window --match id:<KITTY_WINDOW_ID>`) when Kitty environment is
  available; non-Kitty environments terminate the duplicate TUI process.
- Ownership state is shared under
  `${XDG_STATE_HOME:-$HOME/.local/state}/opencode/session-owners`.

## Implementation checklist

- [x] Add failing unit tests for atomic ownership claims, live duplicate
  detection, stale/corrupt reclaim, release safety, Kitty close args, close
  command, plugin package export, and CLI wiring.
- [x] Add `session-ownership` OpenCode TUI plugin with pure helpers and route
  effect.
- [x] Wire `./plugins/session-ownership` in `dot_config/opencode/cli.json`.
- [x] Add scoped smoke-test documentation without committing unrelated edits.
- [x] Run focused unit tests and isolated live OpenCode/Kitty verification.
- [x] Check diff, run privacy gate, apply config, commit and push scoped work.

## Risks and edge cases

- PID reuse/crash: a live PID from another process blocks only if it matches
  the owner record; stale files from dead PIDs are reclaimed. A PID matching
  the current process is reclaimed as this same process after plugin reload.
- Initial shared tabs do not claim all tabs, only the active route.
- A duplicate TUI never claims the session before closing, so it does not steal
  ownership from the existing terminal.
- Kitty close failures are logged; fallback terminates the duplicate TUI.
- Rollback: remove `./plugins/session-ownership` from `cli.json` and delete the
  new plugin directory/tests/plan; ownership files under state dir are
  disposable runtime state.

## Verification

- RED then GREEN: `python3 -m unittest tests.test_opencode_session_ownership`
- Regression: `python3 -m unittest tests.test_opencode_session_ownership tests.test_opencode_session_terminal_cleanup tests.test_opencode_title_spinner`
- Live isolated OpenCode 2.5.1 TUI verification under `/tmp/opencode/...` with
  isolated HOME/service port and disposable Kitty window/socket; do not touch
  the main OpenCode service or existing user sessions.
- Privacy gate: `python3 scripts/executable_privacy-gate check --plain`
- Config apply: `refresh-config` (`rf`)

## Progress and evidence

- RED/GREEN unit checks: `python3 -m unittest tests.test_opencode_session_ownership tests.test_opencode_session_terminal_cleanup tests.test_opencode_title_spinner` passed 22 tests.
- Live isolated OpenCode 2.5.1 verification under `/tmp/opencode/session-ownership-home` on port 49376 (isolated HOME/XDG; main service PID 1289425 untouched):
  - Duplicate startup: first tmux TUI claimed `ses_d7f207910ffe4yVz3gW7R0ElMn` (owner PID 117052); second TUI routed to the same session exited immediately and left the original owner record unchanged.
  - Tab-close fallback: TUI owning `ses_d7f207885ffeezPN2nR45ohSMB` in a second tmux session pressed `Alt+Q`; the S2 tab closed, ownership release occurred, route fell back to S1 owned by terminal 1, and the duplicate terminal exited.
  - Kitty path: isolated Kitty window with S3 stayed alive and claimed S3; isolated Kitty window routed to owned S1 closed within ~1.5 s through its own remote-control socket, leaving S1's owner unchanged. Isolated tmux/server/Kitty processes stopped afterward.
- Docs applied live with `chezmoi apply ~/.config/opencode/cli.json ~/.config/opencode/plugins/session-ownership`.
