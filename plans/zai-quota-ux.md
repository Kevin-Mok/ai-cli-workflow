# Z.ai Quota CLI UX (`zai-quota`)

## Purpose and observable outcome

Provide a clean, scannable terminal UX script (`zai-quota`) in `/home/kevin/linux-config`
for `quota-axi --provider zai --full`, showing the **5h limit**, **Daily** budget/pace
(derived from the weekly allowance), and **Weekly** limit in Toronto time with progress
bars, time-pace markers, reset countdowns, pricing-window context, and failover headroom.

Observable outcome:

- `dot_local/bin/executable_zai-quota` deploys via `refresh-config` (`rf`) to
  `~/.local/bin/zai-quota`.
- Default output renders aligned emoji-decorated cards for `5h limit`, `Daily`, and
  `Weekly` with color-coded bars (adaptive to terminal width and `NO_COLOR`), pace
  markers, Toronto reset times, off-peak/peak indicator, and 30% failover headroom.
- `--plain` and `CLI_PLAIN=1` produce pure 7-bit ASCII output.
- `--used`, `--compact`, `--details`, `--json`, `--watch`, `--input`, `--at`,
  `--max-age`, and `--provider` work as specified.
- Offline unit tests (`tests/test_zai_quota.py`) pass from RED to GREEN; live runs
  against `quota-axi` pass after `refresh-config`.
- `docs/zai-coding-plan.md` and `docs/smoke-tests.md` document usage and manual checks.

## Current context, relevant files, scope boundaries

- Repo: `/home/kevin/linux-config` (chezmoi source).
- Related existing tools:
  - `dot_local/bin/executable_zai-plan-doctor` (Z.ai credential/chat doctor + `auth.json` sync).
  - `dot_local/bin/executable_fm-model-router` (Toronto peak/off-peak Z.ai schedule:
    Mon-Fri 01:00–04:59 = 1x peak; otherwise 0.5x off-peak).
  - `dot_claude/CLAUDE.md.tmpl` (flat-rate stack policy: 70% used / 30% remaining
    failover threshold to `opencode-go/deepseek-v4.1-flash`).
  - `quota-axi` installed under fnm Node v23.6.0 (`~/.local/share/fnm/node-versions/*/installation/bin/quota-axi`).
- Protected pre-existing dirty state (captured before edits via `git status --short`):
  numerous unrelated modified and untracked files across `AGENTS.md`, `README.md`,
  `benchmarks/`, `docs/`, `dot_agents/`, `dot_config/`, `plans/`, `scripts/`, `tests/`.
  None of those unrelated hunks will be modified, reverted, staged, or committed.
- Non-goals:
  - Do not modify `quota-axi` itself or touch API keys directly.
  - Do not add unrequested fish aliases, systemd timers, or commits/pushes.

## Assumptions and decisions already settled

- Z.ai Coding Plan enforces two credit limits (verified against live
  `GET https://api.z.ai/api/monitor/usage/quota/limit` and `docs.z.ai/devpack/overview`):
  a 5-hour rolling window (`five_hour`) and a 7-day weekly window (`weekly`). There is
  no vendor-enforced daily cap; the **Daily** row is explicitly labeled as derived weekly
  pace (`weekly.percentRemaining / max(remainingDays, 1.0)` vs `100% / 7 = 14.3%/d`).
- When fewer than 24 hours remain in the weekly window, Daily caps at the remaining
  weekly balance instead of inflating by dividing by a fraction of a day.
- `zai-quota` reads `quota-axi --provider <name> --full --json` (never reads secrets
  directly) and falls back to locating `quota-axi` under
  `~/.local/share/fnm/node-versions/*/installation/bin/quota-axi` if `PATH` lacks fnm.
- `early` projection confidence is preserved visibly next to burst ETAs so one-sample
  extrapolations are not mistaken for settled exhaustion times.
- Standard 16-color ANSI codes are used on TTYs (respecting `NO_COLOR`, `--no-color`,
  and `--plain`) so colors harmonize with pywal/Kitty themes.
- SMP double-width emoji without VS16 (`🕒`, `📅`, `📆`, `🧰`) keep column alignment
  stable across terminals.

## Ordered implementation checklist

- [x] Capture initial `git status --short` and verify live `quota-axi` JSON schema + Z.ai API windows.
- [x] Create this ExecPlan (`plans/zai-quota-ux.md`).
- [x] Write defining unit tests first in `tests/test_zai_quota.py` and observe RED.
- [x] Implement `dot_local/bin/executable_zai-quota` and iterate until GREEN.
- [x] Update `docs/zai-coding-plan.md` and `docs/smoke-tests.md` (preserving pre-existing dirty hunks).
- [x] Run `refresh-config` (`rf`) to deploy `~/.local/bin/zai-quota` cleanly.
- [x] Run full automated tests + live runtime checks (default, `--plain`, `CLI_PLAIN=1`, `NO_COLOR=1`, `--used`, `--compact`, `--details`, `--json`, narrow terminal, piped input, stripped PATH, error/invalid args).
- [x] Record final verification evidence and review notes in this plan.

## Risks, edge cases, rollback points, protected dirty state

- Edge cases covered by tests:
  - Final <24h of weekly cycle (no division-by-small-fraction explosion).
  - Early confidence warnings vs established exhaustion warnings.
  - Surplus daily budget (`> 14.3%/d`) vs squeezed daily budget (`< 12.1%/d`, `<= 7.1%/d`).
  - Failover threshold crossed (`<= 30%` remaining on 5h or weekly).
  - Stale cache state, `auth_required` with `zai-plan-doctor --sync` remedy, missing `quota-axi`, malformed JSON, non-`--full` JSON missing optional pace fields, extra windows (`mcp_month` / `claude` `extra_usage`), narrow terminal width (< 64 cols).
  - `NO_COLOR=1` strips ANSI while keeping emoji; `--plain` / `CLI_PLAIN=1` strips both to pure ASCII.
  - `--json` stays pure ASCII with zero progress/emoji contamination on stdout.
- Rollback: remove `dot_local/bin/executable_zai-quota`, `tests/test_zai_quota.py`,
  `plans/zai-quota-ux.md`, revert the new section in `docs/zai-coding-plan.md` and the
  added bullet in `docs/smoke-tests.md`, and remove `~/.local/bin/zai-quota`.

## Verification plan

- Automated:
  - RED: `python3 -B -m unittest tests.test_zai_quota` before creating `dot_local/bin/executable_zai-quota`.
  - GREEN: `python3 -B -m unittest tests.test_zai_quota` after implementation.
  - Adjacent regression: `python3 -B -m unittest tests.test_zai_plan_doctor`.
- Manual / live runtime (after `refresh-config`):
  - `zai-quota`
  - `zai-quota --details --used`
  - `zai-quota --compact`
  - `zai-quota --plain` and `CLI_PLAIN=1 zai-quota`
  - `NO_COLOR=1 zai-quota`
  - `zai-quota --json | python3 -m json.tool`
  - `COLUMNS=58 zai-quota --plain`
  - `quota-axi --provider zai --full --json | zai-quota --input -`
  - Invalid argument check (`zai-quota --bogus` -> exit 2).

## Progress, verification evidence, and review notes

- 2026-12-13: Plan created after verifying live `quota-axi --provider zai --full --json`,
  raw Z.ai `/api/monitor/usage/quota/limit` (two credit windows: 5h 2000 credits, 1w 10000
  credits), `dot_claude/CLAUDE.md.tmpl`, and `dot_local/bin/executable_fm-model-router`.
- RED: `python3 -B -m unittest tests.test_zai_quota` before implementation -> `Ran 21 tests ... FAILED (failures=14, errors=7)` (`FileNotFoundError` for `executable_zai-quota`).
- GREEN + regression: `python3 -B -m py_compile dot_local/bin/executable_zai-quota tests/test_zai_quota.py` (exit 0) and `python3 -B -m unittest tests.test_zai_quota tests.test_zai_plan_doctor -v` -> `Ran 36 tests ... OK` (exit 0).
- Deployment: `refresh-config` completed with `✅ REFRESH COMPLETE` (exit 0, log `/tmp/refresh-config.e4AZsc8j.log`), deploying `~/.local/bin/zai-quota` (`0775`).
- Live checks on installed `~/.local/bin/zai-quota`:
  - `zai-quota`: exit 0; aligned `5h limit`, derived `Daily`, and `Weekly` rows with Toronto times, `off-peak 0.5x`, and 30% failover headroom.
  - `zai-quota --details --used`: exit 0; flipped bars/pace markers to `% used` + elapsed time and appended source, attempts, pace breakdown, and early-confidence accuracy note.
  - `zai-quota --compact`: exit 0; single-line summary.
  - `zai-quota --plain` and `CLI_PLAIN=1 zai-quota`: exit 0; pure ASCII.
  - `NO_COLOR=1 zai-quota`: exit 0; emojis preserved, zero ANSI escapes.
  - `zai-quota --json | python3 -m json.tool`: exit 0; valid ASCII JSON.
  - `PATH=/usr/local/bin:/usr/bin:/bin ~/.local/bin/zai-quota --compact --plain`: exit 0; fnm fallback discovery verified without fnm in `PATH`.
  - `quota-axi --provider zai --full --json | zai-quota --input - --compact --plain`: exit 0.
  - `zai-quota --provider claude`: exit 0; rendered 5h, Daily, Weekly, and `extra usage` aligned.
  - `zai-quota --bogus`: exit 2.
- Review notes:
  - Polish pass fixed three visual issues observed in live output: deduplicated `(early)` on the sub-line, left-aligned the value column to match sub-line indent, and changed negative weekly pace buffer text from `-12h buffer` to `12h over pace`.
  - Dynamic `label_width` ensures extra windows (`extra usage`, `mcp_month`) stay column-aligned without widening Z.ai's default 8-char label column.
  - Residual risk: `--watch` live loop relies on TTY clear escapes and `time.sleep`; not exercised over a full 60s sleep in automated tests, though argument validation and `--input` conflict are covered.
  - Pre-existing dirty working-tree files remain untouched and unstaged; no commit or push performed.

## Delivery milestone: feat(cli): add zai-quota UX script for 5h, daily, and weekly limits

- Completed work: `dot_local/bin/executable_zai-quota`, `tests/test_zai_quota.py`, `docs/zai-coding-plan.md`, this plan, and the `zai-quota` smoke check in `docs/smoke-tests.md` (already landed in `97d4822`); deployed to `~/.local/bin/zai-quota` via `refresh-config`.
- Verified results: 36/36 unit tests (`tests.test_zai_quota` + `tests.test_zai_plan_doctor`), `py_compile`, `refresh-config`, live installed CLI checks across all modes, and pre-commit privacy gate on the isolated candidate index.
- Remaining work: none for this feature; unrelated dirty/staged files in the repo stay preserved outside this commit.
- Blockers: none.
- Next step: run `zai-quota` (or `zai-quota --watch` / `zai-quota --compact`) during Z.ai sessions.
