# Termux-Mobile ai-pace + Horizontal Discord /u ExecPlan

**Goal:** The ai-pace dashboard stays readable on a phone-sized Termux/mosh
terminal (no zooming to 5 px), and Discord `/u` renders the same ai-pace data as
one compact horizontal line per lane.

## Scope

- `dot_local/bin/executable_ai-pace`: extract shared row assembly and detail
  lines, add a narrow/mobile renderer that wraps to the real terminal width,
  add `--mobile` and a width threshold so narrow terminals auto-select it.
- `dot_local/share/jarvis/bridge.ts`: rewrite `formatUsageReport` to one line
  per lane (icon, bold name, every window, pace advice), include OpenDesign
  (manual/local spend lane) and free-pool reset time.
- `dot_local/share/jarvis/commands.json`: description matches the new format.
- Tests: `tests/test_ai_pace_mobile.py` (width invariants, dispatch, auto/mobile
  flags), `dot_local/share/jarvis/bridge.test.ts` (new `/u` shape).
- Docs: `docs/jarvis.md`, `dot_local/share/jarvis/contract.md`,
  `docs/smoke-tests.md`.

## Assumptions

- Termux portrait TTY is ~40-50 columns; the wide table is 118 columns.
- Mobile layout is card-per-lane with wrapped token lines, separated by a
  full-width rule under the header and between every lane; nothing is dropped
  except the wide-table column headers and the standalone best-for column (the
  model/use target moves into each lane's body line).
- Discord is read on phones too: one wrapped line per lane beats a two-line
  card and stays scan-friendly.

## Steps

- [x] 1. Extract `assemble_rows(state, debug)` and `detail_lines(state, pool,
  ff_limits)` from `render()`; wide output stays byte-identical.
- [x] 2. Add `wrap_text`/`wrap_tokens` + `render_mobile()`, dispatch from
  `render(width=..., mobile=...)`, `MOBILE_MAX_WIDTH`.
- [x] 3. CLI: `--mobile` forces cards, narrow TTY auto-selects, `--wide` opts
  out; watch mode re-reads width every frame (rotation).
- [x] 4. Mobile tests: every line <= width for a crowded state (alerts,
  throttle divider, exhausted free pool, OpenDesign, 3-window lane), dispatch
  and flag behaviour, plain output ANSI-free.
- [x] 5. Discord `/u`: one line per lane, OpenDesign spend line, free-pool
  resets, timestamp in the header; update bridge tests.
- [x] 6. Docs + smoke tests; run python + bun suites; apply with
  `refresh-config`.

## Risks

- Refactor must not change wide output: existing 90+ ai-pace render tests are
  the guard.
- Emoji width math: wrapping uses `dwidth` (emoji = 2), so lines can appear one
  cell short on some terminals but never overflow by much; tests assert
  `dwidth <= width`.
- Discord line length is bounded by wrapping only in clients; keep each lane
  line under ~90 chars by omitting "left" wording.

## Verification

- `python3 -B -m unittest tests.test_ai_pace_mobile tests.test_ai_pace_lanes -v`
- `cd dot_local/share/jarvis && bun test bridge.test.ts`
- `ai-pace --plain --once` (wide) and `COLUMNS=44 ai-pace --plain --once`,
  `ai-pace --mobile --plain --once`
- Live `/u` render from `ai-pace --json` shows one line per lane.

## Outcome

- `assemble_rows()` + `detail_lines()` extracted from `render()`; the wide table
  is byte-identical to the pre-refactor script (`diff` against the backup at 200
  columns printed `WIDE-IDENTICAL`).
- `render_mobile()` plus `wrap_text`/`wrap_tokens`; `render(width=, mobile=)`
  auto-selects cards when the table does not fit, `MOBILE_MAX_WIDTH = 110`.
- CLI: `--mobile` forces cards, `--wide` disables width dispatch, narrow TTY
  auto-selects, watch frames re-read `terminal_size()` every frame.
- Tests: `tests/test_ai_pace_mobile.py` (10 tests, widths 44/40/32, alerts,
  lanes, dispatch, CLI flags, live watch width) and 108 existing ai-pace tests.
- Discord `/u`: one horizontal line per lane with clock header, model arrow,
  OpenDesign spend, free-pool reset, and `Use now`; `bridge.test.ts` rewritten
  (93 pass).
- Docs: `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`, `docs/smoke-tests.md`,
  `jarvis/contract.md`, `commands.json`.
- Applied live via scoped `chezmoi apply` (full `refresh-config` refused because
  unrelated `~/.config/opencode` drift); `jarvis-bridge.service` restarted.
