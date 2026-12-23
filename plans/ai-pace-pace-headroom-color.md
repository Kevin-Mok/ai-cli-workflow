# ai-pace Pace headroom color

## Purpose

The wide table's `Pace` column ranked raw printed multiples on one heat scale.
`push 2.0x` therefore landed near the red end whenever any lane printed a large
multiple (`push 714x`). Spare headroom is not a worse value, so the column must
never paint a push red.

## Scope

- `dot_local/bin/executable_ai-pace`: semantic `Pace` cell color. Yellow at
  hold (no headroom), palette green by `push 2.0x`, then a log-scale ramp to a
  brighter green by `push 64x`; over-pace (`fast`) stays red.
- `ai-pace-rust/src/render/style.rs`: same behavior for the parallel Rust port.
- `tests/test_ai_pace_color_scale.py`: replace the raw-rank Pace assertion.
- `docs/smoke-tests.md`: color smoke expectation.
- `ai-pace-rust/tests/golden/`: regenerate Python-derived fixtures.

## Decisions

- Rank by headroom, not by the printed multiple's raw rank. `1.0x` is yellow,
  `2.0x` is palette green, and beyond that the green keeps deepening on a
  logarithmic scale (`PACE_MAX_ROOM = 64x`, `PACE_TOP_GREEN = 38;2;40;255;100`)
  so `push 75x` reads markedly greener than `push 2.0x` instead of flatlining.
  Outliers can no longer push ordinary headroom to red.
- `Left`, `Burn` and `Resets` keep their spreadsheet heat scales; `Status`
  keeps semantic color.
- `push` in the compact/phone cards keeps `pace_color`, which already renders
  spare capacity green.

## Checks

- [x] `python3 -B -m unittest tests.test_ai_pace_color_scale tests.test_ai_pace_lanes
      tests.test_ai_pace_mobile tests.test_ai_pace_agy`: 9 + 130 tests, OK.
- [x] `cargo test --release --manifest-path ai-pace-rust/Cargo.toml`: all suites OK.
- [x] `python3 ai-pace-rust/tests/golden/gen.py --check`: golden files match.
- [x] Live color spot check (`ai-pace --once --wide` under a pty): `push 2.1x`
      renders `(57,212,83)`, `push 14x` `(47,236,93)`, `push 77x` and
      `push 204x` `(40,255,100)`, `on pace 1.0x` `(227,179,65)` yellow,
      `2.5x fast` red, no push red.
- [x] Live copy applied with `chezmoi apply --no-tty ~/.local/bin/ai-pace`.

## Risks and rollback

- Color-only change; text and widths are unchanged. Revert the commit to
  restore the raw-rank Pace heat scale.
