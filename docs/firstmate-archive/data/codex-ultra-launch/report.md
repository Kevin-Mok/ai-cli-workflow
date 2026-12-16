# Native Codex Ultra local compatibility repair

This local operator patch permits the prepared integration sprint to use the standard Firstmate spawn path with native Codex Ultra.
This worker has not launched the integration sprint; firstmate owns that separate launch and its status.

## Scope and atomic plan

- [x] Verify disposable worktree isolation and capture the initial clean Git state.
- [x] Create `fm/codex-ultra-launch` before edits.
- [x] Check installed native Codex catalog and configuration parser.
- [x] Add defining executable RED regression through standard `fm-spawn.sh`.
- [x] Add the smallest model-scoped validation and launch-flag patch; preserve Pi behavior and refuse unsupported combinations and raw launches.
- [x] Update existing owner header/help and Codex adapter reference.
- [x] Canonical lint, docs audience and syntax checks passed.
- [x] Complete focused dispatch test passed under existing Node 23.6.0 (578601 ms).
- [x] Committed the six scoped files; clean named branch and fast-forward ancestry verified.

## Initial state and evidence

Code root: `/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/2/firstmate`.
Both `pwd -P` and `git rev-parse --show-toplevel` resolved to this disposable task worktree.
Initial `git status --short` was empty; initial HEAD was `bf05a4fcd69b8bb27f261177eac4abb57f98aa1b`.
The primary checkout was not edited.

Native `codex --version`: `codex-cli 0.167.0`.
`~/.codex/models_cache.json` identifies `gpt-6.1-sol`, includes `ultra` in `supported_reasoning_levels`, advertises the `fast` additional speed tier and priority/Fast service tier.
The existing global configuration has `service_tier = "fast"`; it was read, not modified.
`codex -c 'model="gpt-6.1-sol"' -c 'model_reasoning_effort="ultra"' app-server --print-startup-config` exited 0.
The installed CLI's generated protocol schema describes `ReasoningEffort` as a nonempty string advertised by the model.
No inference prompt or integration sprint was submitted by this worker.

## Reproduction and implementation

`bash bin/fm-test-run.sh tests/fm-spawn-dispatch-profile.test.sh` initially exited 1 at the new native Ultra test: expected exit 0, got 1, with the previous Pi-only validator refusal.
See `red.log`.
The first GREEN assertion passed and captured native launch argv containing `codex --model 'gpt-6.1-sol' -c 'model_reasoning_effort="ultra"'`.
The standard local-only spawn regression also verifies metadata, omission of Pi-only flags, preservation of the ambient service tier, and refusal of raw native Codex Ultra launch.
Existing refusal cases now also cover other Codex models, similar model names, default model selection, and another harness using `gpt-6.1-sol`.
Existing Pi and Pi-signed Ultra tests remain in the focused suite.

## Postmortem lookup and lint dependency

Queries `ultra` and `codex ultra reasoning effort` yielded no applicable effort compatibility remedy; broad Codex matches concerned unrelated isolation, trust and UI behavior.
The defining RED test is intentional and exempt from incident recording.
The first canonical lint attempt could not start because ShellCheck was absent from PATH.
The read-only search for `ShellCheck not found` returned unrelated incidents; none applied to the missing local executable.
Pre-existing pinned tools were found under `/home/kevin/coding/firstmate/data/unattended-e2e-trial/tools` (ShellCheck 0.11.0 and actionlint 1.7.12), and canonical lint was rerun with that directory prepended to PATH.
No package was installed.
See `lint-incident.md` for the living incident and the scope restriction on updating tracked cross-project learning.

## Documentation and review notes

The adapter reference is the existing agent-only owner for Codex flags, and script headers own executable validation and launch mechanics.
The generic configuration docs already defer Ultra scope to those owners and need no change.
README pre-commit gate: operator setup, use, and linked harness documentation remain accurate for this patch.
Its pre-existing hierarchy lacks a `Tech Stack And Why Chosen` section before Quick Start; fixing the unrelated public README exceeds this task's narrow operator-patch scope, so this nonblocking gate finding is reported here.
No AGENTS.md changes, global configuration changes, new packages, publication, merge, or independent review were performed.

## Verification so far

Canonical `bash bin/fm-lint.sh --telemetry .../lint.tsv` with the existing pinned-tool PATH prefix exited 0 (three changed shell roots, three workflow files, 22 seconds).
`bash bin/fm-doc-audience-check.sh` exited 0: `ok surfaces=141 local_links=1193`.
`bash -n` passed for both changed production scripts and the focused test; `git diff --check` passed.
`main` is already an ancestor of the initial task HEAD, so no rebase is needed.
The learning helper `check --postmortem .../lint-incident.md` returns `new` as expected because this worker may not write to the cross-project tracked learning ledger.

## Risks and rollback

The addition intentionally accepts only the exact native `codex`/`gpt-6.1-sol` pair for Ultra; existing Pi-native model handling is unchanged.
Native parser and catalog evidence plus captured launch argv establish launcher compatibility; actual model execution and throughput are not verified by this worker; firstmate owns the separate integration launch.
The workaround is opt-in through this worktree's script path; using the original code root restores the prior launch behavior.
The worktree must remain present while its scripts are used.

## Delivery

All scoped verification is complete; preparing the local commit `fix(harness): support native Codex Ultra launches`.

Safe launcher entry point:
`/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/2/firstmate/bin/fm-spawn.sh`.
Firstmate should invoke this script with `FM_HOME=/home/kevin/coding/firstmate` and its existing prepared sprint arguments plus `--harness codex --model gpt-6.1-sol --effort ultra`.
The script code stays in the task worktree while operator state remains under the explicit FM_HOME.
`FM_HOME=/home/kevin/coding/firstmate bash bin/fm-spawn.sh --help` exited 0 and reports the native Codex Ultra flag; see `spawn-help.txt`.
This worker does not execute that launch.

Native launch argv captured by the regression (fixture-specific paths are in `native-launch.txt`):
`codex --model 'gpt-6.1-sol' -c 'model_reasoning_effort="ultra"' --dangerously-bypass-approvals-and-sandbox --disable hooks -c 'notify=<existing task notify command>' '<encoded launch-brief doorbell>'`.
The approval flag here comes from the existing fixture's default posture; this patch changes neither approval behavior nor the ambient Fast service setting.

Exact automated validation commands are in the test/log evidence above; the only future manual check is the separately authorized integration sprint's normal launch and observed effective model/effort/service tier.
No additional manual launch is part of this prerequisite repair.

Suggested commit: `fix(harness): support native Codex Ultra for gpt-6.1-sol`.
A future editor can use this bounded prompt: "Use this worktree's committed patch and evidence to launch the already prepared sprint through fm-spawn with explicit FM_HOME, native codex gpt-6.1-sol and ultra; preserve existing service tier, delivery posture and operator state. Do not broaden model support or modify the primary checkout."


Outstanding learning registration: `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/sources.json` needs the private lint and source-lookup report hashes/aliases with explicit no-new-learning decisions.
The checks were run; the lint incident is new, and the other private notes are ineligible for that helper outside its incident-report layout; registration remains for firstmate because the worker cannot write there.
This path is outside the worker's authorized writes; no installed skill copy was edited.

A harmless failed read of guessed `bin/fm-home-paths.sh` is documented in `2026-11-06-source-lookup.md`; actual root selection lives directly in `bin/fm-spawn.sh`.

## Launch milestone sent to firstmate

The defining native Codex Ultra standard-spawn case passed, including emitted model_reasoning_effort, native-only flags, ambient service-tier preservation, and raw-launch refusal.
Canonical lint passed with ShellCheck 0.11.0 and actionlint 1.7.12 (3 shell roots, 3 workflow files).
At firstmate instruction 001, both launch scripts were frozen pending confirmation that the sprint launch finished; their content hashes are in `frozen-scripts.sha256`.
The remaining focused suite continues before final commit, without weakening or skipping checks.

## Full focused suite environment failure and retry

The first full suite reached the existing Pi worker-registry TypeScript import fixture, then exited 1 at 390504 ms because the default Node 22.15.0 rejects `.ts` imports without type stripping.
The native Codex Ultra defining regression, Pi/Pi-signed Ultra/rejection/batch cases, and previous native Codex flags/approval/hook cases had passed.
See `2026-11-06-pi-fixture-node.md` and `green.log`.
A pre-existing Node 23.6.0 passed a minimal typed-module import probe, so the complete unchanged suite is rerunning with that existing runtime on invocation-local PATH; see `green-node23.log`.
Both launcher scripts remain byte-identical to the frozen hashes sent at the launch milestone.

## Separate sprint runtime investigation

Firstmate requested a read-only investigation of the real launch exit while the final focused test reruns.
`allocation-diagnosis.md` records the initiating session-prefix alias bug, disproved version-compatibility hypothesis, exact-context workaround, agent-free process snapshot and missing-metadata recovery boundary.
The queued sprint priority is LinkedIn alert email -> existing ingestion/dedupe -> Discord with replay/retry checks; this worker made no sprint changes or launch.

## Additional local adapter compatibility patch

At firstmate instruction 006, add the minimal canonical-session-name repair in `bin/backends/tmux.sh` and an executable RED/GREEN case in the existing real tmux smoke test.
Both were implemented and the full adapter smoke passed before instruction 007 selected native current-session context instead for immediate launch.
The repair leaves that current-session branch and all exact guards unchanged.
All three launch code files are frozen, recorded by `frozen-all-launch-code.sha256`; no further launch-code edits will occur during firstmate's runtime continuation.

Final canonical lint on all five modified shell roots passed with pinned ShellCheck 0.11.0 and actionlint 1.7.12; `lint-final.tsv` records result_exit=0.
The final real adapter smoke with the lint-clean test assignment passed (`tmux-green-final.log`).
The Node 23.6.0 full dispatch retry has now passed the original TypeScript import failure.

Firstmate instruction 008 reports the real LinkedIn email -> Discord integration sprint successfully launched with native Codex gpt-6.1-sol Ultra through the standard path into OpenClaw slot 2.
The failed @62 shell and its slot claim remain retained under firstmate's explicit ownership record, and this worker has never sent Enter there.
No runtime launch or throughput verification was repeated by this worker.

## Final verification evidence

- Full `tests/fm-spawn-dispatch-profile.test.sh`: exit 0, 103 reported passing assertions, 578601 ms, no gate skips (`green-node23.log`).
- Existing `tests/fm-backend-tmux-smoke.test.sh` with new canonical-selection case: exit 0, 906 ms (`tmux-green-final.log`); private tmux server only.
- Final canonical lint: pinned ShellCheck 0.11.0, five changed shell roots, pinned actionlint 1.7.12, three valid workflows, exit 0 (`lint-final.log`, `lint-final.tsv`).
- Documentation audience check: exit 0, 141 surfaces and 1193 local links (`docs.log`).
- Shell syntax and staged whitespace checks passed.
- All three production launch files match the frozen content hashes.
- The full dispatch run emitted a nonfatal existing-fixture diagnostic for absent `profile-lavish-ambient/pane.log`; that case and the suite still passed. No assertion was weakened.
- No full fleet suite, independent review, package installation, push, remote issue, contribution or merge was performed.

Reproduction uses the existing runtime only for the focused suite: `PATH=/home/kevin/.local/share/fnm/node-versions/v23.6.0/installation/bin:/home/kevin/coding/firstmate/data/unattended-e2e-trial/tools:$PATH bash bin/fm-test-run.sh tests/fm-spawn-dispatch-profile.test.sh`.
Canonical lint uses the existing pinned-tool directory on invocation-local PATH; it changes no global configuration.

Remaining housekeeping outside worker write scope: reviewed hashes/aliases and explicit no-new-learning decisions for the private lint/source-lookup/runtime incident reports must be registered in `/home/kevin/linux-config/dot_agents/skills/postmortem-memory/sources.json` by firstmate if required.
This does not prevent the scoped patch commit; the runtime sprint launch has already succeeded according to firstmate instruction 008.

Final learning-helper results: `lint-incident.md` is new/unregistered; the private source-lookup, Node fixture and allocation notes are ineligible under the helper's incident-layout policy.
Their exact JSON results are retained beside the reports; no cross-project ledger write or successful learning registration is claimed.
Firstmate owns the already existing sprint postmortem and can route the confirmed runtime diagnosis there.

Commit milestone: `fix(harness): support native Codex Ultra launches` contains the exact model-scoped Ultra support, canonical tmux session selection, focused regressions and Codex adapter reference.
All implementation, tests, owner documentation and verification are complete; there is no implementation blocker.
Local commit and clean-branch confirmation follow immediately; no publication or merge is authorized.

## Ready local branch

Commit: `f520ccb3` (`fix(harness): support native Codex Ultra launches`).
Branch: `fm/codex-ultra-launch`; its named ref equals HEAD.
Fresh `git status --short` is empty, and `main` remains an ancestor of the committed task HEAD.
All three launch-code files still match the frozen hashes; the primary checkout is untouched by this worker.
No push, remote operation or merge occurred.
The existing native Codex/Pi validators were rerun after commit: supported native Codex and Pi Ultra exit 0; unsupported native Codex model `gpt-5` exits 1 with the actionable model-scoped refusal.
Ready branch and code root are safe for the established local operator workaround; retain this worktree while its scripts are in use.
