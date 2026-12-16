# Local verification evidence

Working directory: isolated task worktree; branch fm/linkedin-resume-ci, base fm/linkedin-resume-layout. Initial status clean; no other checkout touched. Current Codex turn_context attests gpt-6.1-sol/medium; pnpm exec node reportsv22.15.0. no-mistakes doctor confirms daemon running/Codex runnable. No pipeline has been started by this task.

## Commands and outcomes

- pnpm install --frozen-lockfile: exit0; pnpm9.15.4.
- Defining RED: pnpm exec node node_modules/vitest/vitest.mjs run tests/resume-ci-setup.test.ts: exit1, absent setup implementation fails expected missing-asset diagnostic assertion (red.log). The earlier absent-Vitest exit254 is NOT RED evidence.
- pnpm exec node scripts/resume-ci-assets.mjs --setup --root <task-private>/portfolio: exit0, anonymous sixteen-file download all SHA256 match immutable public commit95692c77de7f7d2e8203cea751a8298b3a2cf330. No credentials/permissions added, no existing portfolio modified. Source/license limits in tracked manifest/runbook.
- pnpm exec node scripts/resume-ci-assets.mjs --check --root <task-private>/portfolio: exit0 with Node22/Chrome/Poppler and all hashes.
- Focused final: JOB_OPS_PORTFOLIO_ROOT=<task-private>/portfolio JOB_OPS_LAYOUT_PROOF_DIR=<task-private>/raster-focused pnpm exec node node_modules/vitest/vitest.mjs run tests/resume-layout.test.ts tests/resume-ci-setup.test.ts: exit0,5/5 tests. Missing-assets, existing-destination, changed-hash negatives pass; missing-inset PDF rejected and combined long-entry overflow rejected.
- Full final: CI=true JOB_OPS_PORTFOLIO_ROOT=<task-private>/portfolio JOB_OPS_LAYOUT_PROOF_DIR=<task-private>/verified-proof pnpm run test:ci: verified-tests.log; result below after command completion. All renderer environment predicates enabled.
- pnpm build: verified-build.log; final status below after completion.
- CI=true env -u JOB_OPS_PORTFOLIO_ROOT pnpm run test:ci: expected exit1 before test collection; missing-assets negative (negative-no-assets.log).
- pnpm exec node --input-type=module <in-memory SQLite query>: exit0, Nodev22.15.0, SQLite3.49.2. Full SQLite tests also exercise native ABI.
- git diff --check: exit0. PyYAML semantic event/job/permission check parsed; this is not hosted proof.

## Artifact/visual proof

All exact three final-proof PNGs visually inspected with view_image. The verified-proof PNG hashes must match those reviewed bytes: support d7a6111a8d9539d0c0ce1417cb8f1571dd2aa00e0271b66be4c7741965607a45; python b8eedc253220792ee5f9d5f6492b17069ff2b61b14bfbe1707d336460ae36f80; long e46b1a2f5e019ca730cd1d05d3fc66361db1a300d908682dec6e9b0e5b871632. Readable typography, full approved content, no clipping/overlap. Python-first API emphasis and omitted navigation versus support's omitted browser checks are visible. Eleven/eleven/twelve bullets. Normal bottom87.71506pt; long40.465062pt; bounds32.25–579.75pt; every word coordinate canonical within0.3pt. Markers all at least43 dark pixels at144dpi in both independent and production rasters. Geometry/marker/coverage diagnostics accompany exact artifact hashes.

Firstmate's suspected missing marker is a display artifact: original production/canonical/minimal/no-CSP/wrapper PNGs are byte-identical; full decoded pixel difference empty, eleven marker regions populated. No production renderer fix. Earlier evidence and failed raster-buffer log preserved. Trace diagnostic uses existing mutool only for investigation, not CI. Tests use existing Poppler PGM with bounded Node buffers; no image dependency.

## Limits and delivery

No hosted run, published PR or no-mistakes pipeline yet. Wait for Firstmate's explicit trigger after cohesive local commit/clean inventory. Pipeline owns all nine gates, fixes and publication; worker never pushes directly or merges. Before launch verify actual Codex/sol/medium phase settings including review roles through owner-supported settings; --model/--effort in installed axi are Pi-only and forbidden as a Codex substitute. Pass --base-branch fm/linkedin-resume-layout --no-publish-intent, no yes/skips/waivers; escalate ask-user verbatim. The workflow is20min, read-only contents, queued concurrency,14day synthetic-only artifact retention; dependency/assets network only at setup. No account/model/live postings/private profiles in CI. Upstream declares no repository license, read-only fetch only, not vendored. Recruiter-sync manual-only; refresh/daemon/shared configuration changes outside worker authority.

Canonical postmortem registration remains Firstmate-owned. Both task reports need reviewed hashes/aliases or explicit no-new-learning decision under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/; read-only helper reports new reports, not a product-test failure. No outside-scope canonical writes performed.

## Atomic continuation and Cursor prompt

Plan: retain this clean commit -> Firstmate authorizes native pipeline -> drive full Codex no-mistakes gates/publication -> inspect real hosted check/head/artifacts and ready status -> stop at merge authority.

Paste-ready Cursor prompt: Resume the committed fm/linkedin-resume-ci prerequisite task only after Firstmate authorizes native validation. Read plans/linkedin-resume-ci.md and task-private evidence. Preserve existing pipeline branches, all prior proof and shared daemon. Verify Codex/gpt-6.1-sol/medium for every selected gate. Drive all nine no-mistakes stages with --base-branch fm/linkedin-resume-layout --no-publish-intent and captain-authorized intent only. Do not hand-edit active pipeline findings, answer ask-user yourself, skip gates, push directly or merge. Escalate exact findings to Firstmate and stop at the actual hosted-green ready-PR checkpoint.

Automated test plan: use documented pinned setup/preflight, pnpm run test:ci with renderer root/proof dir (zero skips), pnpm build and diff check. Manual test plan: inspect all exact hash-bound synthetic PNGs/coverage/geometry/markers; compare two-role supported emphasis, long wrapping, negative rejected PDF and unchanged overflow; then inspect hosted check conclusion/run/artifacts. Docs: README, workflow runbook, grouped smoke tests and tracked plan. Commit subject: ci: verify synthetic resume layouts and full suite.

Final observed results: verified-tests.log full282/282 across26 files,0 skipped, exit0; verified-build.log exit0. All three verified-proof PNGs match reviewed hashes. Machine default ~/.codex/config.toml currently selects sol/xhigh while this worker turn explicitly runs sol/medium; Firstmate must establish supported sol/medium phase pins before native launch. No machine setting changed.

Implementation commit: 773d3648de126c4f549ce538c69b04df246c0135, subject ci: verify synthetic resume layouts and full suite. git status --short is empty after commit. No push or pipeline started. Final source/fixture/PDF/PNG/diagnostic hashes refreshed in hashes.json; clean inventory commit-inventory.json. Model boundary alternatives validation-model-boundary.md require Firstmate action before pipeline launch.
