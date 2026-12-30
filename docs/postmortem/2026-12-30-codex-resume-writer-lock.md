# A live Codex exec session blocked interactive resume

The suggested resume command opened a read-only view while the detached orchestrator still owned the thread. The user could see progress but could not send input. A targeted stop and retry restored the interactive prompt. The handoff helper below checks the owner before a future retry.

## Lookup and diagnosis

The queries `thread-writer-locks` and `codex resume read-only open another app` found no matching remedy. The Firstmate zombie finding is activation pending and concerns a dead supervisor. The console readiness finding concerns a VM. Neither describes this live writer. The permanent-fix lookup for `codex resume writer lock` matched only pinentry.

The user saw “This conversation is open in another app” and a retry prompt in Codex 0.180.0. The older detached `codex exec` held an exclusive FLOCK on the exact thread file. Its process and open file descriptors agreed with the original launch log. The newer terminal was running `codex resume` for that UUID. I had checked that the orchestrator was running, but had only tested the resume command's help. That missed the writer conflict.

## Live recovery

With the user's approval I interrupted the identified older process through a pidfd with a five-second grace period before any termination signal. The newer process survived. After the lock cleared I retried in that terminal. The input prompt returned in the correct checkout and the shared app server acquired the lock. This proves interactive access, not continuation of an interrupted turn. No lock file was removed.

## Prevention and limits

For interactive supervision, start an interactive Codex terminal and attach to that terminal. For detached runs, report the log while the writer is active. Before suggesting resume, inspect the exact thread with `bash ~/.agents/skills/postmortem-memory-fix/scripts/fix-codex-resume.sh UUID`. Replace UUID with the session ID. A free check is a point-in-time observation. Confirm the actual prompt after retry.

If the user explicitly wants the waiting terminal to take over, add `--release PID --dry-run` with the reported owner PID. Remove only `--dry-run` to interrupt the verified older writer. This can interrupt an unfinished turn. Press R in the waiting client and verify the correct project. Never delete a lock, stop a shared server, or signal all Codex processes.

The helper targets Linux and a direct `codex resume UUID` invocation under the same local account. It requires a matching newer process, kernel writer ownership and a pidfd. If the holder changes, recheck. The script does not type into terminals or automatically restart work.

## Verification

The initial five tests failed because the helper was absent. They passed with real advisory locks and disposable processes, including preservation of the newer resume, a different writer and a shared server. A read-only live check identified the current shared server as protected. The registry test initially reported an unknown fix ID. The [test suite](../../tests/test_codex_resume_lock.py) also exercises the approval gate and a disposable authorized release. See the [plan](../../plans/codex-resume-writer-lock.md) for final verification and the pre-existing coverage failure.

## Registration note

The initial insertion guard found 421 occurrences of a findings key and stopped before writing. A lookup for “nested ledger findings marker assertion” found no relevant procedure. Scope the marker to the single top-level array and compare the parsed documents to verify that only the intended records were added.

The source registry passed but its installed copy exited 2 with an invalid reference to `blood-ui-input.md`. Searching “invalid or missing reference installed sync-paths” found no applicable fix. The existing file was tracked but absent from the exact install list. A directory comparison showed this was the sole missing reference. Add that source to the allowlist and verify every registered reference is included.
