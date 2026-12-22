# ai-pace Start-Clock ExecPlan

**Goal:** Auto-start the 5h usage clocks that providers only begin on first use
(Z.ai, Claude), so `ai-pace` always has a real reset time while the terminal is
active.

## Purpose And Observable Outcome

- `ai-pace --json` reports `resets_at: null` plus `remaining_pct: 100` for an
  unused 5h window. That is the observable "clock not started" signal.
- New `ai-pace-start-clock` sends one minimal request to each such provider and
  then reports the new reset clock (`8:29pm` style) in a dunst notification.
- `ai-pace-start-clock.timer` runs it every 15 minutes.
- Z.ai's clock starts through the existing 4-token coding-plan probe that
  `zai-plan-doctor` already performs; it is now reachable as `--poke` without
  the quota report.
- Verified live: before the probe Z.ai 5h showed `resetsAt: null`, after one
  probe `resetsAt: 2026-12-23T01:29:29Z` (99% left).

## Current Context And Scope

- Source: `dot_local/bin/executable_ai-pace` (owner of `--json` lane state, not
  modified), `dot_local/bin/executable_zai-plan-doctor` (adds `--poke`), new
  `dot_local/bin/executable_ai-pace-start-clock`.
- Units: new `dot_config/systemd/user/ai-pace-start-clock.{service,timer}`.
- Tests: new `tests/test_ai_pace_start_clock.py`.
- Docs: `README.md` ai-pace paragraph, `docs/smoke-tests.md`.
- Protected dirty state: many unrelated modified/untracked files exist
  (`aliases/key_aliases.tmpl`, `dot_config/i3/config.tmpl`, `scripts/privacy_gate.py`,
  `os`, `subprocess`, `sys`, `docs/command-code.md`, etc.). Stage only task files.

## Assumptions And Decisions

- Activity means the fish history file (`~/.local/share/fish/fish_history`)
  changed within `--active-within` minutes (default 15). `0` disables the gate.
- Only windows with `resets_at: null` count as unstarted. Codex and OpenCode Go
  publish synthetic `now + cycle` clocks, so they never qualify and their
  starter commands stay unused.
- Silently auto-start (user decision). Notify after the fact with the new clock.
  No confirmation prompt, because two of your three working states (typing and
  waiting) leave no window to answer one.
- One attempt per provider per 30 minutes (`--min-gap`), so a failing starter
  cannot burn credits every tick. A provider drops out of state as soon as its
  clock appears.
- Z.ai probe cost is 4 max tokens on the coding-plan endpoint, Claude probe is
  `claude -p ok --model haiku`; other providers have no mapped starter and are
  reported as skipped instead of guessed.
- `ai-pace-start-clock --check` never sends anything.

## Ordered Checklist

- [x] Write RED tests for candidate detection, activity gate, cooldown, starter
      mapping, `--check` purity, JSON shape, and `zai-plan-doctor --poke`.
- [x] Confirm RED for the expected missing-feature reasons.
- [x] Implement `--poke` in `executable_zai-plan-doctor`.
- [x] Implement `executable_ai-pace-start-clock`.
- [x] Add the systemd service and timer.
- [x] GREEN focused tests plus `py_compile` and `git diff --check`.
- [x] Update README and smoke tests; run `refresh-config`; enable and start the
      timer; verify live behaviour.
- [x] Commit and push eligible task files.

## Risks, Edge Cases, Rollback

- Duplicate start: cooldown state plus clock re-read before firing a second time.
- Wasted credits from a stuck starter: three providers max per tick, cooldown
  state, and `--check` for manual inspection.
- Provider returning a synthetic clock must not be probed: detection requires a
  literal null `resets_at`.
- Timezone: notification clock uses the `ai-pace --json` Toronto field, not UTC.
- Rollback: `systemctl --user disable --now ai-pace-start-clock.timer`, remove the
  three new files and the README/smoke-test lines, revert the `--poke` block.

## Verification

- RED then GREEN: `python3 -m unittest tests.test_ai_pace_start_clock -v`.
- Compile: `python3 -m py_compile dot_local/bin/executable_ai-pace-start-clock dot_local/bin/executable_zai-plan-doctor`.
- Whitespace: `git diff --check`.
- Live: `ai-pace-start-clock --check --details` before firing, one real run,
  then `ai-pace --json` shows a non-null Z.ai `resets_at`; `systemctl --user
  status ai-pace-start-clock.timer` is active; journal shows one run.

## Progress And Evidence

- RED: `python3 -m unittest tests.test_ai_pace_start_clock` failed only on the
  missing script; `tests.test_ai_pace_start_clock.DoctorPokeTest` (later moved
  into `tests/test_zai_plan_doctor.py`) failed with
  `zai-plan-doctor: error: unrecognized arguments: --poke`.
- GREEN: `tests.test_ai_pace_start_clock` 15/15 and `tests.test_zai_plan_doctor`
  18/18 after adding the two poke cases; `py_compile` and `git diff --check`
  passed.
- Deployed with scoped `chezmoi apply` (unrelated dirty managed sources blocked
  full `refresh-config`); `cmp -s` matched source and live copies.
  `systemctl --user enable --now ai-pace-start-clock.timer` enabled it, timer
  active with a 15-minute trigger; a forced
  `systemctl --user start ai-pace-start-clock.service` finished `Result=success`.
- Live: `ai-pace-start-clock --check --details` printed
  `would start nothing` (every clock currently running), `--check --json`
  returned `active: true, candidates: []`. `claude --help` confirms `-p, --print`
  and `--model` exist.
- Baseline probe: `zai-plan-doctor --plain` -> `glm-5.4 answers on the
  coding-plan endpoint (HTTP 200)`; `zai-quota --json` moved from
  `resetsAt: null` to `2026-12-23T01:29:29.129Z`, 99% left.
- Shipped as `1906ee7b` on `origin/main`; `git rev-list --left-right --count
  HEAD...origin/main` reported `0 0` afterwards, and the live copies still
  matched the sources with `cmp -s`.

## Review Notes

- Not modified: `ai-pace` itself stays the single source of quota truth; this
  feature only reads its `--json` output.
