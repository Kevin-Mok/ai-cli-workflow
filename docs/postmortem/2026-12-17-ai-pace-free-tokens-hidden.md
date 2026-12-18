# ai-pace OpenCode Free row shows "no tokens" despite active free Flash usage

- Date: 2026-12-17
- Status: verified_fix (2026-12-17)
- Root-cause confidence: confirmed
- Component: `dot_local/bin/executable_ai-pace`
- Scope: `ai-pace` dashboard `OpenCode Free` row under `Pace tok/24h`

## Symptom

The `ai-pace` quota table showed `no tokens` under `Pace tok/24h` for the
`OpenCode Free` lane even though the user was actively running DeepSeek V4.1
Flash 1214 Free across multiple OpenCode sessions.

## Impact

The dashboard hid summed 24h free-Flash token usage that was already collected
from the OpenCode session DB and present in `--json` and `--details`, making
the lane look unused or uncounted.

## Evidence

- Live `ai-pace --json` reported `free_pool.tokens_24h` = 11,879,785 across 206
  steps from multiple `session_message` rows in `~/.local/share/opencode/opencode.db`.
- Live `ai-pace --details` showed `OpenCode Free pool: open (12.2M tok/24h,
  2 limit hits/24h)` and `12.2M / 23.4M tok 24h used`.
- `ai-pace --plain` rendered `no tokens` in the same row because `render()`
  hardcoded `pace_lines = ["no tokens"]`.
- Commit `5cddd28` ("collapse free lane row and hide token counts") introduced
  that hardcoded cell while keeping DB aggregation intact.
- Lookup query `ai-pace free tokens no tokens` matched existing finding
  `local-opencode-free-flash-failover-routing`, whose remedy already required
  showing used/limit pacing tokens in the free table row. The regression
  contradicted that reviewed finding.
- New failing-first regression test
  `test_free_pool_table_shows_24h_tokens_across_sessions` failed with
  `'1.5k tok/24h' not found ... 'no tokens'`, then passed after restoring the
  table cell.

## Root cause

`free_pool_summary` and `detect_free_quota` correctly summed 24h free-Flash
tokens across all OpenCode sessions in the DB, but the main table renderer
ignored those fields and printed the literal string `no tokens`. This was a
display and documentation regression from the deliberate row-collapse commit,
not a token-counting failure.

## Remedy

- Restored `free_table_pace(pool)` and used it in the `OpenCode Free` row:
  always shows summed used/limit tokens (`12.2M/23.4M`) whenever a 24h limit
  estimate exists, regardless of track or exhaustion status, otherwise
  `N tok/24h` with usage alone or `—` when usage was not checked.
- Kept the row to one line and preserved the 24h aggregation across all
  OpenCode sessions.
- Added a multi-session DB regression test and updated existing row
  expectations, README, and `docs/smoke-tests.md` to match the visible token
  usage.

## Verification

- RED: new `test_free_pool_table_shows_24h_tokens_across_sessions` failed for
  the hardcoded `no tokens` cell.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes` -> 79 tests OK; the one
  remaining error is the pre-existing unrelated deletion of
  `dot_config/opencode/opencode.json`.
- Targeted `chezmoi apply ~/.local/bin/ai-pace` deployed the updated script;
  installed and repo copies match byte-for-byte.
- Live `ai-pace --plain` after deployment shows
  `OpenCode Free ... 16.2M/16.2M ... Exhausted` under `Pace tok/24h` even while
  exhausted, with no line over 120 columns.

## Remaining limits

The displayed total only counts `session_message` rows with model id
`deepseek-v4.1-flash-free` and successful finishes; other OpenCode models and
failed rows are intentionally excluded. `refresh-config` was not run because
pre-existing protected template drift blocks it; targeted apply installed the
changed file.

## Learning record

- Lookup queries: `ai-pace free tokens no tokens` (applicable match:
  `local-opencode-free-flash-failover-routing`, remedy already required
  used/limit pacing tokens in the free row).
- Report: `docs/postmortem/2026-12-17-ai-pace-free-tokens-hidden.md`.
- Finding: `local-ai-pace-free-table-token-regression` in
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`.
- Status/evidence scope: `verified_fix`, root-cause confidence `confirmed`,
  verification scope `runtime` (live deployed `ai-pace --plain` plus focused
  tests).
- Tracked edits: this report, `dot_agents/skills/postmortem-memory/sources.json`,
  `dot_agents/skills/postmortem-memory/references/operational-drift.md`.
