# Sprint launch submission stopped by session prefix alias

The slot allocation succeeded, but the final Enter was refused because the recorded session alias was not an exact session name.
This is separate from the native Codex Ultra patch.

## Observed facts

The original command passed native Codex Ultra validation and prepared a private launch file containing `codex --model gpt-6.1-sol -c model_reasoning_effort="ultra"`.
The retained target resolved to window `@62`, pane `%62`, in actual session `firstmate-drawing-night-2026-11-05` (`$4`).
The staged launch file is `/tmp/fm-job-search-1h-sprint+0a42705083b35b23b4937a1afd16d73451fa457d4fef4831c5b082c8d528a993/launch.s1794003795.3074064.11190.sh`.
Read-only pane capture shows worktree entry, all three setup exports, and the source command still sitting unsubmitted at the bash prompt.
The exact task metadata and status files do not exist.
A recursive process snapshot covering children of every thread in each process found only bash PID 3075103, treehouse PID 3075123 and bash PID 3075375; no Codex or Node process exists in the task pane's tree at that snapshot.
No claim, pane, slot, worktree or task metadata was changed by this investigation.
Both Ultra launch scripts remain frozen.

## Initiating trigger, masking condition and visible symptom

Initiating trigger: launching outside a current tmux context calls `fm_backend_tmux_container_ensure`, whose `tmux has-session -t firstmate` accepts the existing session by prefix, then prints the shortened name `firstmate`.
Masking condition: ordinary tmux window creation, cwd reads and literal sends accept the prefix, so allocation and setup succeed under the wrong recorded alias.
Visible symptom: `fm_backend_tmux_send_key` correctly checks exact target membership before Enter; its exact `=firstmate` lookup fails, spawn exits 1, cleanup removes the provisional record and reports the retained slot claim after the project lock was released.
The cleanup warning is downstream and does not indicate an allocation or lock-acquisition failure.

## Counterfactual and disconfirmation

Through the supported backend loader, `fm_backend_tmux_target_exists firstmate:fm-job-search-1h-sprint` returns 1.
The same guard accepts `@62` and `firstmate-drawing-night-2026-11-05:fm-job-search-1h-sprint`.
Native `list-windows -t '=firstmate'` fails, while `list-windows -t '=firstmate-drawing-night-2026-11-05'` resolves the exact sprint window.
The first hypothesis of tmux 3.4 exact-selector incompatibility was disproved by this full-name counterfactual; do not change or weaken the exact-session guard.
Lookup `Treehouse project lock no longer held slot claim spawn` returned no applicable established remedy.

## Smallest existing supported launch context

There is no explicit session-name override in `fm_backend_tmux_container_ensure`; the supported alternative is a genuine current tmux context.
A token-free read-only `tmux run-shell -t firstmate-drawing-night-2026-11-05:@62` probe loaded this code root's normal backend library and printed both `context_session=firstmate-drawing-night-2026-11-05` and `container_session=firstmate-drawing-night-2026-11-05`.
This establishes that invoking the standard fm-spawn path from that concrete current-session context avoids prefix aliasing without a code change, fake environment, wrapper, raw harness launch or guard bypass.
The probe ran no spawn and sent no keys.

The failed endpoint is agent-free at the process snapshot but has an unsubmitted command and retained worktree claim; preserve it.
A fresh same-ID spawn into the actual session will meet the existing exact window and refuse, and `--relaunch` explicitly requires the missing task metadata.
Therefore there is no supported same-ID preserve-and-reuse retry through fm-spawn in the current recordless state.
Firstmate must reconcile that exact orphan endpoint/claim and restore ownership through its authorized recovery contract before any retry; this worker does not manufacture a record, press Enter, delete, force, rename, or create a duplicate.
Once ownership is reconciled, run the normal spawn/relaunch from the verified exact tmux context, using the existing queued LinkedIn email ingestion/dedupe -> Discord brief.
A permanent container-selection repair is optional follow-up; it is not required to select the exact existing session through current-session context.

## Diagnostic helper limitation

An initial helper sourced the adapter directly without its required loader context and printed missing-library errors.
The authoritative predicate and current-session results above were obtained through `fm-backend.sh` and `fm_backend_source tmux`, as the adapter header requires.

## Main-selected operator continuation

Main instruction 005 records the exact native TMUX context `/tmp/tmux-1000/default,8407,4`, a clean claimed worktree, and a preference to retain the partial shell window under an explicit failed-launch label before standard spawn in the exact session context.
No blocking ownership risk is identified for that supervisor-managed continuation if the exact old endpoint and its claim/lease remain durably recorded and preserved, and the newly launched worker is the sole actual agent.
The old pane still holds an unsubmitted source command: it must never receive Enter later, because that would start an unrecorded duplicate worker.
Keep it inert until the supervisor's guarded cleanup/reconciliation; this worker does not rename it, send keys, release its lease or launch anything.

## Authorized minimal adapter repair and final freeze

Instruction 006 authorized the minimal local operator repair after main's standalone environment probe selected an unrelated session.
Before instruction 007 arrived, the real tmux regression reproduced RED (`firstmate` alias instead of `firstmate-existing`, 83 ms), and the adapter was changed to return `tmux display-message -p -t firstmate: '#{session_name}'` after its existing ensure step.
The entire focused real tmux smoke passed in 805 ms, including exact-session guards, gone-target refusal and grouped/stale-session cases (`tmux-green.log`).
Read-only actual-server proof returned `firstmate-drawing-night-2026-11-05`, and its exact sprint target passed membership; the prior two Ultra launch scripts stayed byte-identical.
Instruction 007 prefers the previously verified native `tmux run-shell` context for immediate launch; its existing current-session branch was not changed by the repair.
All three launch files are now frozen; see `frozen-all-launch-code.sha256`.
No raw Enter or lifecycle send was delivered to the failed @62 endpoint.

## Successful standard continuation reported by firstmate

Instruction 008 reports successful standard spawn of `job-search-1h-sprint` into `firstmate-drawing-night-2026-11-05:fm-job-search-1h-sprint`, isolated OpenClaw slot `/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/openclaw-7c41c4/2/openclaw`, with codex/gpt-6.1-sol/ultra and no-mistakes/off.
The failed @62 shell was retained as `fm-job-search-1h-sprint-failed-launch` with ownership recorded in `/home/kevin/coding/firstmate/data/job-search-1h-sprint/retained-failed-launch.json`; never send Enter there.
This is firstmate-reported runtime evidence, not an independently repeated launch by this worker.
The successful standard retry supports the diagnosis that session selection, rather than Ultra or worktree allocation, caused the first failure.
The launch freeze was released; this worker will finish only existing local checks and commit, without expanding scope or changing launch code further.
