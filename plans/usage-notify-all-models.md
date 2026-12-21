# Usage notify for all models

Purpose: post quota usage updates for every model provider to Discord channel
`#usage-alert` (`1583188691088838729`) every 10% used. Extends the existing
Claude-only notifier instead of adding a second timer and config.

## Scope

- Notifier script `dot_local/bin/executable_claude-usage-notify`: read all
  fresh providers from `quota-axi --json --max-age 4m`, track every quota
  window per provider, post baseline / reset / 10% crossing updates.
- Tests `tests/test_claude_usage_notify.py`: multi-provider tracking, stale
  skip, generic message formatting, legacy Claude state migration.
- Units `dot_config/systemd/user/claude-usage-notify.{service,timer}`:
  descriptions only; timer cadence stays every 5 minutes.
- Docs `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`,
  `dot_local/share/jarvis/server-layout.json`.

Out: new Discord channel, webhook changes, quota-axi changes, `ai-pace`
routing logic.

## Behavior

1. Providers with fresh state and at least one numeric `percentRemaining`
   window are tracked independently in state under
   `providers.<name>.windows.<window-id>`.
2. A provider message posts on first sighting, new reset window, and when a
   window's used bucket increases (10, 20, ..., 100).
3. Stale providers are skipped without dropping their last state.
4. Legacy Claude-only state `{"windows": {...}}` migrates to
   `providers.claude.windows`.
5. Channel id stays in `~/.config/jarvis/claude-usage-notify.json`
   (`1583188691088838729`) and uses the Jarvis bot token.

## Steps

- [x] Extend notifier to all quota providers with per-provider state.
- [x] Add multi-provider, stale, formatting, and migration tests.
- [x] Update unit descriptions, docs, and smoke test.
- [x] Run tests, refresh live config, run service to post baselines, commit/push.

## Verification

- `python3 -m unittest tests.test_claude_usage_notify`: 9 pass.
- `claude-usage-notify --dry-run` with temp state: baseline blocks for Claude,
  Codex, Cursor, Z.ai, and OpenCode Go.
- `refresh-config`: complete; live script and unit descriptions updated.
- `systemctl --user start claude-usage-notify.service`: exit 0; live state now
  contains providers `claude`, `codex`, `cursor`, `opencode-go`, `zai`.

## Follow-up 2026-12-19

- Suppressed `resetsAt` `null <-> timestamp` transitions and zero-usage bare
  resets; added regression tests (13 total) and updated `docs/jarvis.md`.
- See `docs/postmortem/2026-12-19-claude-usage-null-reset-alerts.md`.

## Follow-up 2026-12-19 (highlight 10% crossing + ai-pace table)

- Usage rows keep the existing Discord format; the window that crossed the
  next 10% used boundary is ordered first and the full row is bolded.
- Every notification also appends the live `ai-pace --once` dashboard table
  with ANSI color stripped, fenced in chunks of at most 10 lines so the
  privacy filter keeps it; failed lookups skip the table.
- Regression coverage in `tests/test_claude_usage_notify.py` (16 pass).

## Follow-up 2026-12-19 (mobile-friendly quota cards)

- Replaced the appended full-width `ai-pace --once` terminal table with narrow
  stacked Discord quote cards built from `ai-pace --once --json`: one card per
  lane (status glyph/name, Best/Use, Left/Reset, Pace) plus OpenCode Free, with
  the same dashboard ordering (usable free pool first, usable lanes by burn,
  throttled lanes, exhausted free pool last) and warning block.
- Removed the fenced terminal table and ANSI stripping path; failed `ai-pace`
  JSON lookups still post only the usage rows.
- Regression coverage in `tests/test_claude_usage_notify.py` (17 pass) checks
  exact card text, mobile line width, free-pool-first ordering, warnings, and
  failed lookup fallback.

## Follow-up 2026-12-19 (usage rows only)

- Per feedback, removed the appended quota/routing cards and all `ai-pace`
  lookups from usage notifications. Messages contain only the provider usage
  rows, with the 10%-crossed window first and fully bolded.
- Removed the card tests and replaced with a dry-run regression asserting only
  usage rows (no `Quota & routing`, quotes, or code fences).
- Regression coverage in `tests/test_claude_usage_notify.py` (14 pass).

## Follow-up 2026-12-20 (one use-now line)

- Added one concise `👉 **Use now:** <model> · <lane> (<window> <pct>%)` line
  after the usage rows, selected from `ai-pace --once --json`: usable free pool
  first, then `USE NOW (EXPIRING)` lanes, otherwise lowest burn among usable
  lanes, skipping throttled lanes. Shows the lane's lowest remaining window.
- Failed `ai-pace` lookup logs a warning and omits the line.
- Regression coverage in `tests/test_claude_usage_notify.py` (16 pass).

## Follow-up 2026-12-20 (Antigravity label + use-now model)

- Map `agy` provider to `Antigravity` label and `gemini-helium-low` use-now
  model in `claude-usage-notify`.
- Regression coverage in `tests/test_claude_usage_notify.py` (17 pass).

## Follow-up 2026-12-20 (hit step + pace advice)

- Changed-window row now names the crossed 10% step (`hit 70%`) alongside used
  percentage and reset.
- `👉 **Use now:**` line now labels remaining `% left` and includes ai-pace's
  pace advice for the selected lane (`push 10x`, `push 1.4x`, `on pace 0.9x ·
  hold`, or `ease off`).
- Regression coverage in `tests/test_claude_usage_notify.py` (16 pass).

## Follow-up 2026-12-20 (usage jump)

- Changed-window row now shows prior-to-current jump, for example `hit 70% ·
  62% → 72% (+10%)`.
- Regression coverage in `tests/test_claude_usage_notify.py` (16 pass).

## Follow-up 2026-12-20 (`/usage` slash command)

- Added read-only `/usage` (`/u`) Jarvis slash command registered under the
  `commands` capability; it defers the interaction, runs `ai-pace --once --json`,
  and formats a Discord code-block quota table (`Lane` / `Left`) with OpenCode
  Free plus one ai-pace `Use now` line.
- Missing/failed ai-pace data returns an unavailable notice and logs a warning.
- Updated `commands.json`, `bridge.ts`, `bridge.test.ts`,
  `setup-server.test.ts`, `contract.md`, `docs/jarvis.md`, and
  `docs/jarvis-smoke-tests.md`.

## Follow-up 2026-12-20 (quota table only)

- Per feedback, `/usage` drops the daily `ai-usage` running-time section and
  renders only the `📊 **Quota**` lanes as a Discord code-block table (`Lane` /
  `Left`) followed by the `👉 **Use now:**` line.
- Command no longer invokes `ai-usage`; formatter tests updated for the table.

## Follow-up 2026-12-20 (mobile quota cards + push rate)

- Per feedback, `/usage` replaces the wrapping code-block table with narrow
  stacked cards: icon + bold lane name + push rate (`push 10x`, `on pace 0.9x ·
  hold`, `2.5x fast · ease off`) on one line, then remaining windows joined
  with ` · ` on the next. OpenCode Free splits status and remaining capacity.
- Formatter tests updated for narrow lines, push rates, and no code fence;
  `commands.json`, `docs/jarvis.md`, `contract.md`, and
  `docs/jarvis-smoke-tests.md` updated.
- Status: implementation and verification complete (`bun test`: 225 pass, 1
  skip; live `ai-pace --once --json` sample renders narrow cards; `refresh-config`
  complete; bridge restarted and active). Commit/push next.

## Follow-up 2026-12-21 (free-pool use-now push hint)

- Usage notifier's `👉 **Use now:**` line now names a push hint when the usable
  free pool wins: `ds-1214-free · OpenCode Free (24h open · push)`.
- Notifier only; `/usage` slash command keeps its existing free-pool line.
- Updated `docs/jarvis.md`; regression coverage in
  `tests/test_claude_usage_notify.py` (17 pass).
