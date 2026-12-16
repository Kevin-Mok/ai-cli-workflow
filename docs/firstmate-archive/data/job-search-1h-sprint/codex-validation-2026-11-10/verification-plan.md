# Offline LinkedIn workflow verification plan

Validate the committed offline implementation and delivery-guidance follow-up through all default no-mistakes steps. The pipeline uses native Codex only. This validation does not authorize mailbox connections, Discord network sends, actual job-flow model dispatch or applications.

From the pipeline worktree, run these as separate commands and record complete output and exit status:

1. env JOB_OPS_PORTFOLIO_ROOT=/home/kevin/coding/portfolio-site pnpm test
2. pnpm build
3. node --check scripts/linkedin-demo.mjs
4. git diff --check

The environment-enabled test command must execute real Chrome/Poppler/CMU rendering tests with zero rendering skips. The previous implementation snapshot passed156 tests across20 files, zero skips; rerun instead of reusing that result. Synthetic fixtures/tests exercise low-fit eligible routing, held needs_review/ineligible states, invalid PDFs, metadata/hash/source validation, revoked eligibility, stable thread/version identity, retries/uncertain sends and manual-only outcome. Separate-process review regression must admit one interaction once, preserving the first decision and two audit rows. Paired candidate/evidence tests must reject missing/changed pairs without overwriting snapshots.

Retained coordinator manual proof (already performed, fixture-only): both final canonical page PNGs were inspected for complete sections, correct application target, exact approved claim inclusion, typography and no clipping/overlap, then exact PDF bytes were attached in each original fixture thread. All five CLI phases were repeated in separate processes:4 canonical jobs,3 original threads,2 eligible fit1 delivered PDFs,1 needs_review and1 ineligible; exact PDF/attachment/journal/source hashes and receipts stable; no applied status, model calls or production sends. Durable record: task-private offline-2026-11-10/final-visual-review.json and final-restart-proof.json. This is recorded manual evidence, not live proof and not a new visual approval by the pipeline. Do not read or copy private candidate JSON, claim banks, PDFs or page images into prompts, reports or commits; synthetic tests plus these nonpersonal result summaries suffice for validation.

Review documented Codex selection against supported installed schema: explicit agent:codex, no review-role overrides, no mixed/auto fallback; no native --agent flag or Pi-profile substitution. Firstmate performed the sole private selection change; worker must not modify global config or restart/update shared daemon. All nine pipeline steps stay enabled, yolo off, --yes prohibited, and private intent is withheld from the public PR with --no-publish-intent. Escalate ask-user findings; never bypass gates or merge.
