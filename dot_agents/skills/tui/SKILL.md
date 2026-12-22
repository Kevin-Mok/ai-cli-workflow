---
name: tui
description: Use whenever asked to make, build, change, review or debug a TUI, terminal UI, interactive terminal app or full-screen dashboard; builds it with OpenTUI from a tested starter.
---

# TUI

Build terminal UIs with [OpenTUI](https://github.com/anomalyco/opentui). Keep
another toolkit only when the project already uses one or its language rules
OpenTUI out (it has TypeScript, React, Solid and Rust APIs). For output that
scrolls past and exits, use `cli-output` instead.

## Workflow

1. Name the main job, the data source and the 3-5 actions used most. Pick the
   layout from the table below.
2. New app: copy `assets/starter/` from this skill, replace `data.ts`, then
   reshape `app.tsx`. It already has the TTY fallback, `--json`, theme, filter,
   help, resize, stale-request guard and tests. Existing app: match its binding
   and OpenTUI version.
3. Look up each component before using it. OpenTUI is 0.x and its API moves, so
   read the docs for the installed version, not memory:
   `https://raw.githubusercontent.com/anomalyco/opentui/v<version>/packages/web/src/content/docs/<path>.mdx`.
   Start at `components/overview`; also `bindings/react`, `core-concepts/keyboard`,
   `core-concepts/interaction`, `core-concepts/lifecycle` and
   `test-and-debug/troubleshooting`.
4. Run the checks under Verify before claiming it works.

## Layout

| Job | Layout |
| --- | --- |
| Browse items and act on them | List with a detail pane; list only when narrow |
| Watch live values | Fixed panels, most important top left |
| Drill through levels | One view at a time, breadcrumb, Esc goes back |
| Ask a few questions | Inline prompts, not a full-screen app |

Use the cells you have: no gaps between panels, little padding, borders only
where they separate something. Panels keep their place, because users navigate
by position.

## Behaviour

- **Keyboard first.** Every action has a key; the mouse is extra. Use arrows and
  `j`/`k`, `/` filter, `?` help, Tab between panes, Enter open, Esc back, `q`
  quit. Never require an F-key.
- **Typing wins.** While an input has focus, single-letter shortcuts are off.
- **Show the keys.** The footer lists the few keys that work right now and
  changes with the mode. `?` lists every key for the current view.
- **Focus is visible** without colour: a marker, border change or reverse video.
  Never let colour alone carry a state; pair it with a word or symbol.
- **Follow the user's theme.** Use palette slots (`RGBA.fromIndex`) and
  `RGBA.defaultForeground()`. Component defaults such as `#FFFFFF` text vanish on
  a light terminal, so set every colour prop on `select` and `input`.
- **Never block.** Load in the background, keep the old data on screen while
  refreshing, and drop responses that arrive out of order.
- **Refresh keeps the place.** Track selection by id, not index.
- **Design each state:** loading, empty, no match, error with the next step, and
  terminal too small.
- **Confirm destructive actions** by naming the target. Quit asks only when work
  would be lost.
- **Keep it scriptable.** The same data is available through `--json` and
  `--plain`, and without a terminal the app prints instead of opening.

## OpenTUI traps

- Needs Bun 1.3.14 or later, or Node 26.4 with `--experimental-ffi`. Check
  `bun --version`; ask before upgrading the user's Bun.
- Load the UI through one dynamic import. Importing `@opentui/core` and
  `@opentui/react` in parallel crashed 9 of 12 starts on Bun 1.3.6 with
  `Cannot access 'TextNodeRenderable' before initialization`.
- Quit with `renderer.destroy()` then `await renderer.closed`. A bare `process.exit()`
  can cut off terminal restoration. Await `renderer.suspend()` before opening
  `$EDITOR`, then `resume()`.
- OpenTUI ignores `NO_COLOR`, and Tab does not move focus by itself. The app
  handles both.
- Global key handlers run before the focused component. Call
  `key.preventDefault()` on a key that opens an input, or the input receives it.
- `<input>` cannot mask text, so do not use it for secrets.
- Do not write to stdout or stderr while the UI is open; it corrupts the screen.

## Verify

1. `bun run typecheck && bun test`. Cover the main action, typing in an input,
   each error state and a resize. In React tests, mount and press keys inside
   `act()`, but call `renderer.destroy()` outside it, or later tests render blank.
2. Drive the real app with fake data. Test renderers miss startup and exit bugs:

   ```bash
   T="tmux -L tui-check"
   $T new -d -s t -x 100 -y 30 "bash --norc"
   $T send-keys -t t "bun cli.ts" Enter; sleep 2; $T capture-pane -p -t t
   $T send-keys -t t j; sleep 0.5; $T capture-pane -p -t t
   $T resize-window -t t -x 60 -y 20; sleep 0.5; $T capture-pane -p -t t
   $T send-keys -t t q; sleep 1; $T send-keys -t t "stty -a" Enter; sleep 0.5
   $T capture-pane -p -t t   # expect "icanon" and "echo" without a leading "-"
   $T kill-server
   ```

   Pause after sending Escape: Escape and the next key sent together read as Alt.
3. Check `bun cli.ts | cat`, `--json`, and one run with `NO_COLOR=1`.
