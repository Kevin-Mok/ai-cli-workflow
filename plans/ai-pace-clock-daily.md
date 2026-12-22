# ai-pace Daily Warm-Up Canary ExecPlan

**Goal:** Prove every morning that the 5h clock starters still work, and report
the real result to the `#usage-alert` Discord channel, so a silently broken
starter cannot hide behind a quiet 15-minute timer.

## Purpose And Observable Outcome

- New `ai-pace-clock-daily` pretends the terminal was just active and that both
  5h windows still report `resets_at: null` at 100% left, then runs the real
  `ai-pace-start-clock` starters through `--input` (synthetic state), a freshly
  touched fish-history file, `--min-gap 0`, and `--refresh-from-quota`.
- It re-reads the real clocks from `ai-pace --json` and posts one message to
  Discord channel `1583188691088838729`:
  `⏱️ **5h warm-up check**` with `✅ z.ai warmed up · 5h resets 8:29pm` and
  `✅ claude warmed up · 5h resets 8:50pm`.
- Verified live: both starters fired, the post landed in the channel, and
  `~/.local/state/ai-pace/daily-check.json` recorded `status: ok, posted: true`.
- A failure is posted too (`❌ claude: <detail>`), so the absence of a green
  daily line is itself the alarm.
- `--sample` posts the example message (`🧪 **5h warm-up check (example)**` with
  the canned `8:29pm` / `9:05pm` clocks) and runs no starter, so the format can
  be checked without spending a probe.

## Current Context And Scope

- Source: new `dot_local/bin/executable_ai-pace-clock-daily`; small additive
  change to `dot_local/bin/executable_ai-pace-start-clock` (`report["clocks"]`
  now carries the formatted reset clock per fired provider, so the canary reads
  the shared formatter instead of duplicating it).
- Units: new `dot_config/systemd/user/ai-pace-clock-daily.{service,timer}`,
  daily at 09:00 local with a 5-minute randomized delay and `Persistent=true`.
- Tests: new `tests/test_ai_pace_clock_daily.py`.
- Docs: `README.md` ai-pace paragraph, `docs/smoke-tests.md`.
- Protected dirty state: many unrelated modified/untracked files from other
  concurrent sessions exist. Stage only task files.

## Assumptions And Decisions

- Real probes, not simulation (user decision): a daily check that only prints
  "would have started" proves the logic but not that the provider endpoints and
  CLI flags still accept the request. Cost is one 4-token Z.ai coding-plan
  message plus one `claude -p ok --model haiku` call.
- The synthetic `ai-pace --json` fixture is the *input*; the starters, the
  refresh, and the clock labels are real. The message says "warmed up", not
  "new 5h session", because a probe inside a running 5h window does not always
  move the provider's reset boundary.
- Per-run ledger lives in the temp dir with `--min-gap 0`, so the canary never
  touches the real 15-minute timer's attempt ledger, and every daily run really
  probes both providers.
- Discord uses the Jarvis bot token (`DISCORD_BOT_TOKEN`, else
  `~/.config/jarvis/.env`) and `allowed_mentions: {"parse": []}` so a probe
  result can never ping anyone. `DISCORD_API_BASE` exists only so tests can
  point at a local server.
- Exit status: `0` both providers warmed up, `1` a starter failed or a provider
  reported no outcome, `2` missing token or Discord failure.

## Ordered Checklist

- [x] Write RED tests for the synthetic state, forced activity, starter command,
      success/failure posts, check mode, dry run, and the Discord request shape.
- [x] Confirm RED for the expected missing-feature reasons.
- [x] Implement `executable_ai-pace-clock-daily`.
- [x] Add `report["clocks"]` to `executable_ai-pace-start-clock`.
- [x] Add the systemd service and timer.
- [x] GREEN focused tests plus `py_compile`.
- [x] Update README and smoke tests; scoped `chezmoi apply`; enable the timer.
- [x] Live run: `--check`, then a real run, then confirm the Discord message.
- [x] Commit and push eligible task files.

## Risks And Rollback

- Real probes consume a few tokens daily and require valid Z.ai and Claude
  credentials. If a credential expires, the daily message turns red, which is
  the intended signal.
- Risk of Discord spam is one message per day.
- Rollback: `systemctl --user disable --now ai-pace-clock-daily.timer`, then
  remove the script, units, tests, docs, and plan.

## Verification Evidence

- Tests: `python3 -m unittest tests.test_ai_pace_clock_daily
  tests.test_ai_pace_start_clock` -> 29 tests OK.
- Compile: `python3 -m py_compile
  dot_local/bin/executable_ai-pace-clock-daily`.
- Live: `ai-pace-clock-daily --check` -> `would start z.ai`, `would start
  claude`, exit 0, no post; then `ai-pace-clock-daily` -> both `✅ warmed up`
  lines, `📨 posted to Discord`, exit 0.
- Channel read-back: the message `⏱️ **5h warm-up check** · Tue Dec 22 4:05pm /
  ✅ z.ai warmed up · 5h resets 8:29pm / ✅ claude warmed up · 5h resets 8:50pm`
  is the newest message in `1583188691088838729`.
- Timer: `systemctl --user is-active ai-pace-clock-daily.timer` -> `active`.

## Review Notes

- The canary deliberately forces the null state. That means it proves the
  starters, not the detector; the detector is covered by
  `tests/test_ai_pace_start_clock.py` and by `--check` against a fixture.
