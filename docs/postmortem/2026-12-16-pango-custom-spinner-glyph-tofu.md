# Pango titlebar renders custom spinner glyphs as hex boxes

## Symptom

After switching the OpenCode title spinner to custom supplementary-private-use
code points (`U+FFF00`–`U+FFF03`) and installing the bundled `Hack Square
Spinner Bold` font, live OC titlebars showed missing-glyph hex boxes (for
example `0FFF01`) instead of outlined squares with a moving filled inner
square. The live window title itself carried the intended code points.

## Impact

The spinner was unreadable in the i3 titlebar; the titlebar font-size increase
continued to work. No files were lost.

## Evidence

- Live i3 tree titles contained `OC | U+FFF01 ...` and `OC | U+FFF02 ...`;
  i3 titlebar decorations were 46px high.
- A fresh `pango-view` process with `Hack Nerd Font Mono Bold 46px` and
  `U+FFF01` rendered the custom outlined-square glyph.
- `fc-match` for `Hack Nerd Font Mono` regular, bold, and monospace queries
  resolved `U+FFF00`–`U+FFF03` to
  `Hack Square Spinner | Bold | ~/.local/share/fonts/HackSquareSpinner-Bold.ttf`.
- The installed and tracked font bytes matched after `fc-cache`; however, the
  long-running live i3 process started Dec 12, before the font was installed on
  Dec 16.
- An isolated Xvfb i3 started after the font was installed rendered the custom
  glyph for a title containing `U+FFF01`.
- Postmortem-memory lookup query `missing glyph Pango custom font fontconfig`
  returned no applicable prior incident; the closest match was unrelated
  LibreOffice cell-style naming. A broader `font install restart stale process`
  lookup returned no existing font-restart guidance.
- `DISPLAY=:1 i3-msg restart` kept i3 PID 4765 while reinitializing its
  decoration state; the same three live OC titles then rendered the outlined
  square and filled inner square in the 46px titlebar, with no hex boxes.
  `i3 -C -c ~/.config/i3/config` exited 0.

## Root cause

The long-running i3 process retained Pango/fontconfig titlebar state from
before the custom font was installed. Installing the font and running
`fc-cache` made the glyph available to fresh processes (`pango-view` and a new
i3), but did not refresh the already-running i3 decoration state. Because the
title strings carried the intended `U+FFF` code points, the hex `0FFF01` box
was Pango's missing-glyph fallback in i3's titlebar, not a Kitty or plugin
encoding fault.

## Status and verification

Resolved as a documented activation requirement for this deployment. The
documentation and smoke test now say that after installing
`HackSquareSpinner-Bold.ttf` and running `fc-cache -f ~/.local/share/fonts`,
restart i3 with `i3-msg restart` so its Pango titlebar state loads the font.
Live verification after `i3-msg restart`: all three OC titlebars showed the
custom spinner glyph and the expected 46px height.

## Remaining limits

This was an activation/state issue, not a defect in the custom font or plugin;
no code path can retroactively refresh Pango's cached font state in an
untouched i3 process without restarting i3. Existing Kitty windows refresh
titlebar text automatically because the plugin updates the X11 window title.
The focused spinner/font tests remain the code-level check; the live check
covers current i3 titlebar rendering only.

## Learning record

- Lookup queries: `missing glyph Pango custom font fontconfig` (no applicable
  match) and `font install restart stale process` (no applicable match).
- Report: `docs/postmortem/2026-12-16-pango-custom-spinner-glyph-tofu.md`.
- Finding: `local-custom-font-window-manager-restart` in
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`.
- Status/evidence scope: `verified_fix`, root-cause confidence `confirmed`,
  verification scope `runtime` (live i3 titlebar after `i3-msg restart`).
- Tracked edits: this report, README titlebar/spinner instructions, smoke-test
  action, operational-drift reference, and `sources.json`.
- Targeted check: run `postmortem_memory.py check --postmortem` on this report.
