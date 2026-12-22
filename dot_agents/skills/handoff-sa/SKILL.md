---
name: handoff-sa
description: Use for handoff-sa, "1214 sa", or after plan approval: hand plan cards to 1214 opencode workers, monitor, verify done-checks, retry once, report.
---

# handoff-sa

The current session orchestrates, in Claude Code or OpenCode alike. 1214
(`opendesign/deepseek-v4.1-flash-eco`) is the subagent: one card
per fresh `opencode run` process. The orchestrator never implements a card unless
the user says so.

## Preconditions

- The plan is git-tracked: `git ls-files --error-unmatch plans/<slug>.md` exits 0.
  Otherwise stop and commit it first (see the `plan` skill).
- Each card names owned files, a done-check and a commit subject.

## Default: one worker at a time, in card order

Run cards in the main checkout, never parallel and never in a worktree. The
worker commits with `git add <owned paths>` then
`git commit -m "<subject>" -- <owned paths>`; never `git add -A` or
`git commit -a`; it does not push.

1. Launch in the background:
   `handoff-sa plans/<slug>.md <card-id>`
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
   commit that, then fetch-rebase-push. Start the next card only now.

## Swarm: only when the user says "swarm"

Run cards with disjoint owned files in parallel, each in worktree
`.worktrees/<slug>-<card-id>` on branch `<slug>-<card-id>` (see `xqc-swarm`),
via `--dir`. Rebase each branch onto `main`, rerun its done-check, then
`git merge --ff-only` and push. Never swarm unprompted.

## Review: only when the user asks

After a card passes its done-check, before merge or push, either:
- run `/code-review` on the card's commit or branch; or
- `handoff-sa --review plans/<slug>.md <card-id> [--dir DIR]`: a fresh read-only
  1214 worker reads `git show HEAD` and reports numbered findings.
Apply real findings through a new `--retry-note` run, then recheck. Skip when not asked.

## Report

Refer to each worker by its task name, never a code like `A2`.
Per card: PASS/FAIL, commit SHA, done-check output, out-of-scope files, log path.
