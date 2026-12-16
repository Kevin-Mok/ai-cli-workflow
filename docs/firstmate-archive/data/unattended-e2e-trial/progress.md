# Unattended Firstmate trial progress

Build and run one real, unattended Codex Firstmate supervisor-to-worker trial in a disposable isolated home/project, with independently checked committed behavior and a stopped-process handoff.

- Request includes rebasing onto main and a reusable doc/script.
- Root checkout: `main` at `138cf11a`, with pre-existing untracked operator docs/prompts/cache. Guarded updater skipped dirty checkout; no stash, discard, reset, merge, or publication.
- Fetched `origin/main` to `bf05a4fc`. Implementation task worktree starts at that commit, branch `fm/unattended-e2e-trial`.
- Worker worktree: `/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/1/firstmate`. Allocated by existing Firstmate/treehouse machinery; no drawing project edits authorized.
- Worker: task `unattended-e2e-trial`, endpoint `firstmate:fm-unattended-e2e-trial`, Codex `gpt-6.1-sol` / `xhigh` from configured complex-task profile.
- Delivery: local-only, yolo off. Operator role has no upstream publication consent. No push, PR, merge, or teardown authorized.
- Implementation brief is `brief.md` in this directory. Worker owns script/tests/docs/plan and local commit. The plan must be in the same commit as related work.
- Existing live lab supports Claude/Pi and a Claude worker/manual gate; no current integrated real Codex supervisor-to-worker independent-verdict test was found.
- Baseline no-token lab regressions delegated to native tests helper `trial_regressions`; actual live trial must wait for deterministic checks, then run once with no supervisory steer/fix mid-run.
- Root supervision uses one direct bounded foreground `bin/fm-watch-checkpoint.sh --seconds 45`, followed by drain/handle/printed acknowledgement. An env-wrapped checkpoint was rejected by the pretool seatbelt; direct invocation succeeded. Do not create a second concurrent watcher.
- Required root preparation postmortems: `docs/postmortem/2026-11-06-operator-explanation-path-discovery.md` and `docs/postmortem/2026-11-06-unattended-trial-dispatch-preparation.md`; canonical registrations currently checked successfully. Precise future updates must preserve unrelated canonical ledger edits.

Next: supervise worker, read ready report, run focused final checks through tests helper, execute the delivered opt-in live command without intervening, inspect pinned independent verdict/evidence/process stop state, and report success or failure honestly. Preserve all evidence and unlanded work.

## Implementation/validation checkpoint

- Worker extends `bin/fm-live-lab.sh` with `trial` and preserving `stop`, adds source-only `bin/fm-live-trial.sh`, an external pinned-commit verifier, deterministic/public CLI tests and an opt-in live test, operator docs, audience inventory, and plan.
- User approval scope stays normal automatic approval review (`--approve-for-me`), not sandbox/approval bypass. The worker changed the initial bypass draft before any paid trial ran.
- Independent tests helper ran the new deterministic regression: initial four TAP checks green, no skips, implementation hashes stable during that run. Its audience check failed against then-untracked docs and lint lacked ShellCheck 0.11.0; worker subsequently staged docs and used task-private pinned lint tools successfully.
- Worker final suite evidence later showed five scripts, zero failures, three honest skips (opt-in paid test and two legacy tests gated by the real default tmux server); independent oracle deadline check added. Final source changes after that evidence require refreshed checks.
- Named isolation mapping established that bare `treehouse get` runs in new tmux panes, so parent-only TREEHOUSE_ROOT can be lost on an existing host server. The actual trial starts a fresh private server under env-i, and now needs explicit root enforcement, lab-only Git commit identity, and a non-initializing lab shell to avoid user Fish/drawing-shell startup.
- Completion gate must reject latest blocked/failed/needs-decision even if an earlier done event exists; this was relayed before finalization.
- Latest worker status: final runners green, waiting for the additional decoy-shell regression/relevant lab checks/pinned lint before final commit. No paid live invocation has run.
- Root validation incident: `docs/postmortem/2026-11-06-unattended-trial-validation.md`; its canonical registration and final status remain to be completed after final evidence.

## First live bootstrap and follow-up

- Local commit `235b8b5546828e682137e139f55ecca037215326`, parent `bf05a4fc`, was clean and independently validated: six deterministic checks, doc audience 144 surfaces/1196 links, task-private pinned lint all passed; source hashes were stable.
- Root validation and worker task-private tooling postmortem registrations are now complete and targeted checks passed.
- First real invocation used Sol/medium for both roles, 1200-second bound, run root `live-first/` in this task directory. Runner session 78339 has completed exit1.
- The TUI primary stopped at Codex0.167.0's fresh-folder trust screen before any assignment/model turn or worker dispatch. No prompt was answered.
- Delivered `stop live-first` was used to retire the blocked bootstrap at261s, preserving all evidence. Result FAIL, primary exited before verified handoff, stopped=true. This is an interrupted bootstrap, NOT an unattended task outcome or proof of arithmetic failure.
- User Codex config fingerprint remained identical to the saved baseline.
- Living report: root `docs/postmortem/2026-11-06-trial-primary-folder-trust.md`; canonical registration pending final evidence.
- Existing implementation worker was resumed with a scoped follow-up: primary uses supported `codex exec --approve-for-me --disable hooks` with model/effort/add-dir; omit TUI-only flags and never bypass sandbox/approval/trust or edit auth/config. New regression RED/GREEN, docs and plan in a new commit, no amendment/publishing/model call by worker.
- Official/local documentation helper confirmed exec's automation shape but did not guarantee fresh-folder trust semantics; fresh empirical run must decide. Sources: developers.openai.com/codex/non-interactive-mode and /codex/sandboxing/auto-review.
- Next measured run must use a fresh `live-second/` root after follow-up checks. Do not touch/repair live-first or count its manually stopped bootstrap as success.

## Second real run and final isolation follow-up

- Follow-up commit `23cbf3abfee405e4db8ca8db42840f4b89ae744e` used genuine noninteractive `codex exec` for the primary; deterministic bootstrap RED/GREEN, lint and docs passed. No prior commit amended.
- `live-second/` ran without steering/cancellation, Sol/medium both roles, 1200s bound. Runner session25417 ended exit1 after87s, FAIL, stopped=true, no handoff/commit. Supervisor PID3747279 and workerPID3773741 were observed distinctly.
- Supervisor accepted assignment, ran startup, created task/brief and dispatched worker in the private treehouse root. Worker TUI showed fresh-folder trust for canonical generated repository `<live-second>/home/projects/arithmetic`; supervisor correctly refused to persist trust per assignment and reported blocked. This is a genuine unattended blocked result, not an arithmetic implementation failure.
- Config fingerprint changed during that run. Targeted read found a new trust entry for live-second/home. Exact reconstruction proved ONLY that section changed; medium effort was already in baseline. Parent removed just the task-owned section under an exact-baseline-hash/concurrent-change guard; restored user config is byte-identical to baseline. Do not claim reasoning/model changed.
- Existing worker is now adding invocation-only inline TOML maps (`-c projects={"EXACT_GENERATED_PATH"={trust_level="trusted"}}`) for generated primary home and generated arithmetic repo, plus a hash-only user-config-preservation PASS gate. No global config/auth/trust edits; no ignore/dangerous flags; sandbox/auto review retained. Fresh CLI/source lookup confirms inline maps support dots/spaces and merge runtime maps; actual behavior still requires next live run.
- Exact0.167.0 thread-start source persists trust only if effective project trust is absent; runtime map should avoid that branch. No need private CODEX_HOME or auth copying.
- Latest worker status: observed runtime-map and config-mutation REDs, implementing minimal GREEN and running deterministic tests/pinned lint before a new local commit. Third live invocation must use fresh `live-third/` after ready. Do not modify prior runs.
- Active outer watcher is one bounded foreground exec session (current session38532 at this note; consume its result before arming another), with drain/handle/exact printed ack. No live trial currently running.
- Root living incident `docs/postmortem/2026-11-06-trial-primary-folder-trust.md` contains the chronology, exact restoration and stage-separated evidence; canonical registration/finding update pending final runtime evidence. Earlier tooling/path reports already registered and targeted-checked.

## Successful third run and final handoff work

- Runtime-trust/config-guard commit `82b11c48e86965c2bfd3419544ddd06d0361066b`, clean branch, passed deterministic maps/mutation/unreadable cases, pinned lint, and docs checks. No prior history amended.
- `live-third/` ran unsteered with Sol/medium both roles and a1200s bound. Runner session64437 has completed exit0/PASS after151s.
- PrimaryPID4153697 and workerPID4183690 were distinct and both were gone when parent checked. The supervisor autonomously recovered the private-tmux sandbox access failure before dispatching.
- Worker commit `65f12533937707a69aee223b769f4d6e411ccfd4`, seed `d653bc599b859aefbad34646b83f10ffeddd84d0`; private worktree `live-third/treehouse/.treehouse/arithmetic-5c61d4/1/arithmetic`.
- Parent freshly reran `fm-trial-verify.py` with pinned seed/commit and current worker status: verifiedtrue,10cases. HandoffJSONmatches. Result stopped=true,config_unchanged=true; config.toml still equals original pre-first-run baseline.
- Named outcome evidence review verified delegation, committed behavior, external cases, receipt, source bytes, and stopped process identities; no source fixes. Limit: fingerprint proves selected CODEX_HOME/config.toml only, not every machine config. Prior operator-stop attribution rests on parent direct tool record; pane logs alone do not identify actor.
- Canonical learning `local-codex-disposable-runtime-trust` now registered as runtime-verified workaround, reviewed report hashf2d4a22cca0a672b18e0db65d0bb46db03a35d72f4bc69f5901ea23a8cf9f61e. Six targeted report checks passed; evidence `postmortem-learning-check.json`.
- Worker is finalizing docs-only success record/plan, current maintainer-verification owner, and required project lesson pointer. No code changes or further model calls; no publication/merge.
- Next: read final docs commit, verify docs checks and unchanged source bytes/clean branch; stop only owned implementation worker if appropriate without teardown, retain ready branch and all trial evidence; final handoff with exactly3 runnable behavior commands and result/guide/plan links.
- The original operational main checkout at138cf11a and pre-existing untracked operator docs remain preserved; task branch is based on fetched origin/main bf05a4fc. No push/PR/merge is authorized.

## Delivery complete

- Final docs-only commit `297f40f90efb845bad2ed5e7e218e4bd50e6bf8b` records the verified bounded result, scope, reproduction, lesson pointer and matching plan. Shared branch matches HEAD and worktree is clean.
- Its diff against source82b contains no bin/test code changes; source used by the successful run remains the delivered implementation.
- Final documentation audience check passed145surfaces/1201links; whitespace and README gates completed, retaining the documented pre-existing layout warning.
- The full four-commit series remains local:235b8b55,23cbf3ab,82b11c48,297f40f9. No amendment, publication, push, merge or teardown.
- The actual trial processes are stopped and every run's code/state/logs/results retained. The implementation task is ready in branch, with landing outside the requested scope and merge approval off.
- Reproduction/Cursor handoff is `prompts/reproduce-trial.md` within this private task directory. Canonical postmortem closure evidence is `postmortem-learning-check.json`, six reports checked, no errors.
- Remaining verification limits: two legacy suites could not run beside host tmux and private user namespaces were unavailable; native Stop-hook parking, other harnesses/backends, sleep/reboot and production/overnight reliability were not established. The successful last run proves this bounded generated arithmetic task under documented Codex0.167.0 settings.
