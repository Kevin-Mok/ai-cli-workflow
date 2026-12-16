# Private Firstmate publication - parked at red CI

The admitted documentation checkpoint was pushed and opened as a non-draft private PR, but it is not CI-ready.
The same no-mistakes run is deliberately parked at its CI fix-review gate with seven unresolved ask-user findings.

## Exact delivery and custody

- PR: https://github.com/Kevin-Mok/firstmate/pull/1 (open, non-draft, unmerged; private Kevin-Mok/firstmate main).
- Run: 01M78R2K4XX6Q044J4AW2EZH38, status running; CI status fix_review; no CI response, waiver, skip, abort or restart.
- Local/current/pushed head: `875beae328ffeece843fa75a4d82f10b98c5eb88`; tree `c50d283b8035936bfb9a10b427fc3e8781f818e4`; local worktree clean after guarded AXI sync.
- Base remains `138cf11a0d56403e2b20dfbfa5fc1a58b37e92b2`; public a9 is not an ancestor and was never imported or rebased.
- Original6-commit and admitted7-commit backup refs/bundles remain unchanged; both verified again this turn.
- Fresh privacy: exact immutable pushed tree PASS0; active hooks preserved, no scanner/rules/approvals/manifests changed.

## Full chronological commit series

- `f4f7755e59236e3c1a7cc212bf27d7e64edc8ee5` docs: preserve drawing suite instructions
- `09c083fae2244f2627f6c258bc3205fad63dc353` docs: add job-search prompt workflow
- `0ae879afde54b6e234c7fd5f0965898de44ce6bb` docs: capture bounded CTO trial request
- `3f656777854b72bf24d79d8eb80a5e05da9a0632` docs: preserve resume layout requests
- `2ac268921f0b3ec7de02c1c81da9623ae91f3317` docs: capture native CTO integration request
- `47ce99f0dd79ab6c3b6f2094f7dadf7a289671f3` docs: record private repository preferences
- `3bf45db800c892359639ddcb30080026517c1ae6` docs: record admitted baseline checkpoint
- `875beae328ffeece843fa75a4d82f10b98c5eb88` no-mistakes(document): docs: align private repository and archive guidance

Full commit messages and SHAs are also retained in final-commit-messages.txt and final-commit-series.json.
No commit was amended, squashed or rebased; original/rebased mapping remains null for every original because public-source integration did not run.
The pipeline's eighth commit corrects README remote-policy ownership and sample wording, adds the drawing archive caveat, and removes its trailing blank line.
Those documentation misses were corrected by the pipeline, not manually under custody.
The CI repair turn made no further commit or source change.

## Hosted CI - all exact-head records

The complete filter=all envelope contains19records, all on the pushed head:12success and7failure.
There are two completed pull_request workflows (compliance success and CI failure), no push-event run and no duplicate check names in this final snapshot.
No outcome was deduplicated or silently dropped; complete machine evidence is final-hosted-checks.json and hosted-runs-completed.json.

| Check | Outcome | Forge evidence |
| --- | --- | --- |
| Behavior timing aggregate | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131500471990 |
| PR must be raised via no-mistakes | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305120344/job/131486236538 |
| Behavior portable serial 9 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486227095 |
| Behavior portable serial 6 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486227086 |
| Behavior portable serial 7 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486227002 |
| Behavior portable serial 4 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226961 |
| Behavior portable serial 1 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226940 |
| Behavior portable serial 8 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226857 |
| Behavior portable serial 2 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226852 |
| Stock macOS Bash snapshot compatibility | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226728 |
| Lint 1 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226716 |
| Behavior portable serial 5 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226688 |
| Behavior portable serial 3 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226640 |
| Behavior portable parallel 1 | failure | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226630 |
| Lint 2 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226615 |
| Test coverage guard | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226601 |
| Repo invariants | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226594 |
| Behavior tests (Herdr) | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226593 |
| Behavior portable parallel 2 | success | https://github.com/Kevin-Mok/firstmate/actions/runs/43305118157/job/131486226056 |

The passing timing aggregate does not supersede any failed shard.
The seven failed jobs cover a missing tsc prerequisite, a Pi dependency incompatibility, and delivery/timing assertions in unchanged code.
Raw complete logs and exact assertion/end/summary extracts exist for parallel1 and serial2,3,5,6,7,9 in this task directory.
CI pipeline attribution summary is preserved verbatim in nm-ci-gate-full.json; full CI turn output is nm-ci-full.log.
It assessed no changed PR input as causing these failures and declined unrelated runtime repairs.
final-attribution-evidence.json independently records identical blobs for all eight failing test files and no runtime/test/workflow/extension changes in the branch diff.
No separate hosted run of the base was performed; baseline causality is the pipeline's assessment, supported by unchanged-code evidence rather than a base reproduction.

## Validation and model evidence

- Fresh this turn: exact pushed-tree privacy PASS0; audience/local-link validation PASS137surfaces/782links; full branch diff --check exit0; all67original source SHA256bindings still match.
- Fresh this turn: both existing bundles verify complete; all19hosted records bind to the exact pushed head; PR is private-targeted, open and non-draft; current caller head equals pushed head through guarded AXI sync.
- README check reran with the same non-safety HTML-hook/heading/order warnings retained in final-readme-gate.txt; no broad rewrite was made.
- Earlier actual controls: benign path-only candidate PASS0 and independent synthetic credential candidate blocked exit1; no changed scanner policy was needed.
- Review passed with0findings. Test exercised Git's scoped ZIP-ignore behavior and reported no executable live surface; firstmate explicitly approved that result with the exact reason retained in nm-test-lint-gate-evidence.json.
- Test acceptance did not establish future model adherence, actual daily maintenance or public upstream integration; all remain disclosed as unverified.
- Pinned ShellCheck0.11.0/actionlint1.7.12 were initially missing; firstmate provisioned new installations with tree-owned checksum pins, no upgrade/config/daemon change. This worker verified both under unchanged daemonPID2570PATH. The pipeline reran configured lint and passed without weakening rules or editing commands.
- Actual run-owned native Codex argv verified gpt-6.1-sol / medium for Review, Test, Document, lint-fix, PR drafting and CI repair, including native binary descendants. Full private evidence: final-model-pin-evidence.json. Intent/rebase/push bookkeeping is not claimed as a separate model call.
- Persisted intent exactly matched the authorized brief subsection, with omit_intent=1; the PR body has no Intent section and explicitly defers upstream integration.

## Plans, usage and residuals

Tracked plan/status owners are plans/prompt-archive.md, plans/commit-plan-push.md, plans/private-repository-preferences.md and docs/task-status.md.
AGENTS.repo.md owns the Sire/path/privacy/remote/daily-maintenance preferences and is reachable through the mandatory AGENTS.md pointer; live adoption in primary was not claimed.
Original prompts are archived data, not permission to execute drawing/job/account tasks.
No product job, daily downtime maintenance, source-checkout edit, daemon restart, tool upgrade, force-push or merge was performed by this worker.
All17reviewed eligible source files are represented in the checkpoint, with documented companion refreshes and archive notices.
The52residual paths are enumerated individually with reasons in final-residual-paths.md / final-path-dispositions.json.
They include private operational history, caches/logs/PIDs, generated upload snapshots/manifests/ZIPs, unadmitted research, retired wrapper guides, the private bootstrap incident and the active Night prompt that depends on private intent/execution contracts.
Ordinary path text is expressly permitted and is not a residual-exclusion reason.
The source checkout remains dirty and untouched; none of its files were deleted.

## Parked decisions and continuation

held-followups.md records baseline CI recovery requiring separate scope and the original public a9/privacy40groups hold.
The verbatim current ask-user snapshot is nm-01M78R2K4XX6Q044J4AW2EZH38-findings.txt, ids ci-1,ci-2,ci-3,ci-4,ci-5,ci-6,ci-7.
Firstmate instruction007 explicitly parks this run and forbids approving/skipping/waiving red CI or expanding into broad runtime fixes.
No gate response is executed; no green or complete-publication claim is made.
The shared daemon and same run remain retained; this worker's temporary argv observer and bounded driver have ended at the gate.
Private incident evidence lives under this task directory's docs/postmortem/.
Canonical postmortem reviewed-hash/guidance updates in /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ remain outside worker write scope and outstanding with firstmate; no installed-copy edit was made.

Paste-ready Cursor continuation:
Read the current launch brief/inbox, final-parked-receipt.json, held-followups.md, final-report.md and the verbatim CI findings. Preserve same run 01M78R2K4XX6Q044J4AW2EZH38, clean pushed head 875beae328ffeece843fa75a4d82f10b98c5eb88, original backups and branch custody. This run is deliberately parked at CI fix_review with seven red ask-user findings; do not approve/skip/waive, abort/restart, manually edit/commit, merge, import public a9 or change approvals. Await a new firstmate-authorized baseline recovery scope before using any pipeline response. If scope is supplied, restart only the task-local argv observer, pass the authorized instructions through no-mistakes axi respond --step ci --action fix --findings ci-1,ci-2,ci-3,ci-4,ci-5,ci-6,ci-7 --instructions <authorized-scope>, without --yes, and let the pipeline own all work. Preserve local native Codex Sol medium and independently inspect all new same-head hosted check records, including duplicates. No green claim is permitted while any failed or pending check remains.

Exact automated evidence commands: unchanged /home/kevin/scripts/privacy-gate check --repo <isolated-root> --tree c50d283b8035936bfb9a10b427fc3e8781f818e4 --show-values --json; bash bin/fm-doc-audience-check.sh; git diff --check 138cf11a..HEAD; git bundle verify <task>/pre-rebase.bundle and <task>/admitted-checkpoint.bundle; gh-axi all-check and workflow API projections bound to 875beae328ffeece843fa75a4d82f10b98c5eb88; original source hash comparisons; actual run-owned argv capture.
Manual evidence plan: inspect current root preference pointer and archive disclaimers, check exact PR target/head/draft and Intent omission, inspect every failed-job assertion alongside pipeline attribution, retain all52residual paths, and honor both held scopes. No actual rebase, product account operation or model-compliance trial is authorized by these checks.
Conventional Commit status: eight chronological commits already exist; no additional commit is proposed while the pipeline owns the branch.
