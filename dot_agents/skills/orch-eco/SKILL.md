---
name: orch-eco
description: Use for `orch-eco N`, "orch-eco swarm" or "N ecos": the current session becomes orchestrator of N 1214-eco subagents, fans out, verifies each report, and never implements a shard itself.
---

# orch-eco

`orch-eco 7 <task>` / `orch-eco` on the current task means: fan out N workers,
stay the orchestrator. The current session scopes, briefs, verifies and merges.
Workers do the implementation on `opendesign/deepseek-v4.1-flash-eco` (1214 eco).

## The split

- You write no product code for a shard while N workers exist. Orchestration is
  the job: reading their diffs, rerunning their checks and merging is faster and
  better than doing one shard yourself and losing the plot.
- Deleting your own shard is normal. If a shard is one file or one serial
  dependency, shrink N instead of spawning a filler worker.

## Sizing N

- N comes from the user. `orch-eco` with no number means 3.
- Eco is the whole point, so pass the exact model id
  `opendesign/deepseek-v4.1-flash-eco` to each worker. If this harness cannot
  choose a subagent model, say so and stop; do not silently substitute another
  model or the normal free-first `sa` fallback.
- Cap is 10, and it is machine-wide: CLI eco workers already running count. Subagents
  spawned inside this harness share its process, so `pgrep` cannot see them; count
  those yourself. `pgrep -fc '^opencode run -m opendesign/'` covers other CLI runs.
  Clamp N and say why.
- N cannot exceed real independent shards. Spawn `min(N, ready shards)` and
  report the difference; a filler agent burns tokens and produces nothing.
- Above 5 workers, workers run only their focused done-check. You run the full
  build and test suite yourself, one shard at a time after merge.

## Before the first spawn

Read the task, `git status --short`, and the files it touches. Build a shard
table before launching anything: job name, goal, owned files, forbidden files,
done-check, writer or reader. Workers never share a file, a worktree, a port,
a DB, or an install.

Every writer gets its own worktree under `.worktrees/<slug>-<shard>/` on branch
`<slug>-<shard>` from current HEAD. Readers stay in the main checkout. No
`git stash`; it is shared.

## Briefs stand alone

Workers were not in this conversation. Each brief carries the goal, its owned
and forbidden files, its worktree and branch, the exact done-check command, the
project's conventions and any active user corrections. Name workers after the
job (`preview-loader`), never `A2`.

Require the report: status, branch, files changed, commands with exit codes,
risks, and what was not verified. Forbid `git add -A`, `git commit -a`, pushes,
and edits outside the owned files.

Launch all N in one message so they finish together.

## Verify, then merge

Trust nobody. Rerun every done-check yourself, read every diff, reject any
out-of-scope file. One retry with the failure output; a second failure is yours
to stop on.

Merge one branch at a time in dependency order, run the repository's full checks
after each, then remove the worktree and prune. Lockfiles and shared config
belong to you, not to a worker.

## Report

Short. Per worker: PASS/FAIL, what changed, done-check command and result,
out-of-scope files, risks. Then say what you could not verify. If three workers
fail the same check, stop, post an eight-line summary and escalate instead of
respawning.
