# Enlarge i3 titlebar font and add live size keys

Make Kitty's i3 titlebar large enough to read the OpenCode/Codex spinner on the
4K display, and add i3 shortcuts that tune the global titlebar font in roughly
2px steps at the current 135 DPI.

## Scope and decisions

- The i3 titlebar font is the single top-level `font pango:$sb_font <points>`
  line in `dot_config/i3/config.tmpl` (currently 11 points). Live
  `~/.config/i3/config` is unmanaged and has local additions, so only the
  corresponding line and new bindings may be merged there.
- At Xft.dpi=135, 1 point is 1.875px. A real i3 4.23 Xvfb probe showed
  11pt→30px, 12pt→32px, …, 18pt→44px; the first step from 11pt is exactly 2px.
- Set the tracked/live default to 17 points (42px titlebar height, +12px).
- Add `scripts/executable_i3-titlebar-font` with `up`, `down`, `reset`, and an
  explicit point-size argument. `up`/`down` change by 1 point; `reset` returns
  to the tracked default of 17 points. The script edits only the unique
  top-level `font pango:` line, validates the candidate with `i3 -C`, atomically
  replaces the config, and reloads i3 unless `--no-reload` is passed for tests.
- Bind in both the template and live config, next to the Kitty opacity keys:
  `$mod+period` (up), `$mod+comma` (down), `$mod+Shift+t` (reset). No existing
  binding conflicts.
- Non-goals: per-output titlebar fonts (i3 exposes only one global titlebar
  font), bar font changes, DPI changes, Kitty terminal font changes.

## Protected state and rollback

Existing dirty files in the workspace are unrelated and must be preserved.
Rollback: restore `font pango:$sb_font 11` in the template and live config,
remove the new bindings/script/tests/docs, run `refresh-config`, reload i3, and
delete the pre-existing plan-independent files if any were added by this task.
For a live-only rollback run `~/scripts/i3-titlebar-font set 11`.

## Ordered work

- [x] Capture RED test for the script and template/bindings contract.
- [x] Implement `scripts/executable_i3-titlebar-font`.
- [x] Update template font, add bindings, update README and smoke tests.
- [x] Run focused tests (GREEN) and relevant regression checks.
- [x] Run `fish -c refresh-config`; merge only the font line and bindings into
      live `~/.config/i3/config`; set live font to 17 points through the script.
- [x] Validate live `i3 -C -c ~/.config/i3/config`, reload once if needed, and
      verify IPC titlebar geometry and unchanged bar fonts.
- [x] Record final evidence, diff summary, and remaining limits.

## Verification

- `python3 -m unittest tests/test_i3_titlebar_font.py`
- `fish -c refresh-config`
- `i3 -C -c ~/.config/i3/config`
- Run `~/scripts/i3-titlebar-font up`, `down`, `reset` and inspect the
  notification and titlebar height via `i3-msg -t get_tree`.
- `git diff --check` on scoped files and compare live/template font lines.

## Progress and evidence

Initial state captured: pre-existing dirty work preserved; live font is
`font pango:$sb_font 11` at line 176; template line 211 is identical. i3 4.23
is running on `DISPLAY=:1` with `loaded_config_file_name` pointing at the live
file. Xft.dpi is 135.

## 2026-12-16 follow-up: about 3px more

- User requested roughly 3px more titlebar height after the 17pt/42px
  default. A Pango/i3 Xvfb probe showed 17→42px, 18→44px, 18.1–18.7→46px,
  19→48px, and 19.5–20→48px; 45px is not an achievable rounded height.
- Set the tracked/live default and script reset target to 18.5 points (46px,
  +4px; nearest achievable size to +3px). One-point steps remain 1pt, yielding
  44/48px around the default, and bar fonts remain unchanged.
- Updated `dot_config/i3/config.tmpl`, live `~/.config/i3/config`,
  `scripts/executable_i3-titlebar-font`, README, smoke tests, and tests.
- Focused tests pass: `python3 -m unittest tests.test_i3_titlebar_font` 5/5
  (combined with spinner suite: 12/12). `i3 -C -c ~/.config/i3/config` exits 0
  with the same pre-existing wheel command deprecation lines.
- Live IPC confirms new/re-laid-out windows use 46px decorations; older windows
  retained 42px until relaid out. `refresh-config` completed with
  `✅ REFRESH COMPLETE`, and live/template font lines are both 18.5.

## Review notes

- `python3 -m unittest tests/test_i3_titlebar_font.py` passes 5/5; script deploys
  byte-identical to `~/scripts/i3-titlebar-font` and `bash -n` is clean.
- `fish -c refresh-config` completed with `✅ REFRESH COMPLETE`.
- Live config line 176 and template line 212 are both `font pango:$sb_font 17`.
  `i3 -C -c ~/.config/i3/config` exits 0 (6 pre-existing deprecation lines).
- On DP-2 workspace 1 (4K display), live titlebar `deco_rect.height` measured
  42px at 17pt, 44px at 18pt via `up`, and returned to 42px via `down`.
- Bar configs remain `pango:Hack Nerd Font Mono Bold 35.6` (HDMI-0),
  `30` (DVI-D-0), and `46.2667` (DP-2).
- Some older (non-4K) windows kept the old 30px decoration until recreated or
  re-laid out; the new font applies to newly rendered titlebars. No layout or
  focus change was triggered by reload.
- Existing unrelated workspace changes and pre-existing test failures
  (`test_desktop_display_layout.sh` missing `4k_status` assertion;
  `test_cli_emoji_shell.py` path with spaces) were left untouched.
