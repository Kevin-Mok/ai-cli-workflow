Kevin, the fail-closed Discord continuity candidate passed offline verification. The two-real-session check remains for Charlie’s isolated lab.

## Three direct verification commands

Run from the dedicated worktree with the disposable lab variables set as documented. No sudo is needed. After the offline checks pass, stop lab bridge A and run:

python3 bin/fm-discord-bridge.py --plain --config "$config_b" --journal "$journal_b" --rollover-from "$journal_a" --previous-thread "$thread_a"

**Expected:**
```text
Previous journal retired. Fresh journal ready for the selected session.
```

python3 bin/fm-discord-bridge.py --plain --config "$config_b" --journal "$journal_b" --outbox "$outbox" --check

**Expected:**
```text
Discord identity, private channel and exact Codex conversation verified.
```

Start lab bridge B with the fresh journal and outbox. Queue the status once with a fresh publication UUID:

printf '%s\n' 'Synthetic continuity check complete.' | python3 bin/fm-discord-bridge.py --plain --config "$config_b" --journal "$journal_b" --outbox "$outbox" --publish "$publication_id" --thread-id "$thread_b" --workspace "$workspace"

**Expected:**
```text
Firstmate status queued for the selected session.
```

Discord should show exactly one `Firstmate: Synthetic continuity check complete.` message, including after B restarts.

## Verified

The dirty baseline ran 18 bridge tests. Seventeen passed, and the privacy test reproduced the leak with a synthetic marker. The candidate passed all 19 bridge tests and the documentation regression. Targeted ShellCheck, Python parsing, documentation inventory, and diff checks passed. [Runner output](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/state/discord-continuity-runner.txt) · [Bridge tests](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/tests/fm-discord-bridge.test.sh)

bash bin/fm-test-run.sh tests/fm-discord-bridge.test.sh tests/fm-documentation-audiences.test.sh

The mock transport verified forged transcript silence, one deliberate publication across restart, no prior-session replay, and owner input reaching the exact selected thread. This run made zero Discord requests or sends and accessed no real session history or secrets. The real-session check and repository-wide suite remain unrun. The local incident report’s external ledger registration remains pending under the worktree-only restriction.

## Use

Keep decisions and task state in a private local handoff. Give the fresh primary only the approved task context it needs. Keep the same journal and outbox on restart to retain delivery receipts. Charlie’s Jarvis publication stays on its separate authorized path. [Isolated smoke test](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/docs/smoke-tests.md#private-discord-conversation) · [Operator runbook](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/docs/configuration.md#private-discord-conversation-with-codex)

## Implemented

Raw transcript mirroring is removed. The optional owner-only outbox accepts one printable status line of up to 280 characters for the exact thread and workspace. Opt-in rollover retires the previous journal, preserves its receipts, carries the owner intake cursor forward, and refuses unresolved deliveries. Production, live bindings, Git staging, commits, and pushes were untouched. [Candidate plan](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/plans/discord-codex-bridge.md)