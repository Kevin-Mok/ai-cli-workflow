# Reusable free-port web server wrapper

## Purpose and observable outcome

Every local web app this repo builds starts with one command that never fails
on a busy port. A global `serve-web` command detects the project type, scans
upward from a free starting port, prints the URL it actually used, and can
install the same wrapper into a project (`serve-web --init`) so its committed
`pnpm dev` / `pnpm start` scripts auto-advance instead of crashing with
`EADDRINUSE`.

Observable outcome:

- `serve-web --dry-run --json` in any project prints `mode`, `port`, `url`
  without starting anything.
- `serve-web --init` installs `scripts/serve.mjs` and wires `dev`/`start` in
  `package.json`; a second run changes nothing.
- `serve-web --strict-port` on an occupied port exits 3 with an actionable
  message instead of scanning.
- New project guidance names `serve-web --init` so future apps adopt it.

## Current context and scope

The incident behind this work is recorded in
`docs/postmortem/2026-12-22-local-server-port-conflict.md`: `pnpm start` and
`pnpm dev` crashed on port 3000 while nginx already owned it. That project
(`b-christmas-card-26`) fixed it locally with `scripts/serve.mjs`. This plan
promotes the fix into a reusable repo command and records the adoption rule.

Relevant files:

- `dot_local/bin/executable_serve-web` — new chezmoi-managed command
  (`~/.local/bin/serve-web`).
- `dot_agents/skills/tailscale-preview/scripts/preview.py` — existing
  free-port/phone-preview helper; stays the phone-preview path.
- `references/cli-and-shell.md` — mandatory-read detail for manual commands.
- `dot_codex/AGENTS.md` — canonical router sentence for new web apps.
- `docs/smoke-tests.md` — manual Action/Expected entry.
- `docs/skill-admissions-notes.md` — dated rule admission record.
- `README.md` — global command table row.
- `tests/test_serve_web.py` — regression test for argument handling, dry-run
  and init behaviour.

Non-goals: replacing `preview.py` for phone/Tailscale review, changing the
Windows `serve-export.ps1` delivery path, or editing the already-shipped
wrapper in `b-christmas-card-26`.

## Assumptions and settled decisions

- One command covers both flows: `serve-web` (auto/static/dev) for running any
  project now, and `serve-web --init` to adopt it per project.
- Port scan starts at `--port` / `PORT` / `SERVE_WEB_PORT` (default 3000) and
  tries 50 ports; `--strict-port` makes a busy port a hard failure.
- Bind defaults to `127.0.0.1`; `--host 0.0.0.0` is the phone/LAN case owned
  by the `tailscale-preview` skill.
- The rule is recorded as a dated manual-gate entry in
  `docs/skill-admissions-notes.md`, matching the established convention for
  standing rules; the structured ledger only admits `lean-admission-rule`.
- Exit codes: 0 success, 2 usage error, 3 runtime/child failure, 130 interrupt.

## Implementation checklist

- [x] Capture dirty state and confirm `dot_local/bin/` installs to
      `~/.local/bin` on `PATH`.
- [x] Implement `dot_local/bin/executable_serve-web` with mode detection,
      free-port scan, static server, dev spawn, `--init` and `--dry-run`.
- [x] Fix init to be idempotent, indent-preserving, and write-free under
      `--dry-run`; compute the dev command from the chosen port.
- [x] Add `tests/test_serve_web.py` covering `--help`, usage errors,
      `--strict-port`, `--init` dry-run/no-write and idempotent re-init.
- [x] Add the AGENTS.md sentence and the `cli-and-shell.md` section.
- [x] Add the smoke-test entry, README row and rule admission note.
- [x] Run the focused test plus the gate checks and record results.
- [x] Apply live with `refresh-config`, verify `serve-web` resolves on `PATH`.
- [ ] Commit and push through fetch-rebase-push.

## Risks, edge cases, rollback

- Existing projects keep their own `dev` script unless `--force`; the warning
  names the override, so no unrelated script is silently replaced.
- Static serving stays loopback-only by default, so a bound server is not
  exposed to the LAN without `--host`.
- A project whose `scripts/serve.mjs` differs is refused instead of overwritten.
- Rollback: delete the sheet, the rule sentences and the test, then
  `chezmoi apply`; the command leaves no state outside `~/.local/bin`.
- Protected dirty state: pre-existing modifications in `aliases/`,
  `dot_config/opencode/opencode.json`, `vendor/github-preview.nvim/`,
  `docs/command-code.md`, and untracked `os`, `subprocess`, `sys` stay
  untouched and unstaged.

## Verification

Automated:

- `python3 tests/test_serve_web.py`
- `python3 tests/test_skill_admissions.py` (one pre-existing `img-gen` failure)
- `./scripts/trigger-eval --check` (expect PASS)
- `./scripts/trim-benchmark --check` (pre-existing AGENTS budget failures)
- `./scripts/sync-vetted-skills --check` (pre-existing stale entries)
- `./scripts/executable_serve-web --help`, `--init --dry-run`, `dev --dry-run`

Manual: run `serve-web` in a scratch project on an occupied 3000, confirm the
printed URL answers 200, then stop it and confirm the port is released.

## Progress and evidence

- 2026-12-22: dry-run in `b-christmas-card-26` reported `mode static`,
  `port 3002`, `staticDir out`; live serve answered `200` and released 3002.
- 2026-12-22: `--init` in a scratch project installed the wrapper, wired
  `start`, kept the existing `dev`, and a second run reported no changes.
- 2026-12-22: RED was the pre-fix `--init --dry-run` writing files and
  `dev --dry-run` reporting `--port 3000` while planning 3002; both fixed.
- 2026-12-22: `python3 -m unittest tests.test_serve_web` 14/14 OK; the live
  walk test served on a nearby port and released it.
- 2026-12-22: applied live with `chezmoi -S . apply ~/.local/bin/serve-web`;
  `serve-web --help` answered from `~/.local/bin/serve-web`.
- 2026-12-22: gates after the change match the baseline: admissions still fails
  only `img-gen`; `trigger-eval` PASS; `trim-benchmark` still reports the
  pre-existing AGENTS budget overage (this change adds 126 bytes);
  `sync-vetted-skills` still reports 17 stale/missing; the rule verdict is
  recorded in `docs/skill-admissions-notes.md`.
- Baseline gate state before the change: `test_skill_admissions` fails
  `img-gen: calibration precedent absent from reference`; `trigger-eval` PASS;
  `trim-benchmark` fails AGENTS budgets; `sync-vetted-skills` reports 17
  missing/stale.

## Review notes

- Decision: keep one Node implementation rather than a second Python helper;
  `preview.py` stays the phone-preview owner and `serve-web` owns project
  start/adoption. The overlap is documented in `cli-and-shell.md`.
- Decision: rule detail lives in `references/cli-and-shell.md`; the
  `AGENTS.md` addition is one sentence so the always-loaded router barely
  grows, since AGENTS byte/line budgets already fail before this change.
