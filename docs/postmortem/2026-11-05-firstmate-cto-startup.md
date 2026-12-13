# Firstmate CTO master startup

Track the live launcher failure, preserve the existing fleet, and verify the
real tmux/Codex boundary before reporting the control room as ready.

## Symptom and impact

On 2026-11-05, after 18 focused fixture tests passed, the approved live command
`python3 scripts/executable_firstmate-cto start` exited 2. Its `tmux new-session`
step returned successfully, but the following ownership marker failed:
`tmux set-option ... no such session: =cto-master`.
The master is not yet verified usable. Existing Firstmate workers were not
stopped, restarted or steered by the launcher.

## Root cause

The session remained alive. Installed tmux 3.4 parses `set-option` and
`show-options` targets as `target-pane`; the launch code incorrectly reused the
`target-session` selector `=cto-master` without a colon. The earlier fake tmux
accepted every option target and could not expose this grammar difference.
An independent local-man interpretation initially suggested a socket mismatch;
the real isolated-server reproducer disproved that explanation.

## Resolution and verification

The launcher now resolves exact names to stable tmux session IDs. Creation
captures the ID through `new-session -P -F '#{session_id}'`; session/pane contexts
use the ID with a trailing colon and attachment uses the ID itself. Foreign or
unmarked sessions are still refused. An owned partial launch restores only its
missing Fleet window rather than starting another Codex.

- The defining isolated real-tmux RED reproduced the exact old selector failure.
- Its corrected isolated-server case passed, then all 20 launcher tests passed
  with `FIRSTMATE_CTO_REAL_TMUX_TEST=1 python3 -B tests/test_firstmate_cto.py`
  (exit 0). The test server uses a private temporary socket, not the user's server.
- Live metadata and capture established the newly created master session was
  the intended Codex chat. An approved one-time marker repair with its verified
  session ID and trailing colon succeeded; no chat/worker was restarted.
- The fixed `start` added the missing Fleet window, exit 0. A second `start`
  reported reuse, exit 0. Live window listing showed exactly `cto` and `fleet`.
- The Fleet window rendered successive timestamped snapshots. Codex ran the
  master brief, read the registered coordinator and sent an ownership request.
  That proves startup and control-message delivery, not every future recovery.

Status: verified fix for tmux target grammar and partial-launch reuse. Existing
worker scope, branches, goals, hooks, permissions and deadlines were preserved.

## Evidence and learning

Lookup queries were `tmux new session no such session command exits Codex PATH`
and `tmux exact target set-option equals session`. Retrieved path-discovery,
terminal-rendering and old tmux-version entries did not match this selector
failure. The new finding records command-specific target grammar and isolated
real-interface testing. It does not generalize this bug into a need to restart
agents or loosen permissions. Future changes to tmux command targets must retain
the real isolated-server regression, not just the permissive fixture.
