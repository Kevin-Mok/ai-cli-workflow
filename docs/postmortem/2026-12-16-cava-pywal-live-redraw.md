# cava palette watcher did not visibly update on i3 wallpaper changes

## Symptom

Running `cava` did not appear to change bar colors after an i3 wallpaper
shortcut rewrote the pywal palette, despite the watcher added in
`dot_local/bin/executable_cava`.

## Evidence

- `ps` showed two long-running `cava` processes started at 16:05 and 16:17,
  before the watcher was deployed at 16:36; one newer process started 16:38.
- `~/.cache/wal/colors.json` was rewritten at 16:38:14 with a new palette.
- The watcher detected file signature changes in unit tests, but `draw()` only
  calls `stdscr.erase()` and redraws cells with the same curses color-pair IDs.
- Redefining `curses.init_pair` does not change the pair ID stored in each
  cell, so ncurses sees identical logical cells and skips terminal output for
  unchanged positions.

- After restarting cava, switching wallpapers still did not visibly change
  colors. `~/.cache/wal/colors.json` `color1`–`color6` were identical for
  `city-lights` and `c4d-black-rainbow` because `pywal-readable` replaces them
  with nearly constant readable semantic accents. Raw wallpaper-specific
  palettes were present in `~/.cache/wal/schemes/`.

## Root cause

Two independent causes: the palette watcher redefined color-pair definitions
without forcing curses to repaint the screen (and pre-deploy processes held old
code), then the repaired palette source itself kept `color1`–`color6` visually
static across wallpapers.

## Resolution

- Force a full repaint (`stdscr.clearok(True)`) whenever the palette is
  reloaded by the watcher or `r`.
- Resolve the matching raw pywal scheme cache entry for the active wallpaper
  and use its `color1`–`color6`; fall back to repaired `colors.json` accents
  and then the legacy defaults.
- Existing pre-deploy `cava` processes must be restarted once to load the
  watcher/raw-scheme code; after that, i3 wallpaper changes update colors live.

## Status

Verified: 17 cava tests pass, including repaint, raw-scheme selection, fallback,
and wallpaper-switch watcher tests. Live `load_pywal_stops()` returned the
vivid raw `c4d-black-rainbow` palette. Existing cava processes require a
restart to load the updated code.
