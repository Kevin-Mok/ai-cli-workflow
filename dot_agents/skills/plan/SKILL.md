---
name: plan
description: Use in plan mode or when writing any implementation plan that cheaper workers (1214) will execute; write a decision-complete plan file in the repo.
---

# Plan

The planner thinks hard once so workers think little. Spend planner effort on
decisions, exact interfaces and checks; a 1214 worker
(`opendesign/deepseek-v4.1-flash-eco`) should finish any card without asking.

## Where

- The plan is finished only when Git tracks it: `plans/<task-slug>.md` in a
  Git repository, following `.agent/PLANS.md` when the repo has one. Chat or
  a harness plan directory is a draft, not a plan.
- Target directory is not a Git repository: run `git init` there for a new
  project, or ask which repo owns the plan for existing work. Never leave the
  plan in an untracked directory.
- Commit the plan first (`docs(plan): add <task-slug>`) before any card runs.
  Later checkbox and evidence updates ride in the commit with their work.
- Plan mode changes nothing: write the plan to `plans/<slug>.md` in the owning
  repository and commit it there (Claude, OpenCode/Z.ai included). When the
  active agent cannot write files, stop and say so; ask the user to switch to
  an agent that can. Never draft a plan in a harness plan directory.

## Before writing

- Read the code each card touches. Name existing helpers by path.
- Run `gh-prior-repos` for new tools or features; add a Prior art table.
- Run every command you put in a card once, or mark it unverified.
- Ask the user about any choice that changes scope; never leave "TBD".

## Card format (one per worker slice)

- **ID, goal**: the ID is a short task name (`preview-loader`), never a code
  like `A2`; the goal is one observable outcome.
- **Files**: 1-4 files to create or edit; forbidden files.
- **Contract**: exact types, signatures, CLI flags, file formats, quoted.
- **Steps**: ordered; include code for any non-obvious part.
- **RED then GREEN**: test to write first, the failure it shows, the pass.
- **Done-check**: one deterministic command and its expected output.
- **Commit**: Conventional Commit subject.
- **Report**: status, files, commands with exit codes, risks.

Ban vague words in cards: "appropriate", "as needed", "etc.", "handle
errors". Write the exact behavior instead.

## Swarm-ready

- Shard table: shard, branch/worktree, owned files, depends-on, done-check.
  Writers never share a file.
- The planner or orchestrator commits contract files (types, fixtures, config)
  first, so shards build against stable interfaces.
- Launch each card as a fresh process inside its worktree:
  `opencode run -m 'opendesign/deepseek-v4.1-flash-eco' "Read plans/<slug>.md. Do card <ID> only. Report status, files, commands with exit codes, risks."`
  One card per process, under 50k tokens.
- The orchestrator reruns each done-check, reads each diff and merges (see
  `xqc-swarm`).

## Self-check before handing off

- [ ] A worker reading only this file and its card's files can finish it.
- [ ] Every card has files, contract, done-check and commit.
- [ ] Every sudo, network, publish or paid step is marked "ask user".
- [ ] `git ls-files --error-unmatch plans/<slug>.md` exits 0.
- [ ] Acceptance checks are runnable by someone other than the model.
