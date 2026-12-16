# GitHub CI repair evidence

The repair addresses the failed behavioral jobs in private Firstmate Actions run 47193855754. Its separate branch was cut from private main and submitted as commit 4b0d8032 to no-mistakes run 01M8YVKBVXXAKM77S9J8RRJ2Z2.

- Hosted-version Pi 1.8.0 and Node 24.22.3, with TypeScript 5.9.3, passed both full Pi suites with zero gate skips. The real tmux interaction ran in an isolated Bash environment.
- Actual Rust coreutils reproduced quiet timeout exit 137 and duplicate directory-creation success on the baseline. All 13 checkpoint cases, the 10 fleet-ledger cases, and the full sequence suite passed on the repair. A signal-terminated child returns 143 and deadline expiry returns 124.
- Both undelivered-notification cases reproduced with Rust env and passed with a non-writable stdout descriptor, including a next-drain retry. The full contributions suite and the 74-case work-event agreement check passed. The supervision-host suite got through 43 cases including the hosted failure before its local time cap.
- The complete remote lifecycle suite passed on exact 4b0d8032 with real uutils, including inheritance, auto-relaunch, and retirement. Captured log: `/tmp/fmci.DL6NNPV5/full.log`.
- Full Herdr 0.7.4 and Treehouse 2.0.1 passed concurrent recovery and default refusal. Initial cleanup printed a scratch fixture warning after the test returned success. Source for the reserved-claim receipt was checked against the macOS file_cmds implementation. A macOS runtime check remains pending.
- Coverage, workflow validation, source-aware ShellCheck, the documentation inventory, and the exact staged privacy gate passed. Original site-wide README formatting warnings recur and are outside this repair.

No hosted repair result or merge has been observed. The existing Discord PR retains separate branch custody and an independent live-test gate.

## Validation retry evidence at 16:53 EST

- The pipeline's current `7148930` differs from the submitted `4b0d8032` only by a plan note. It confirmed the Claude handoff case under Node 22.15 with command-scoped `NODE_OPTIONS=--experimental-strip-types`. A clean exact-commit run using Node 24.22.3 passed the same case without the flag, and a longer run passed 54 cases before the local 600-second cap. Logs are `/tmp/fm-ci-proof.yRDC1u94/hook.log` and `hook-full.log`.
- With hosted Node 24.22.3, Pi 1.8.0, TypeScript 5.9.3, npm, and file-search `fd`, the exact-commit full Calm suite returned zero (`/tmp/fm-ci-proof.yRDC1u94/pi-full.log`). The validation worker independently passed the real Pi restore, toggle, export, and restart scenario after selecting a disposable proper `fd`.
- The validator independently passed supervisor notification handoff, unwritable-output retention and next-drain delivery, checkpoint behavior, and the real Rust coreutils sequence check. It is retrying remote inheritance after its scratch directory was created beneath the copied directory. The separate exact-commit full remote suite had already passed with real Rust coreutils.
- The latest real Herdr confirmation is running from `/tmp/fm-ci-proof.yRDC1u94/history` with a separate temporary Herdr server under the short path recorded in `/tmp/fm-ci-proof.yRDC1u94/herdr-ready-root`. Preliminary repeats exposed missing Git history in an archive, long Herdr sockets, then a short local time cap. The current run has full source history, a short path, and a CI-sized time cap. Log `/tmp/fm-ci-proof.yRDC1u94/herdr-final.log`. Its server and named lab are disposable. No user's Herdr session is involved.

## Hosted follow-up at 17:59 EST

PR #3 published `e0b35d3` and GitHub started native macOS and Linux jobs. The original serial 2 undeliverable-output assertion passed on the hosted runner. Later in that same suite, the first dialog-mirror wake was not handled. The new false-success `mkdir` fixture also failed Bash 3.2 parsing in the macOS sweep. The earlier identical-code local GNU/Node 24 run reached and passed the dialog-mirror case before a later time cap at 54 passes. Hosted Mac and Linux logs are available locally as `firstmate-ci-47219657547-macos.log` and `firstmate-ci-47219657547-serial2.log` in the temporary directory. Two workers are preparing independent isolated reproductions while no-mistakes owns the published revision.

Postmortem-memory searches for the exact Bash 3.2 parse and later mirror wake symptom found no matching incident. The language-appropriate validator reminder applies to the fixture, so the counterfactual needs Bash 3.2 itself. The generic timeout and recovery results do not establish a cause for the hosted mirror startup.

The two hosted causes reproduced independently. GNU Bash 3.2.57 reproduced the exact parser error and passed all 469 checked shell files after replacing the pattern with a simple condition. The full lane tests passed with real uutils under Bash 3.2.57 and Bash 5. The exact mirror test passed on unconstrained GNU and uutils. With 12 leftover fixture watcher stacks and two CPUs it failed the same assertion, then retained and handled the queued wake several seconds later. In the matched rerun, retiring the 12 fixture homes at their case boundaries restored the first wake of the exact function, and all boundary and recovery assertions passed. The candidate full supervisor suite is running with all 75 cases in the same order.
