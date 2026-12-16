# Safe Codex resume dispatch boundary

This handoff explains the read-only dispatch planner, the durable synthetic-runner boundary, and how to verify them without an account connection or model call. Inspect the plan, exercise disabled execution, then demonstrate receipt protection after a restart.

## Scope and atomic plan

- [x] Read existing job-workflow.ts/job-resume.ts and preserve current low-fit eligible-job behavior.
- [x] Write synthetic dispatch tests first; observe missing-module RED.
- [x] Add only src/core/codex-resume-dispatch.ts and tests/codex-resume-dispatch.test.ts.
- [x] Implement a pure dry-run planner binding exact work/job/posting version/target/thread/handoff bytes/prepared bytes/input hash.
- [x] Require current explicit eligibility approval and an unchanged prepared input hash.
- [x] Reject unlinked/mismatched input files; keep receipt creation exclusive and private (0600), with fsync before runner entry.
- [x] Require operatorEnabled === true and an explicitly injected isolated runner. The CLI mode remains unconditionally blocked.
- [x] Write attempting state before runner calls; all existing receipts, including malformed/interrupted/uncertain/completed records, block duplicate entry.
- [x] Accept only receiptId and unique approved selectedEvidenceIds; no generated facts, output claims, applications, attachments or sends.
- [x] Recheck current eligibility and immutable bytes after async runner completion before accepting its result.
- [x] Verify focused tests, full suite, TypeScript build, and direct compiled API smoke modes.
- [ ] Root-owned CLI/DB/docs integration and independent review remain the parent's responsibility.

## API

planCodexResumeDispatch({store, workId, privateDir}) is synchronous and read-only. It returns version, dispatchId, binding, receiptPath, execution ('blocked_cli_isolation_unverified'), and request. It throws on invalid/stale/currently ineligible inputs. Planning does not create a receipt or change work records.

runCodexResumeDispatch({store, privateDir, plan, operatorEnabled, mode, runner?}) returns a blocked result or a durable receipt. mode='isolated-runner' requires explicit enablement and an injected adapter; it is for synthetic tests or externally established isolation. Never expose arbitrary injected runner selection through the CLI. mode='codex-cli' always returns blocked even with enablement and an injected runner. No installed Codex invocation exists in this implementation.

Runner output must be exactly {receiptId, selectedEvidenceIds}. The request separates untrusted posting/target data from approved claims and supplies a constrained response schema. Runner exceptions/output validation failures/persistence failures become uncertain without recording external exception text. A receipt is a permanent retry barrier; an operator must reconcile the real outcome. Do not delete a receipt to retry blindly. No automatic reconciliation or destructive reset API is provided.

The task-private receipt is <privateDir>/<workId>/codex-dispatch-receipt.json, independent of dispatch hash, so a changed plan cannot bypass an earlier uncertain attempt for the same work. No work record or schema migration is required.

## Metadata and installed capability evidence

Own native title call returned thread 01a1b316-fc4a-76a2-a2f9-8443a3280289. Its matching local rollout turn_context reports model=gpt-6.1-sol and effort=xhigh. Safe-key inspection of ~/.codex/config.toml reports service_tier='fast'. The rollout does not expose effective service-tier telemetry; configured Fast is verified, runtime Fast cannot be independently confirmed here.

Installed codex exec --help and codex exec resume --help were read only. Help documents read-only sandbox, response JSON schema and config isolation options, but does not establish a way to remove every tool and network capability. Therefore live CLI execution is blocked. No actual model/dispatch/account connection/network call occurred in these tests or smoke steps.

## Verification observed this turn

- Initial intentional RED: missing src/core/codex-resume-dispatch.js import proved the new API did not exist.
- Added async revocation test intentionally RED: expected uncertain, received completed. Added post-run binding/eligibility revalidation; GREEN followed.
- Focused: pnpm exec vitest run tests/codex-resume-dispatch.test.ts tests/job-workflow.test.ts tests/job-resume.test.ts -> 23 passed, 2 skipped across 3 files.
- Full suite: pnpm test -> 129 passed, 2 skipped across 17 passing files, exit 0, duration 17.53s. Concurrent parent/peer work was present; this is a snapshot, not a claim about later edits.
- pnpm build -> exit 0 (strict TypeScript).
- git diff --check -> exit 0 for currently tracked diffs; owned files were still untracked and separately inspected.
- Direct compiled API smoke script: plan, blocked and restart all exit 0 with expected behavior. It uses synthetic fixture data and a local in-memory-behavior runner, then deletes its temporary directory.

Two optional real-portfolio/PDF integration tests remain skipped without JOB_OPS_PORTFOLIO_ROOT. No live model, remote service, PDF rendering, visual approval or delivery behavior was exercised by this worker.

## Direct manual verification

Working directory: the OpenClaw checkout above. No sudo. Run pnpm build first if dist is stale. The external smoke script is /home/kevin/coding/firstmate/data/job-search-1h-sprint/codex-dispatch-connection-smoke.mjs and supports plan, blocked, restart.

1. plan: expect a low-fit eligible plan bound to exact hashes, no receipt, no model call, and CLI isolation blocked.
2. blocked: expect no opt-in blocked, installed CLI mode blocked, zero runner calls and no receipt.
3. restart: expect one successful synthetic runner entry, a 0600 durable receipt, and blocked repeat after reopening the store.

## Parent integration and documentation

Root owns CLI, DB and shared docs. Expose only the dry-run planner from a CLI; show the CLI-isolation block explicitly. Keep low-fit job preparation and all manual PDF/visual gates intact. Update root README, smoke checks and the active plan together with that integration. No documentation or plan outside worker ownership was edited.

Suggested Conventional Commit: feat(job-ops): add durable opt-in Codex dispatch boundary

Paste-ready Cursor review prompt: Review src/core/codex-resume-dispatch.ts and tests/codex-resume-dispatch.test.ts against this handoff. Verify exact job/version/thread/hash binding, current eligibility checks, exclusive receipt creation before runner entry, malformed/interrupted/uncertain/completed retry barriers, constrained approved-ID output, and post-run revocation handling. Keep installed Codex CLI execution blocked and do not call a model, connect an account, send a message, change shared infrastructure, stage or commit. Use synthetic fixtures only; preserve peer edits.

## Review notes and limits

The injected runner is a trusted adapter boundary, not a sandbox implementation. Operator opt-in alone cannot prove tool/network isolation. The permanent receipt barrier favors duplicate prevention over automatic retries. Reconciliation is deliberately operator-owned. No production adapter, extra dependency, CLI runner injection, automatic sending, account setup, model invocation or broad refactor was added.

Owned files are uncommitted and unstaged. No new worktree was created. Pre-existing untracked docs/postmortem/2026-11-06-validation-review-agent-exit.md was preserved, as were concurrent peer edits. A speculative read of a nonexistent job-work-repository.ts returned ENOENT during mapping; root acknowledged it as discovery evidence with no product remediation required.
