# Tailscale preview skill

## Purpose

Make every web-app preview reachable from the phone over Tailscale without
re-deriving the command each time. Observable outcome: from any project
directory, one `preview` call starts the app on a free port bound to `0.0.0.0`
(or behind `tailscale serve`) and prints a URL the phone can open.

## Scope

In scope:
- New skill `dot_agents/skills/tailscale-preview/` (`SKILL.md` + `scripts/preview.py`).
- Fish autoload function `dot_config/fish/functions/preview.fish`.
- Lean-gate admission record, vetted-skills calibration row, trigger case,
  refreshed trigger baseline.
- Manual smoke check in `docs/smoke-tests.md` and a short usage doc.

Out of scope:
- Public deployment, DNS, auth, or `tailscale funnel`.
- Framework-specific rewrites; the script only passes host/port flags.

## Context and assumptions

- This card repo proved the working command:
  `HOST=0.0.0.0 PORT=8080 node scripts/serve-static.mjs`, verified with `curl`
  against `<tailnet-ip>:8080` returning 200.
- Tailscale is installed; `tailscale ip -4` printed a `100.x` tailnet address.
- A similar, older workflow exists only as docs (`docs/tailscale-e2e-mock-testing.md`)
  plus a manual `tailscale serve` smoke step; no skill owns local-app preview.
- Closest precedents for the gate: `existing:github-vercel` (deploy, cloud),
  `existing:smoke-test-capture` (manual verification upkeep),
  `existing:fish-alias` (shortcut placement).
- Repo tests are already red on HEAD (`plan`, `handoff-sa`, `img-gen` stale
  admission costs, plus AGENTS size and loaded-byte budgets). This plan must not
  add new failures beyond its own inherent cost.

## Decisions

1. Bundle a Python script instead of instructions only: every run would
   otherwise retype framework-specific host/port flags.
2. Support static dirs (own tiny static server), Next/Vite/Astro dev servers,
   plain `python -m http.server`, and Docker guidance.
3. Prefer a callable fish function over an abbreviation: it must forward
   arguments (`preview 3000`, `preview --tailscale-serve`).
4. Default port scan starts at 8080 because this host already has port 3000
   occupied by another project's placeholder server.
5. Phone URL is the raw tailnet `http://100.x` address by default; `tailscale
   serve` HTTPS is an opt-in flag for secure-context features and blocked ports.

## Checklist

- [x] Record protected dirty state (`git status --short` captured: modified
      `aliases/key_aliases.tmpl`, `aliases/key_dirs.tmpl`, untracked
      `docs/command-code.md`, `os`, `subprocess`, `sys`).
- [x] Duplicate search against `references/vetted-skills.md`.
- [x] Write provisional skill body, script, and fish function (RED: script
      `--dry-run`/serve modes untested until run).
- [x] Unit/smoke test the script in this checkout and in a scratch static dir.
- [x] Regenerate trigger case + baseline; confirm no routing regression.
- [x] Record PASS admission with measured bytes, calibration row, snapshot entry.
- [x] Update `docs/smoke-tests.md`; the skill `SKILL.md` is the usage doc (no duplicate page).
- [x] Apply live (`refresh-config`) and verify and verify `preview` resolves.
- [ ] Re-run focused checks and record evidence.

## Verification

- `python3 ~/linux-config/dot_agents/skills/tailscale-preview/scripts/preview.py --help`
  exits 0 and documents flags.
- `preview --dry-run` in this checkout prints a static-serve plan for `out/`.
- `preview` in a scratch dir with `index.html` serves it; `curl http://<tailnet-ip>:<port>`
  returns 200.
- `scripts/trigger-eval --check` PASS; `scripts/trigger-eval --plain` accuracy
  not below the frozen baseline.
- `python3 -m unittest discover -s tests -p test_skill_admissions.py` shows no
  new failure names.
- `scripts/sync-vetted-skills --check` has no new error for this skill.
- `fish -c 'functions -q preview'` true after `refresh-config`.

## Eval and follow-up

Two realistic prompts (`serve-static-phone`, `crowded-port-preview`) ×
with/without skill, run as four fresh agents against a fixture site whose runner
defaults to `127.0.0.1:3000`, with `3000` and `8080` already held. Graded on
four assertions (wildcard bind, tailnet URL not on `3000`, tailnet `200` with the
body, no listener left).

| Config | Pass rate | Recorded tool calls | Approach |
| --- | --- | --- | --- |
| with skill | 4/4, 4/4 | 4, 3 | helper `--runner`, no port work |
| without skill | 4/4, 4/4 | 9, 11 | read the script, scan ports, hand-set `HOST`/`PORT` |

The first pass of this eval (before `--runner` existed) showed both with-skill
runs hand-assembling `HOST=0.0.0.0 PORT=<free>`, which is what prompted
`--runner "<command>"` (sets `HOST`/`PORT`, verifies, supervises the child) and
SIGTERM/SIGHUP handling so a closed terminal does not leak the server. The rerun
shows the helper used in both cases. Both reruns also hit a real defect the
assertions missed: `--json` stdout was polluted by the supervised child's
`listening on ...` line. Fixed by sending child stdout to stderr under `--json`,
with regression test `test_json_mode_keeps_the_runner_chatter_out_of_stdout`. A separate gotcha is
environmental, not ours: this fish prints terminal-palette escapes on stdout
(`fish -c 'echo hi' | cat -v` proves it), so `--json` through fish needs the
`python3 preview.py` call directly; that is documented in the skill.

Benchmark notes record the honest read: all four assertions are
non-discriminating here (a static page over a tailnet is easy); the delta is
process and command count, not outcome. A fixture with a hard-coded port would
discriminate better in iteration 2. Artifacts:
`tailscale-preview-workspace/iteration-1/` (`benchmark.json`, `benchmark.md`,
`review.html`); workspace is git-ignored.

Verified live: `--runner "node scripts/serve-static.mjs"` → `local:200`,
`tailnet:200`; SIGTERM leaves no listener. Applied live and re-checked through
fish: `preview --runner "node scripts/serve-static.mjs" --dry-run` prints the
runner plan, free port 8081 and the tailnet URL.

## Risks and rollback

- Ports 8080+ may be taken; script scans for a free port and fails loudly if
  none are free.
- Framework dev servers may ignore `--host`; the script warns and prints the
  exact command in `--dry-run`.
- `tailscale serve` needs privileges; flag is opt-in and errors are printed.
- Rollback: delete the skill dir, function file, ledger/reference/case entries,
  rerun `refresh-config`.

## Progress and evidence

Seed run (before skill work):
- `curl -s -o /dev/null -w "%{http_code}" http://<tailnet-ip>:8080/` → `200`.
- `python3 scripts/trigger-eval --plain` → 67/75 (89.33%), snapshot match.
- `python3 -m unittest discover -s tests -p test_skill_admissions.py` → FAIL
  (pre-existing `plan`, `handoff-sa`, `img-gen`).

Implementation evidence (2026-12-21):
- `preview.py --help` → exit 0; `--dry-run` in the card repo → `out/`,
  port 8081, `http://<tailnet-ip>:8081`; `--mode dev --dry-run` →
  `pnpm run dev -- -H 0.0.0.0 -p 8081`; docker mode prints the `-p` mapping.
- Live serve in the card repo: localhost `200`, tailnet `200`; scratch
  `index.html` also served and read over the tailnet IP (piped stdout:
  `local:200`, `tailnet:200`, body `<h1>preview smoke</h1>`).
- Errors: missing `--dir` → exit 2; `--port 99999` → exit 2.
- `python3 scripts/trigger-eval --check` PASS; `--plain` 68/76 (89.47%),
  micro P/R/F1 93.65%, snapshot refreshed.
- Smoke found one real bug: with stdout piped the ready banner was block-
  buffered, so no URL appeared for the server's lifetime. Reproducer added in
  `tests/test_tailscale_preview.py` (RED, empty first line), fixed by flushing
  user-facing lines (`emit()`), test GREEN.
- `--runner` and signal handling also have tests: dry-run runner plan, and
  SIGTERM leaves no listener on a `--port`-pinned run (both GREEN). Suite now
  `tests/test_tailscale_preview.py` 5/5 OK, no leaked servers.
- `test_trigger_eval.py` 19/19 OK. `test_skill_admissions.py` fails only on
  pre-existing `plan` / `handoff-sa` / `img-gen` drift; `test_vetted_skills.py`
  fails only on pre-existing `coordinated-plan` / `openai-docs` / ponytail /
  `postmortem-memory-fix` history drift (verified against `HEAD` reference).
- `sync-vetted-skills --check`: no error naming `tailscale-preview`.
- `refresh-config` applied `~/.agents/skills/tailscale-preview/` and
  `~/.config/fish/functions/preview.fish`; `fish -c 'functions -q preview'`
  → 0. The full refresh still stops on the pre-existing local
  `.config/opencode` drift, unrelated to this change.

## Iteration 2 — always-on triggering, mobile data, docker auto-detect

- Trigger gap found by the user: the skill only fired on explicit "phone" asks.
  The description now leads with "whenever a local web app, dev server or static
  build is ready to preview on a phone, tablet or laptop over Tailscale, including
  on mobile data". Two rejected drafts are recorded here because they broke the
  lexical proxy: wording with bare `run`/`serve`/`deploy`/`test`/`check` verbs
  stole `multi-feedback-failure` from `feedback-memory` + `postmortem-memory`
  (67/76). The accepted 322B description keeps the device/tailnet nouns and
  restored `trigger-eval --check` to PASS, 68/76 (89.47%).
- Mobile data is documented instead of engineered: tailnet traffic from laptop to
  phone rides the tailnet (direct or DERP relay), so `http://100.x:PORT` opens on
  cellular with no port forwarding; the phone side needs Tailscale connected and
  an ACL that allows it. `--tailscale-serve` stays the HTTPS option.
- Found while checking "every future app": a directory whose only marker was a
  `Dockerfile` fell through to `http` mode and served the directory instead of a
  container. Added `docker_info()`: auto-detect `Dockerfile`/compose and read the
  container port from `EXPOSE` or `ports: ["8080:3000"]`; dry-run and live both
  print `docker run --rm -p 0.0.0.0:<free>:<container> IMAGE` plus the phone URL,
  and `--mode docker` without such markers exits 2.
- Evidence: `tests/test_tailscale_preview.py` 8/8 OK (new docker/compose cases,
  RED first); `preview --dry-run` on a Dockerfile fixture → `mode docker`,
  `-p 0.0.0.0:8096:3000`; compose `"8080:3000"` → `:3000`; `--mode docker` with
  no markers → exit 2; card repo still detects `static (out/)`.
