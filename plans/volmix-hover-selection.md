# Volmix hover selection and `vlm` shortcut

Moving the mouse across the `volmix` columns should select the hovered column
without changing its volume. Keep `v` for Vesktop and map `vlm` to `volmix`.

## Context

- `scripts/executable_volmix` currently handles mouse clicks and wheel events
  only; curses motion reporting is not enabled.
- `aliases/key_aliases.tmpl` maps `v` to `vesktop` and `vlm` to `alsamixer`.
- Protected dirty state: unrelated edits and untracked files already present in
  the checkout must remain untouched.

## Decisions

- Enable `REPORT_MOUSE_POSITION` and select the hovered visible column.
- Only wheel and explicit button events alter volume; hover never does.
- Add `vlm "volmix"` through the fish-alias helper outside conditional blocks;
  leave `v "vesktop"` unchanged. Keep the helper's commented conflict.
- Update mixer docs and smoke test in the same change.

## Checklist

- [x] Capture initial dirty state and inspect mixer, tests, aliases, and docs.
- [x] Add failing tests for hover column targeting and hover-safe volume handling.
- [x] Implement motion reporting and split selection from volume actions.
- [x] Apply the `vlm` alias preview and update docs/smoke test.
- [x] Run unit tests, refresh-config, and fish abbreviation check.
- [x] Commit focused changes and push to configured upstream.

## Verification

- `python3 -m unittest tests/test_volmix.py` — RED: two missing-attribute
  errors before implementation; GREEN: 12 tests passed, exit 0.
- `python3 -m py_compile scripts/executable_volmix` — exit 0.
- PTY check loaded the mixer, patched `interactive` to no-op, and confirmed
  `ESC[?1003h` then `ESC[?1003l` occur before terminal teardown.
- `fish -c refresh-config` — exit 0, REFRESH COMPLETE.
- `scripts/executable_check-fish-abbr vlm 'volmix'` — PASS.
- `scripts/executable_check-fish-abbr v 'vesktop'` — PASS.
- `fish -n ~/.config/fish/key_abbr.fish` — exit 0.
- Live mouse hover behavior remains a manual TUI check.

## Progress

RED evidence: `AttributeError` for `mouse_column` and `MOTION` in two new tests.
GREEN evidence: `python3 -m unittest tests/test_volmix.py` ran 12 tests OK;
`python3 -m py_compile scripts/executable_volmix` exited 0. Hover enables
terminal any-motion reporting (`1003h`) and disables it on exit (`1003l`)
because ncurses `REPORT_MOUSE_POSITION` alone only enabled press/release
tracking (`1000h`).
Alias apply: added `vlm "volmix"` in basic section, commented active
`vlm "alsamixer -c 1"` else-branch conflict; inactive `nzxt` branch keeps its
`vlm` alsamixer mapping. Because `~/aliases/key_aliases` is a preserved
unmanaged live input, merged only the exact `vlm "volmix"` row and commented
its live `vlm "alsamixer -c 1"` conflict, then reran refresh.
Installed `/home/kevin/scripts/volmix` copied to match the tracked script.
Docs updated in `README.md`, `docs/audio/README.md`, and the audio smoke test.
Protected unrelated dirty state remains unstaged and untouched.
Focused commit and upstream push completed.
