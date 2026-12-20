---
name: handoff-sa
description: Use for handoff-sa, "1214 sa", or after plan approval: hand plan cards to 1214 opencode workers, monitor, verify done-checks, retry once, report.
---

# handoff-sa

The current session orchestrates, in Claude Code or OpenCode alike. 1214
(`opencode-go/deepseek-v4.1-flash#low`, always `low`) is the subagent: one card
per fresh `opencode run` process. The orchestrator never implements a card unless
the user says so.

## Preconditions

- The plan is git-tracked: `git ls-files --error-unmatch plans/<slug>.md` exits 0.
  Otherwise stop and commit it first (see the `plan` skill).
- Each card names owned files, a done-check and a commit subject.

## Per card, in plan order

1. Launch in the background:
   `handoff-sa plans/<slug>.md <card-id> [--dir .worktrees/<slug>-<card-id>]`
   It prints `log: <path>` first.
   - Claude Code: Bash `run_in_background`, then `Monitor` the log.
   - OpenCode: `handoff-sa ... &`, read `tail -n 20 <log>`, then `wait`.
   Never poll with sleep loops.
2. On exit, check it yourself:
   - rerun the card's done-check;
   - `git show --stat HEAD` and read the diff;
   - reject any file outside the card's owned list.
3. Fail: relaunch once with `--retry-note "<failure output>"`.
   Second fail: stop and post an 8-line summary to the user.
4. Pass: tick the plan's Progress, add Evidence (command, exit code, SHA),
   commit that with the card's work, then fetch-rebase-push.

## Parallel cards

Cards with disjoint owned files run at once, each in a worktree
`.worktrees/<slug>-<card-id>` (see `xqc-swarm`). Merge each branch into `main`
by rebase, then rerun the shared check before the next card.

## Report

Per card: PASS/FAIL, commit SHA, done-check output, out-of-scope files, log path.
