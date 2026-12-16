# ExecPlan: Jarvis CLI operator subcommands

## Purpose and observable outcome

Add the full operator command set to `jarvis` so Kevin can check bridge health,
exercise each live adapter without Discord, follow bridge logs, inspect/reset
sessions, inspect approvals, and ping a webhook channel. Observable outcome:
`jarvis doctor|test|logs|sessions|approvals|ping` work with documented,
rule-compliant human output, `--plain`, and `NO_COLOR`, with regression tests
covering each subcommand.

## Current context, files, and scope

- Launcher: `dot_local/bin/executable_jarvis` (+ `tests/scripts/executable_jarvis_test.sh`)
- Bridge exports: `dot_local/share/jarvis/bridge.ts` (`buildArgv`, `buildEnv`,
  `parseOutput`, `loadHarnesses`, `APPROVAL_TTL_MS`)
- Adapter probe: new `dot_local/share/jarvis/probe.ts` (+ `probe.test.ts`)
- Docs: `docs/jarvis.md`, `docs/smoke-tests.md`, `dot_local/share/jarvis/contract.md`
- Handoff goal compiled in `prompts/jarvis-cli-operator-commands.md`
- Worktree: `.worktrees/jarvis-cli-ops` on `feat/jarvis-cli-ops`; main checkout
  has unrelated dirty work and is never touched.

## Assumptions and decisions

- Scope chosen by Kevin: full operator set (`doctor`, `test`, `logs`, `sessions`,
  `approvals`, `ping`).
- `jarvis doctor` returns 1 if any check fails, 0 otherwise.
- `jarvis test` defaults to `opencode`, uses isolated temp workdirs, safe profile
  only, two turns with resume, denial of `touch <probe>`, and probes via
  `buildArgv`/`buildEnv`/`parseOutput`.
- `jarvis sessions --reset` updates state directly; when the service is active it
  warns to restart because the running bridge keeps in-memory state.
- `jarvis ping` reuses the existing privacy-filtered `post` path.
- Raw status tokens/machine values stay unchanged; human tables follow
  `references/cli-and-shell.md`.

## Implementation checklist

- [x] Record initial state and protected dirty main checkout.
- [x] Compile goal into `prompts/jarvis-cli-operator-commands.md`.
- [x] Add RED tests for launcher subcommands in `executable_jarvis_test.sh`.
- [x] Add RED tests for probe module in `probe.test.ts`; run to confirm failure.
- [x] Implement `probe.ts` and launcher subcommands; make tests GREEN.
- [x] Update `docs/jarvis.md`, `docs/smoke-tests.md`, contract if needed.
- [x] Run focused + broader tests, shellcheck; verify live CLI behavior.
- [x] Commit and push; run `rf` and live checks.

## Risks, edge cases, rollback

- Live `jarvis test` costs model calls; automated tests inject fake adapters and
  launcher tests stub `bun`/`journalctl`/`curl`/`systemctl`.
- `jarvis sessions --reset` can race a running bridge; warning documented.
- Doctor webhook GET must never POST credentials/content.
- Rollback: revert the feature commit; previous launcher commands unchanged.

## Verification

- RED: new launcher/probe tests fail before implementation for expected reasons.
- GREEN: `bash tests/scripts/executable_jarvis_test.sh`;
  `cd dot_local/share/jarvis && bun test`;
  `shellcheck dot_local/bin/executable_jarvis`.
- Manual after `rf`: `jarvis --help`, `jarvis doctor --plain`,
  `jarvis sessions --plain`, `jarvis approvals --plain`, plus live
  `jarvis test opencode` / `claude` as feasible.

## Progress and evidence log

- Initial: worktree created off main HEAD `4b63848`; main checkout has unrelated
  dirty/untracked files and is preserved.
- RED: launcher suite failed 16 new checks with rc=2; probe suite failed with
  missing `./probe`.
- GREEN: `bash tests/scripts/executable_jarvis_test.sh` -> all 28 checks passed;
  `cd dot_local/share/jarvis && bun test` -> 72 pass, 0 fail across 3 files;
  `shellcheck dot_local/bin/executable_jarvis` -> exit 0.
- Docs updated: `docs/jarvis.md`, `docs/smoke-tests.md`,
  `dot_local/share/jarvis/contract.md`.
- Delivery: feature commit pushed to `feat/jarvis-cli-ops` and merged to
  `main` (`ae73e69`) without modifying pre-existing dirty main files except
  preserving the dirty `docs/smoke-tests.md` hunks alongside this doc update.
  `fish -c 'refresh-config'` completed with `REFRESH COMPLETE`.
- Live checks: `jarvis --help` lists all six commands; `jarvis doctor --plain`
  passed 18/18 checks (rc 0); `jarvis sessions --plain` and
  `jarvis approvals --plain` matched state; `jarvis test opencode --plain`
  (2 turns, resume, denial, rc 0) and `jarvis test claude --plain`
  (2 turns, resume, denial, rc 0) passed.
