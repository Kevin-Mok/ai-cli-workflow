# ai-pace Pace headroom color

## Purpose

The wide table's `Pace` column ranked raw printed multiples on one heat scale.
`push 2.0x` therefore landed near the red end whenever any lane printed a large
multiple (`push 714x`). Spare headroom is not a worse value, so the column must
never paint a push red.

## Scope

- `dot_local/bin/executable_ai-pace`: semantic `Pace` cell color. Yellow at
  hold (no headroom), blending to green by `push 2.0x`; over-pace (`fast`)
  stays red.
- `ai-pace-rs/src/render.rs`: same behavior for the parallel Rust port.
- `tests/test_ai_pace_color_scale.py`: replace the raw-rank Pace assertion.
- `docs/smoke-tests.md`: color smoke expectation.
- `ai-pace-rs/tests/golden/`: regenerate Python-derived fixtures.

## Decisions

- Rank by headroom, not by the printed multiple's raw rank. The ramp clamps at
  `1.0x` (yellow) and `2.0x` (full green), so outliers cannot push ordinary
  headroom to red.
- `Left`, `Burn` and `Resets` keep their spreadsheet heat scales; `Status`
  keeps semantic color.
- `push` in the compact/phone cards keeps `pace_color`, which already renders
  spare capacity green.

## Checks

- [x] `python3 -B -m unittest tests.test_ai_pace_color_scale tests.test_ai_pace_lanes
      tests.test_ai_pace_mobile tests.test_ai_pace_agy`: 9 + 130 tests, OK.
- [x] `cargo test --release --manifest-path ai-pace-rs/Cargo.toml`: all suites OK.
- [x] `python3 ai-pace-rs/tests/golden/gen.py --check`: golden files match.
- [x] Live color spot check (`ai-pace --once --wide` under a pty): `push 2.3x`
      and larger pushes render `(57,211,83)` green, `on pace 1.0x` renders
      `(227,179,65)` yellow, `2.5x fast` renders red, no push is red.
- [x] Live copy applied with `chezmoi apply --no-tty ~/.local/bin/ai-pace`.

## Risks and rollback

- Color-only change; text and widths are unchanged. Revert the commit to
  restore the raw-rank Pace heat scale.
