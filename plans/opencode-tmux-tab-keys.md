# OpenCode tmux-style tab keys

## Purpose and observable outcome

Make OpenCode CLI tabs feel like tmux windows:

- `Alt+N` / `Alt+P` switch to the next / previous session tab.
- `Alt+Q` closes the current session tab and kills that session's persistent
  terminals.
- Closing the last session tab exits OpenCode, which closes the tmux window
  that ran it.
- `Alt+P` reaches tmux again outside OpenCode: i3 no longer captures it for
  `kitty-opacity reset`.

## Current context and scope

- `dot_config/i3/config.tmpl` and the unmanaged live `~/.config/i3/config`
  bound `$mod+p` (Alt) to `scripts/kitty-opacity reset`, so tmux's
  `bind-key -n M-p previous-window` never fired.
- `dot_config/opencode/cli.json` already maps
  `session.tab.next` to `alt+n`, `session.tab.previous` to `alt+p`, and
  `session.tab.close` to `alt+q`.
- `dot_config/opencode/plugins/session-terminal-cleanup` already removes
  persistent terminals for tabs that disappear.
- OpenCode v2.6.7 plugin context exposes `context.keymap.dispatch("app.exit")`
  and the reactive `context.ui.tabs.list()`.

## Assumptions and decisions

- Keep Alt+Q as the tab-close key (tmux `M-q kill-pane` analog); the plugin
  augments it with terminal cleanup.
- "Kill session along with its tabs" is implemented as: closing a tab kills
  that session's terminals, and closing the last tab exits the CLI, which
  removes the tmux window.
- Opacity reset moves to `Alt+Shift+P` instead of disappearing so the live
  opacity testing loop in the postmortem still has a reset key.
- `.config/i3/` is ignored by chezmoi, so the live i3 config is edited directly
  after the repo template.

## Implementation checklist

- [x] Remove Alt+P from i3 and remap opacity reset to Alt+Shift+P in the
  template and live config.
- [x] Track tabs becoming empty in the cleanup plugin and dispatch `app.exit`
  after terminal cleanup completes.
- [x] Add a `closedLastTab` helper and unit coverage.
- [x] Update smoke-test documentation and this plan.
- [ ] Check diff, privacy gate, commit, and push.

## Progress and evidence

- `python3 -B -m unittest tests.test_opencode_session_terminal_cleanup -v`:
  6 tests passed, including the new `closedLastTab` cases.
- Live i3: `~/.config/i3/config` no longer contains `bindsym $mod+p`;
  `$mod+Shift+p` runs `kitty-opacity reset`, and `i3-msg reload` returned
  `{"success":true}`.
- tmux still owns the keys: `tmux list-keys -T root` shows
  `M-n next-window`, `M-p previous-window`, and `M-q kill-pane`.
- Isolated OpenCode 2.6.7 live check under `/tmp/opencode/tabkeys-home` with
  `tmux -L oc-tabkeys` and `--standalone`: two tabs opened, first `Alt+Q`
  closed one tab and left the TUI running, second `Alt+Q` exited OpenCode and
  the tmux server reported `no server running` (window closed). No
  `session-terminal-cleanup` or plugin errors appeared in the log.
- `.config/i3/` is ignored by chezmoi, so the live i3 config was edited
  directly; the OpenCode plugin was applied with scoped `chezmoi apply` because
  unrelated dirty files would otherwise be swept into `refresh-config`.

## Risks and edge cases

- Tabs disabled: the plugin resets tracking and never exits.
- Startup with zero tabs: the seed pass never exits; only a transition from
  non-empty to empty does.
- Terminal cleanup runs before exit so persistent PTYs are not orphaned by the
  server.
- `app.exit` is dispatched once; a repeated empty-tabs effect cannot loop it.

## Verification

- `python3 -B -m unittest tests.test_opencode_session_terminal_cleanup -v`
- `grep -n 'bindsym $mod+p' ~/.config/i3/config` returns nothing and
  `i3-msg reload` succeeds.
- `tmux list-keys -T root | grep 'M-p'` shows `previous-window`.
- Manual TUI check: close tabs with Alt+Q; the last close exits OpenCode and
  the tmux window disappears.
