# Antigravity CLI Headless Runner

## Purpose And Outcome

Add a local `agy-runner` wrapper that uses Google's installed Antigravity CLI
(`agy`) as a headless Gemini Helium worker. The wrapper preflights install,
login, model availability, and quota before running; parses `json` or
`stream-json` envelopes; forwards a bounded `--print-timeout`; avoids blanket
permission bypass; and falls back to the existing routing chain with a logged
outcome when quota is low or `agy` errors. Add a runnable setup/verification
script that installs/logs in only on explicit request, captures live
models/usage/smoke payloads, and warns about host blockers.

## Current Context And Scope

- Target commands: `dot_local/bin/executable_agy-runner`, installed as
  `~/.local/bin/agy-runner` through chezmoi, and
  `scripts/executable_setup-agy-runner`, installed as
  `~/scripts/setup-agy-runner`.
- `agy` is absent from PATH in this checkout, so the live smoke command is
  expected to report the missing-binary blocker until Antigravity CLI is
  installed and authenticated.
- Official behavior referenced: official installer
  `curl -fsSL https://antigravity.google/cli/install.sh | bash`,
  `agy login --status`, `agy models`, `agy usage --json`, `agy update`,
  `agy -p`, `--output-format json|stream-json`, `--print-timeout`, `--sandbox`,
  and `--settings`. Headless JSON envelope has `status`, `response`, `error`,
  and usage metadata; stream mode emits `init`, `step_update`, and terminal
  `result` events.
- Live quota shape may nest buckets under `command.data.groups[].buckets[]`
  with numeric `remaining_fraction` and optional `reset_time`.
- In scope: wrapper, setup/verification script, offline fake-`agy` regression
  tests, operator doc, README command/AI-workflow note, smoke-test entry, and
  plan.
- Out of scope: unattended installation/login without explicit flags, OAuth
  token extraction, direct provider API clients, overwriting existing
  Antigravity settings, or blanket `--dangerously-skip-permissions` use.

## Assumptions And Decisions

- Default model is `gemini-helium-high`; callers may override to
  `gemini-helium-xhigh`. Low is not selected automatically for unfamiliar code.
- Missing binary, unauthenticated login, and missing Helium model fail loudly
  with install/login/update instructions rather than silently hiding setup
  problems.
- Quota checks run before normal routing. Non-zero usage exit, non-`SUCCESS`
  usage status, exhausted/unavailable text, or remaining percentage at or below
  the threshold (default 10%) triggers fallback.
- Default fallback is `fm-model-router --run -- <prompt>`, preserving the
  existing provider chain. `--fallback-cmd` allows an explicit command template
  (with `{prompt}`) and `--no-fallback` disables fallback.
- Outcome logs are append-only JSON lines at
  `~/.cache/agy-runner/outcomes.jsonl` by default (override with `--log` or
  `AGY_RUNNER_LOG`). Prompt content is not logged.
- Smoke mode uses `gemini-helium-high`, JSON output, skips quota/failover, and
  requires the exact response `OK`.
- `agy` subprocesses default `AGY_CLI_DISABLE_AUTO_UPDATE=true` unless the
  caller explicitly overrides it. Nested `remaining_fraction` values count as
  percentages; `reset_time` is optional.
- Setup script mutations (`--install`, `--login`, `--update`) require explicit
  flags and confirmation (`--yes` or interactive approval); `--dry-run` makes
  no changes. Captures stay private (`0600`) and include a paste-back handoff
  prompt. Existing settings are preserved; `--write-settings` only creates
  starter allow rules when settings are absent.

## Implementation Checklist

- [x] Record protected dirty work before edits.
- [x] Implement `dot_local/bin/executable_agy-runner` with preflight, quota
  parsing/failover, JSON/stream parsing, timeout, sandbox/settings pass-through,
  progress heartbeat, outcome logging, and `--smoke`.
- [x] Add `tests/test_agy_runner.py` using fake `agy`/router executables for
  missing binary, login, models, quota, success, stream output, errors,
  fallback, flags, smoke, and no-token-extraction checks.
- [x] Create `docs/agy-runner.md` with usage, scoped permissions, quota,
  failover, smoke, and verification instructions.
- [x] Append grouped smoke check to `docs/smoke-tests.md`; add targeted
  `README.md` command-table note without disturbing existing edits. Both
  oversized docs were kept at or below HEAD size for the file-size guard by
  shortening the new entries and removing one duplicate Vesktop line in README.
- [x] Apply concrete review fixes: disable auto-update inside `agy` child env,
  parse nested `remaining_fraction` quota buckets, and keep `reset_time`
  optional.
- [x] Add `scripts/executable_setup-agy-runner` and
  `tests/test_agy_setup.py` for explicit install/login/update, live payload
  capture, host risk checks, settings preservation, dry-run, and both smoke
  checks.
- [x] Update operator docs, README, smoke-test entry, and plan with setup script
  usage, caveats, and verification steps.
- [x] Run focused unittest suite, staged file-size check, deployed scoped
  apply, and the requested live smoke command; record actual evidence and
  blockers.

## Risks, Edge Cases, Rollback

- Pre-existing dirty files: `README.md`, `docs/smoke-tests.md`,
  `dot_config/opencode/opencode.json`, plus untracked personal-context files and
  helper artifacts. Edits must stay scoped and preserve them.
- Official quota JSON field shape may evolve; the parser recognizes documented
  envelope status plus common percentage/remaining/exhausted text, nested
  `remaining_fraction`, and selected numeric keys, failing over when usage is
  non-zero or non-`SUCCESS`.
- Scoped permissions should stay narrow; docs show an example `permissions.allow`
  list and `--sandbox` for untrusted edits. No broad auto-approval is added.
  Before private repository diffs, users must review Antigravity's interactions
  data-collection opt-out manually.
- Host caveats: AppArmor user-namespace restrictions may weaken `--sandbox`
  without `/etc/apparmor.d/agy`; missing D-Bus/keyring may require
  `AGY_CLI_FORCE_FILE_TOKEN_STORAGE=1`; API-key mode omits `agy usage`.
- Rollback: remove the runner, setup script, tests, docs/plan entries, and
  README/smoke notes; no daemon or timer is installed.

## Verification

- `python3 -B -m unittest tests.test_agy_runner tests.test_agy_setup -v`
- `python3 -B scripts/file_size_guard.py --plain` on the staged/intended files
  when applicable.
- `scripts/executable_setup-agy-runner --help`
- `scripts/executable_setup-agy-runner --dry-run --install --plain`
- `agy-runner --help`
- `scripts/executable_setup-agy-runner --install --login --yes` (live unblock)
- `agy -p "Reply with exactly: OK" --model gemini-helium-high --output-format json`
  (expected exit 0 and `SUCCESS` when `agy` is installed and authenticated).
- `agy-runner --smoke --plain`

## Progress

- [x] Initial dirty worktree recorded; unrelated changes remain untouched.
- [x] Confirmed `agy` is absent from PATH and no Antigravity settings file
  exists locally.
- [x] Implementation, tests, docs, setup script, and offline verification
  complete; live Antigravity smoke remains blocked by missing `agy`.

## Verification Evidence

- `python3 -B -m unittest tests.test_agy_runner tests.test_agy_setup -v`:
  `Ran 36 tests in 8.562s ... OK` (wrapper env/nested quota regressions and
  setup script fake-`agy` coverage).
- `dot_local/bin/executable_agy-runner --help`: prints usage and documented
  defaults/flags (exit 0).
- `scripts/executable_setup-agy-runner --help`: prints options and unblock
  invocation (exit 0).
- `scripts/executable_setup-agy-runner --dry-run --install --plain`: exit 0;
  reports AppArmor warning, missing settings warning, and planned official
  install/login/models/usage checks without mutation.
- `agy -p "Reply with exactly: OK" --model gemini-helium-high --output-format json`:
  `/usr/bin/bash: line 1: agy: command not found`, exit `127`; live `SUCCESS`
  cannot be observed until Antigravity CLI is installed and authenticated.
- Scoped `chezmoi apply` deployed `~/.local/bin/agy-runner`,
  `~/scripts/setup-agy-runner`, `~/docs/agy-runner.md`,
  `~/docs/agy-headless-runner-feedback.md`, `~/plans/agy-headless-runner.md`,
  and both test files; `cmp` confirmed each matches source.
  Deployed `agy-runner --smoke --plain` still exits `127` with missing-`agy`
  install guidance; deployed setup `--dry-run --install --plain` exits `0` with
  planned actions and warnings.
- File sizes: wrapper 19,778 bytes, setup script 19,965, runner tests 13,365,
  setup tests 9,521, doc 6,769 (all under 20,000); README 142,638 and
  smoke-tests working copy 249,624 are below HEAD sizes (142,657 and 249,633).
  Staged `docs/smoke-tests.md` contains only the new agy section, so it grows
  over HEAD and the staged-only file-size guard warns; the unrelated
  pre-existing OpenCode shortening stays unstaged.

## Review Notes

- Keep the wrapper on the supported `agy -p` interface and rely on the CLI's
  own login/model/quota commands rather than reading credentials directly.
