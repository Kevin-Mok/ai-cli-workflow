# OpenCode Kitty Title Spinner Plan

Add an OpenCode TUI plugin that animates the terminal title with OpenCode's
built-in `block-soft-slide` work spinner while the active session is busy.

## Scope

- New chezmoi-managed package `dot_config/opencode/plugins/title-spinner/`.
- `dot_config/opencode/cli.json` loads `./plugins/title-spinner` beside `./plugins/statusline`.
- No server plugin, no Kitty remote control, no writes to session data.
- Preserve the built-in title format: home `OpenCode`, plugin `OC | <name>`,
  session `OC | <title>` (40-char truncation), and default/untitled `OpenCode`.

## Decisions

- Busy means active route session has `session.status(id) === "running"` or a
  pending item whose `type !== "synthetic"`, matching OpenCode's own footer.
- Busy title inserts the spinner glyph after `OC | `:
  `OC | <glyph> <title>`; fallback titles without the prefix render
  `<glyph> <title>`. Idle restores the exact built-in title.
- Spinner rotates `U+25F0`/`U+25F3`/`U+25F2`/`U+25F1` quarter-square frames at
  100 ms, a white dot circling clockwise around a square. OpenCode's own
  `U+1FBE6`/`U+1FBE7` code points are absent from Hack Nerd Font Mono, so
  Kitty/i3 fall back to a tiny Unifont glyph that reads as a black box in the
  title; the quadrant frames render in Hack at full size.
- Reactive Solid effect reads `context.ui.router.current()`,
  `context.data.session.get(id)?.title`,
  `context.data.session.status(id)`, and `context.data.session.pending.list(id)`.
- Timer and effect cleanup run from the plugin disposer.

## Checklist

- [x] Write `tests/test_opencode_title_spinner.py` (RED first).
- [x] Add `src/title.ts` pure helpers and `src/tui.ts` plugin.
- [x] Add package metadata and register plugin in `cli.json`.
- [x] Document behavior in README and smoke tests.
- [x] Run focused tests and type/syntax check.
- [x] Apply targeted `chezmoi apply`; verify live Kitty title busy/idle behavior.
- [x] Record verification evidence and final diff stat.

## Verification

- `python3 -m unittest tests.test_opencode_title_spinner`: 6 tests, OK.
- `tsc --noEmit` on `src/tui.ts` and `src/title.ts`: only missing runtime
  module declarations (`@opencode/plugin/tui`, `solid-js`); no syntax errors.
- Live standalone OpenCode TUI in tmux (`opencode --standalone`): observed
  `OpenCode` idle, `OC | <U+1FBE6/U+1FBE7> Reply with OK only` while busy
  (500 ms frame flips), and idle restore `OC | Reply with OK only`.
- `~/.local/share/opencode/log/opencode.log`: `title-spinner.cli` setup and
  cleanup completed with no errors.
- 2026-12-16 follow-up: OpenCode's `U+1FBE6`/`U+1FBE7` are missing from Hack
  Nerd Font Mono, so the title glyph rendered as a small black fallback box in
  Kitty/i3. Frames switched to `U+258C`/`U+2590`; `python3 -m unittest
  tests.test_opencode_title_spinner`: 6 tests OK after observing RED.
- Re-applied after removing title write deduplication so a built-in base-title
  write cannot suppress the next spinner frame; repo/live files match
  (`LIVE_MATCH`).
- 2026-12-16 follow-up 2: half blocks still read as dark bars. Frames switched
  to Hack-supported `U+25F0`–`U+25F3` rotating quadrants (white dot in a
  square); `python3 -m unittest tests.test_opencode_title_spinner`: 6 tests OK.
- 2026-12-16 follow-up 3: only the quadrant glyphs are kept. Live Kitty
  verification via `kitty @ ls` on the running TUI: title
  `OC | ◰ Kitty OC spinner test`; a 3 s sample recorded distinct frames
  `◰ ◳ ◲ ◱` rotating clockwise at about 100 ms with no gap or missing-glyph
  box, in both the window and tab title. `fc-match Hack Nerd Font Mono`
  resolves to `HackNerdFontMono-Regular.ttf`, whose cmap covers `U+25F0`–`U+25F3`.
  `~/.local/share/opencode/log/*.log` shows `title-spinner.cli` setup and
  cleanup with no errors.

## Rollback

Remove `./plugins/title-spinner` from `cli.json` and the package directory, then
re-apply with `chezmoi apply`.
