# Flat-rate model stack routing and E2E pipeline validation

> Router-based defaults are superseded on `feat/native-subagent-orch`: see
> [native subagent orchestration](../docs/workflows/native-subagent-orchestration.md).

## Purpose and observable outcome

Persist Kevin's 2026-12-13 flat-rate three-provider stack (Z.ai GLM Coding Plan
Lite + OpenCode Go/free models + Claude Pro) into durable operational memory,
apply the required config updates, and prove the atomic-slice resume pipeline
end to end in an isolated throwaway worktree.

Outcome:

- `data/captain.md` (Firstmate home) and `dot_claude/CLAUDE.md.tmpl` carry the
  stack rules.
- `~/.config/opencode/opencode.json` defaults deepseek-v4.1-flash with free
  small/explore models and pins `zai-coding-plan/glm-5.4` to medium effort.
- `oc` / `ocz` fish abbreviations exist and expand.
- `fm-model-router` routes by Toronto time window with deepseek fallback.
- Firstmate `config/crew-dispatch.json` is schema-valid and time-aware.
- `firstmate-discord-bridge.service` and `claude-mem` are disabled.
- E2E dry-run scorecard: every gate pass/fail, per-slice duration and model.

## Current context, relevant files, scope boundaries

- Repos: `~/linux-config` (chezmoi source; private origin
  Kevin-Mok/ai-cli-workflow), `/home/kevin/coding/firstmate` (private
  `data/`+`config/` only, gitignored), `/home/kevin/coding/job-search-discord-mvp`
  (throwaway E2E worktree only; no push, no PR).
- Pre-existing dirty state preserved: linux-config has many unrelated modified
  files (benchmarks/, docs/, README, AGENTS.md, ...); job-search has
  `M docs/resume-pr-review.md` and untracked
  `content/reusable_r_sum_bullet_bank.md`. None staged by this work.
- The E2E resume base is the PheedLoop rev-13 Kevin Mok resume tex (Firstmate
  data); the repo keeps final PDFs, not tex sources.

## Assumptions and decisions already settled

- "CLAUDE.md" target = `dot_claude/CLAUDE.md.tmpl` (chezmoi source of
  `~/.claude/CLAUDE.md`, which imports `dot_codex/AGENTS.md`).
- `~/.claude/settings.json` is deliberately not chezmoi-managed (protected
  local difference); `claude-mem` is disabled in the live file only.
- crew-dispatch profiles carry no `effort` field: `bin/fm-bootstrap.sh`
  `effort_ok` rejects every effort value for the `opencode` harness, so glm-5.4
  effort pinning lives in opencode.json provider options instead (exactly the
  directive's Task 1 config).
- Top-level `"variant": "low"` stays (Kevin's deepseek default); the glm-5.4
  pin is the provider-level `reasoningEffort: medium`.
- E2E slices run with `--auto` for unattended permission handling; each slice
  is still a fresh `opencode run` process as directed.
- Z.ai quota failover (~70% bar) is recorded as policy; automated quota-axi
  enforcement is follow-up work.
- glm-5.4 accepts reasoning effort `low`/`high`/`max` only (verified live:
  `medium` is rejected with "please use low, high, or max"). The config
  default pin is therefore `low` (never max); use `high` per run for heavy
  multi-file work. The directive's `medium` wording is preserved as intent
  (never slow max-thinking loops), not as a literal value.

## Ordered implementation checklist

- [x] Inspect current state (configs, opencode models list, schemas, repos).
- [x] Confirm `firstmate-discord-bridge.service` inactive; disable the enabled
      unit; disable `claude-mem` in live `~/.claude/settings.json`.
- [x] Persist stack rules in Firstmate `data/captain.md`.
- [x] Persist stack rules in `dot_claude/CLAUDE.md.tmpl`.
- [x] Add `oc` / `ocz` abbreviations via `fish_alias.py`.
- [x] Update `dot_config/opencode/opencode.json`.
- [x] Add `dot_local/bin/executable_fm-model-router`.
- [x] Fix Firstmate `config/crew-dispatch.json` (remove invalid opencode effort,
      add time-aware rules).
- [x] Run `refresh-config` and verify deployed state.
- [x] E2E dry-run in `worktrees/e2e-pipeline-test` (Steps A-F) + scorecard.
- [x] Focused commits; single push at series end.
- [x] Kevin raincheck (mid-run): the Claude sonnet prose gate is skipped while
      the Claude 5-hr limit is hit; the E2E default is `--with-claude` off.
- [x] Kevin rule (mid-run): no PII redaction anywhere in the resume pipeline
      (private-GitHub destination, same info already public); content-filter
      refusals are model-availability events, routed past, never redacted.
      gemini-4-argon is excluded from the resume vision chain.
- [x] Script the E2E as a reusable single command
      (`dot_local/bin/executable_fm-resume-e2e`) and verify it with one real
      end-to-end run.

### Follow-up 2026-12-13: Z.ai Coding Plan 1113 repair

- [x] Reproduce per key with plain `curl` against the quota and chat
      endpoints; record the living postmortem
      (`docs/postmortem/2026-12-13-zai-coding-plan-1113.md`).
- [x] Write `tests/test_zai_plan_doctor.py` first and observe RED (14 errors,
      script absent).
- [x] Add `dot_local/bin/executable_zai-plan-doctor`: read the active
      credential, classify `200` / `1113` / `1000`, and repair the legacy
      `auth.json` only under `--sync`.
- [x] Document setup, failure meanings and the one-command repair in
      `docs/zai-coding-plan.md`; add the lesson and the smoke check.
- [x] Verify GREEN offline, then live against the provider and OpenCode.

## Risks, edge cases, rollback points, protected dirty state

- `rf` applies many tracked files; unrelated dirty sources are preserved and
  never staged by this work. If refresh stops on a conflict, reconcile the
  newer local managed file into source per repo AGENTS.md and retry.
- The E2E worktree is throwaway: removed with its branch at Step F; nothing
  pushed anywhere.
- Rollback: `git revert` of the linux-config commits; live configs restored
  from `dot_config` sources; `systemctl --user re-enable` if ever needed.
- `fm-model-router --at` exists so the weekday-peak branch stays testable on
  weekends.

## Verification evidence

All checks run 2026-12-13 unless noted.

- `opencode models` lists `zai-coding-plan/glm-5.4`, `zai-coding-plan/glm-5.3`,
  `zai-coding-plan/glm-5.3-flash`, `opencode-go/deepseek-v4.1-flash`,
  `opencode-go/gemini-4-argon`, `opencode/deepseek-v4.1-flash-free`,
  `opencode/nemotron-3.5-super-vl-free`.
- `systemctl --user is-active firstmate-discord-bridge.service` = inactive;
  `is-enabled` = disabled after `systemctl --user disable` (it was enabled).
- `claude-mem@thedotmack: false` in live `~/.claude/settings.json`.
- `fm-model-router`: Sunday off-peak prints `zai-coding-plan/glm-5.4`;
  `--at '2026-12-14 02:30:00'` prints `opencode-go/deepseek-v4.1-flash`;
  same `--at` + `vision` prints `opencode-go/gemini-4-argon`; `--json` and
  `--explain --plain` verified; shellcheck clean.
- `refresh-config` completed; `~/.claude/CLAUDE.md` contains the stack rules
  (grep "Flat-rate model stack" = 1); `~/.local/bin/fm-model-router` and
  `~/.local/bin/fm-resume-e2e` deployed and execute.
- `executable_check-fish-abbr oc 'opencode'` and
  `executable_check-fish-abbr ocz 'opencode --model zai-coding-plan/glm-5.4'`
  both PASS after `sync-shortcuts`; the old `oc` dir shortcut is preserved
  as a comment in both `aliases/key_dirs.tmpl` and `~/aliases/key_dirs`.
- `~/.config/opencode/opencode.json` == repo source (chezmoi re-add converged
  both directions): `small_model` and `agents.explore.model` =
  `opencode/deepseek-v4.1-flash-free`; `provider.zai-coding-plan.models
  ["glm-5.4"].options.reasoningEffort` = `low`.
- Firstmate `bin/fm-bootstrap.sh` (detect mode) now reports only the known
  `FLEET_SYNC: firstmate-private: STUCK` line — the `CREW_DISPATCH` invalid
  diagnostic is gone, so `config/crew-dispatch.json` passes bootstrap
  validation.
- `fm-resume-e2e` final verification run exit 0, wall clock 149s, scorecard
  A/B/C/D PASS, E SKIP (claude raincheck), F cleanup PASS; logs and
  artifacts at `/tmp/opencode/fm-resume-e2e/20261213-164939` (slice plans,
  review, PDF and preview PNG preserved there).
- Z.ai outage evidence (superseded 2026-12-13 22:16 UTC, see the follow-up
  below): every `zai-coding-plan/*` attempt was refused with
  `Insufficient balance or no resource package` (code 1113). Direct curl with
  the stored opencode credential against BOTH
  `https://api.z.ai/api/coding/paas/v4/chat/completions` and
  `https://api.z.ai/api/paas/v4/chat/completions` returned the same 1113.
  The attribution made at the time ("the refusal is on Z.ai's side, the
  account has no active package for that key") was wrong: the account had a
  valid Lite plan, and the stored key had been created under the **Standard**
  tab instead of **Personal Coding Plan**. The documented deepseek fallback
  chain carried every slice.

## Review notes

- `effort_ok` in `bin/fm-bootstrap.sh` rejects every effort value for the
  opencode harness; the session-start `CREW_DISPATCH: invalid ... opencode:low`
  came from that line. Effort policy therefore lives in opencode.json provider
  options, matching the directive's config task exactly.
- Firstmate repo state this builds on: primary checkout restored to `main`
  (TANGLE), stranded branch `fm/opencode-mini-launch` re-validated in
  `.worktrees/tangle-validate`; local `main` is diverged from origin
  (2 local unpushed vs 4 merged upstream) and reported to Kevin rather than
  integrated, because pushing that upstream needs explicit consent.
- Stranded-branch revalidation: shellcheck clean, lock-zombie tests PASS;
  the two remaining failing cases (`OpenCode exact nudge delivery`, the
  pi `--ship` registry Node `.ts` fixture load) fail IDENTICALLY on a
  detached-HEAD main baseline, so they are pre-existing/environmental, not
  branch regressions. Landing the branch remains follow-up work.
- The Dec 12 AI-CLI migration left `~/aliases/key_*` orphaned from the repo
  templates (no longer chezmoi targets), so fish-alias changes do not reach
  `key_abbr.fish` through `rf` alone. Today's `oc`/`ocz` entries were
  propagated by hand into `~/aliases/key_aliases` (and the old `oc` dir line
  commented in `~/aliases/key_dirs`) after `check-fish-abbr` caught the gap.
  Follow-up: restore a deploy path for `~/aliases/*` or fold them into the
  migration script.
- `docs/smoke-tests.md` could not take the router manual check in this change:
  it carries unrelated uncommitted edits; the check lives in this plan and in
  `fm-resume-e2e`'s gates instead.
- Slice processes must launch with the worktree as cwd (an early scripted
  run launched them from the invoking directory; deepseek recovered by
  search, nemotron correctly refused to fabricate). The script now `cd`s into
  the worktree.
- Claude lane: zero Claude API calls made in this E2E (prose gate skipped per
  Kevin's raincheck; quota-axi showed the Claude 5-hr bar exhausted until
  ~5:20 PM EST anyway).

## Follow-up evidence 2026-12-13: Z.ai Coding Plan 1113 repair

- Cause: two faults. (1) Both stored keys came from the **Standard** tab; a
  Standard key never draws Coding Plan quota and answers 1113 on every model
  and endpoint while the plan reads `VALID` with full quota. (2) OpenCode 2
  keeps credentials in `opencode.db`, but `quota-axi` 0.1.63 reads Z.ai only
  from the legacy `auth.json`, which held a revoked key, so it reported
  `provider_auth_rejected` after OpenCode was healthy.
- RED: `python3 -B -m unittest tests.test_zai_plan_doctor` before the script
  existed: `Ran 14 tests ... FAILED (errors=14)`, all
  `FileNotFoundError` for `executable_zai-plan-doctor`.
- GREEN: same command after implementation, `Ran 15 tests ... OK` (offline,
  fake transport and temporary stores).
- Live doctor against the active credential: `Plan "lite" is readable` and
  `glm-5.4 answers on the coding-plan endpoint (HTTP 200)`, exit 0; `--json`
  reports `"verdict": "working"` and no key material; `--plain --sync`
  reports the legacy file already in sync.
- `opencode run -m zai-coding-plan/glm-5.4` completed a session with tool
  calls and no 1113.
- `quota-axi --provider zai --full` after the sync: `zai,lite,api,fresh`,
  `opencode:auth.json success`.
- Risk kept: a diagnostic run never writes; `--sync` is the only mutating
  action and backs up the legacy file first. Z.ai has no API for a key's tab
  of origin, so key type is inferred from the chat answer.
