# LinkedIn public POC cutoff handoff

This handoff preserves exact custody and verification evidence at the 19:00 UTC cutoff. Firstmate owns continuation; no post-cutoff fix, rerun, publication, merge or product request was authorized.

## State
- Captured 2026-11-12T19:02:21.284621+00:00. Worktree remains isolated and tracked-clean; branch fm/linkedin-public-toronto-poc-20261112.
- Local/pushed/forge head dcdfbf4dec876f32da67281821389182b2a95cf1; tree fd73a5674343c2270ece867a481691707840e337.
- PR https://github.com/Kevin-Mok/job-search-ops/pull/5 open, nondraft, unmerged; base fm/job-description-pr1-20261111. No merge.
- Run 01M78GDQNZH4F6B34WR501A3XM: review/test/document/lint/push/PR completed, CI monitor running, no findings or active child PID reported. Driver4 returned exit0 outcome checks-passed; THIS IS NOT all-hosted-green: forge shows1pass/1fail. Driver wrapper finished; daemon CI monitor remains active, untouched. No new drive/respond after cutoff.
- Original implementation ed1a87fb26af72a96dc1259ef4525751a6745b86. Pipeline fixed token-boundary fit scoring, retryable pre-send refusals while retaining true uncertainty, atomic observation freshness, and stale documentation. Latest head includes all pipeline commits; no subsequent edits/commits.

## Exact hosted evidence
- https://github.com/Kevin-Mok/job-search-ops/actions/runs/43284934514 push event, same head dcdfbf4..., failed job131415702601 Node22 tests and build. 950passed/1failed,38files (37pass/1fail); tests/linkedin-public-cli.test.ts:7:38 actual public CLI dry-run failed: SyntaxError requested ../db/store.js does not provide export JobStore. Exit1. Full log hosted-failure.log.
- https://github.com/Kevin-Mok/job-search-ops/actions/runs/43285022941 pull_request event, same head, succeeded job131416017288:951passed/38files, no skips shown; mandatory rendering and TypeScript build passed. Full log hosted-pass-full.log. Success of one does not waive failed duplicate.
- Root cause NOT PROVEN. Multiple suites compile into shared dist concurrently (new public CLI beforeAll tsc; existing demo beforeAll pnpm build and description CLI pnpm build). Transient partially-written module is a hypothesis only. Do not blind rerun or waive; pipeline-owned defining reproducer/correction/postmortem remains outstanding. No implementation investigated or fixed after cutoff.
- Pipeline Test on predecessor d8faff3... reported targeted14files, actual synthetic CLI/API and two-thread/two-PDF/replay proof, approved preview inspection; corrected local TMPDIR renderer setup then passed. Do not mislabel predecessor validation as final exact-head full suite. Initial pre-pipeline923/36 pass is historical only.
- Unchanged /home/kevin/scripts/privacy-gate check --repo <this-worktree> --tree fd73a5674343c2270ece867a481691707840e337 --show-values --json exited0, statuspass,0findings at cutoff; privacy-cutoff-tree.json. First observational call omitted required --show-values with --json and was rejected; corrected invocation used documented pair. Scanner/policy/manifest/approvals/hooks unchanged.

## Models and evidence limitations
- Existing native configuration gpt-6.1-sol/medium explicitly confirmed before start, no global edits. Actual native argv pins captured for initial review, both fix rounds and followup review children, and Test; see nm-01M78GDQNZH4F6B34WR501A3XM-*-argv.json.
- Document PID3101903 and PR PID3130824 were native Codex per phase logs but finished before argv capture. Model/effort for those two children is NOT independently established from actual argv; configuration is evidence only. CI monitor has no reported agent PID. No cloud/delegates.
- nm-cutoff-status.toon, nm-ci-cutoff.log, nm-drive-4.log/.exit, pr-cutoff.toon retain run/phase receipts. Do not stop daemon or administer pool.

## Product boundaries and unfinished proof
- Sole live allowance SPENT:2 HTTP200 starts,15589ms minimum interval, search found10 IDs,1detail attempted; classifier challenge block;0captures,0complete,0dates. Raw response not retained, actual provider block/trigger unproved. Private live DB/cooldown untouched; only Kevin may clear; no further provider calls authorized, including pipeline. Existing private ledgers retain identities; never publish.
- Synthetic flow proved2threads/2fitnotes/2matching CMU PDFs; prior observed Letter612x792,55.465pt bottom whitespace. Real description/date/end-to-end success unproved. Approved real profile absent, no real resume generated. No live Discord/Gmail sends, zero Indeed calls, disabled original sources budget0. Public delivery flag defaultOFF. M3/M5/privacy decisions remain Kevin.
- Plans/README/operator/smoke docs committed with implementation and pipeline corrections. Main must copy safe summary into parent NIGHT_NOTE.md/progress.md; worker may write only task paths and cannot edit main checkout. Relevant tracked plan/progress remain untouched while pipeline owns branch.
- Outstanding canonical postmortem-learning registration/hashes remain firstmate-owned in /home/kevin/linux-config/dot_agents/skills/postmortem-memory/; no worker write authority there. New hosted failure incident is private postmortem-hosted-ci.md, requiring eventual pipeline-owned tracked postmortem/learning reconciliation.
- linux-config6938a1e local/unpushed, untouched. No tool upgrades, privacy waivers, source toggles, cooldown clear, model calls for production, or post-cutoff new work.

## Continuation
Firstmate should retain active monitor and decide supported pipeline-owned correction of the actual failed push check within new authorization. Do not mark done while forge contains failure. No worker run/respond/rerun/manual edit/commit/push/merge is pending. Inspect status and exact logs before resuming; no run restart or daemon/pool recovery. Preserve all existing commits and private live ledger.
