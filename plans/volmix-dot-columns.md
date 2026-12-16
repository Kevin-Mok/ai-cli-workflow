# Volmix separated dot-matrix columns

## Summary

Replace the horizontal row meters with separated vertical dot-matrix columns,
matching the supplied btop-style dot gradient reference. Each app keeps its
own column with clear spacing, a green-to-yellow-to-red dot fill, and labels
under the bar.

## Decisions

- Restore vertical column layout and vertical click mapping.
- Widen columns to 12 cells so bars have visible separation.
- Draw each filled bar row as `▪ ▪ ▪` in 256-color green/yellow/red gradient;
  use `# # #` in `--plain` mode and leave empty rows blank.
- Keep hover any-motion reporting, row selection, mute dimming, and scrolling.

## Checklist

- [x] Replace horizontal tests with vertical layout, dot pattern, column hover,
  and vertical click tests.
- [x] Restore vertical geometry, drawing, and mouse mapping with spaced dots.
- [x] Update docs and smoke test; install live script and refresh config.
- [x] Run unit tests, compile check, and PTY capture.

## Verification

- `python3 -m unittest tests/test_volmix.py` — RED: 4 errors for old horizontal
  API; GREEN: 14 tests passed, exit 0.
- `python3 -m py_compile scripts/executable_volmix` — exit 0.
- tmux PTY capture confirmed separated `▪ ▪ ▪` columns and gradient color codes.
- `cmp -s ~/scripts/volmix scripts/executable_volmix` — installed copy matches.
- `fish -c refresh-config` — exit 0, REFRESH COMPLETE.

## Progress

Implemented and verified. Unrelated dirty files remain unstaged.
