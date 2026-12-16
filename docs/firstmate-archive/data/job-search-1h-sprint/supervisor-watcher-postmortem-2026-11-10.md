# Watcher checkpoint invocation rejected

The approved job-flow implementation requires bounded supervision of its existing worker. The first checkpoint invocation was denied before execution by the PreToolUse watcher-nested guard because it included an inline FM_HOME assignment. No watcher process was started by that denied call.

## Evidence and impact

The command was FM_HOME=/home/kevin/coding/firstmate bin/fm-watch-checkpoint.sh --seconds 180. The guard said a protected watcher command must not run through a wrapper, substitution, or compound command. The prior wake acknowledgement succeeded. Durable implementation steering was delivered successfully. Job implementation state is preserved; monitoring repair was delayed.

## Status and next step

Use the exact standalone checkpoint command from the active home, with no inline assignment or wrapper. Verify the checkpoint result and continue the emitted wake protocol. This is an invocation correction, not an authorization to change the guard.

## Learning and publication boundary

Tracked incident recording/learning updates are deferred: this is an operational private draft in a user-role Firstmate home and the authorized project is OpenClaw; no Firstmate shared-source publication is authorized. Keep this record with the task. The separate earlier planning read found that this Firstmate checkout has no .agent/PLANS.md; no retry or reconstruction was attempted.

## Resolution evidence

The exact standalone bin/fm-watch-checkpoint.sh --seconds 180 command started successfully and returned a fresh job-search task status signal. Its subsequent drain surfaced sequences110/111 and verified implementation setup. The wrapper rejection was corrected without guard/config changes. FM_HOME was unset, so the script correctly defaulted to this tracked home. Prior-knowledge query watcher-nested protected watcher wrapper environment assignment returned unrelated broad matches; none was applied. The observed guard message and successful standalone command establish this invocation correction. This is a known documented command-shape restriction; no new product remedy is proposed. Tracked report/learning registration remains pending under the stated user-role/scope boundary.

## Related sandbox-only service diagnostic

A read-only no-mistakes daemon status call in the sandbox returned connect operation not permitted for the existing Unix socket. This is not evidence the daemon is down and authorizes no restart/update. Read-only elevated status is the next diagnostic, as with the successful elevated worker-state read. No global repair or credential change is proposed.

## Authentication probe parsing failure

The tool-free ambient Claude readiness call completed, but the diagnostic wrapper raised AttributeError because JSON output was an array rather than the assumed object. The raw response was not printed or retained, and no successful/failed provider verdict is inferred. Credentials were not changed. Local claude auth status separately reports signed in, and elevated no-mistakes daemon status confirms running pid2570. Next: validate object/array result extraction locally before a single corrected readiness probe; keep the publication blocker open until evidence exists.

## Corrected authentication diagnostic result

Object/array extraction passed three local assertions. The corrected tool-free probe returned an array containing an explicit error result and OAuth401, exit1. This is a deliberately checked failure-path outcome, not proof of daemon failure. No credentials/account/daemon changes or pipeline retry were performed. Raw output was not retained; sanitized observations are in reviewer-readiness-2026-11-10.json. The diagnostic parsing error is resolved; the existing external auth blocker is confirmed current.

## Historical decision key close refused

After the Codex-only correction was durably delivered, a separate clarification with --resolve-key nm-oauth401 was refused because no such open decision remains. Nothing was sent by that refused call. The latest drain already had no OPEN DECISIONS entry; attempting to close a historical key was unnecessary. Do not resend or invent a key: the substantive current Codex-only instruction was delivered successfully without that key, and the obsolete Claude-login request is withdrawn in the updated brief. No task data or implementation was discarded.

## pnpm fixer readiness and narrow artifact lookup correction

The first Codex fix round made no changes because pnpm was absent and the pipeline worktree had no installed dependencies. Daemon PATH has Node18.19.1, while this job workflow specifies Node22-compatible execution. The installed pnpm9.15.4 runs by absolute path but was absent from the daemon PATH. A previously absent user-bin pnpm launcher now exposes the existing pnpm and scopes its child PATH to the installed Node22.15.0; the global Node executable, daemon environment and running daemon remain unchanged. Under the actual daemon PATH, pnpm --version returns9.15.4 and pnpm exec node --version returns22.15.0 in an isolated temporary package, with no dependency install/network/model call. Proof: codex-validation-2026-11-10/daemon-pnpm-readiness-proof.json. Pipeline must install its own worktree dependencies, then apply fixes through the supported gate.

An attempted read of fixer-pnpm-unavailable.txt at the task root failed because the report reference was relative to a nested validation directory. The current report and measured readiness establish the failure without relying on that missing path. Do not repeat guessed artifact reads; use actual directory/provenance references. This lookup had no effect on code/config/custody.
