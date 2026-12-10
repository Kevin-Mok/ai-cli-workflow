---
name: commit-plan-push
description: Use when planning dirty Git commits (`commit-plan`) or explicitly asked to plan, commit, and push or split and ship changes. Planning-only stays read-only.
disable-model-invocation: true
---

# Commit Plan Push

Plan the current dirty worktree into coherent oldest-to-newest commits.
Choose the mode from the user's request. Planning-only stays read-only;
Invoking `$commit-plan-push` authorizes planning, committing, and pushing
the safe, reviewable dirty worktree through the delivery workflow below.
An explicit planning-only request overrides this default.

Prioritize files touched during the current session and favor including safe related files over omitting them. Cover the full requested worktree, including reviewable companion files; touched-file priority must not invert prerequisite chronology.

**CPP** means commit-plan-push for the requested repository. **CPPA** applies
that workflow separately to every repository touched by the task. Identify
each root and upstream, do not process the same repository twice through
different checkouts, and report repos with no eligible changes.

## Planning-only mode

Use for `commit-plan`, `commit plan`, `plan to commit all dirty`, grouping dirty
changes into commits, or a safe plan without execution. This mode performs
**no Git writes**. Do not stage, commit, push, restore, reset, stash, clean, or
change files, index state or history. Invoking the skill without a planning-only restriction selects the
delivery workflow below; genuinely unclear requests stay read-only.

In planning-only mode, MUST read [the planning procedure](references/planning-only.md) and return before delivery.

Single-commit workflows push after the commit passes verification; multi-commit workflows push once after the complete verified series, unless the user explicitly requests another cadence.

## Required Workflow

1. Confirm the directory is a Git repository; identify the branch, upstream,
   and current `git status --short` before any write.
2. Inspect every staged, unstaged, deleted, renamed, and untracked change with
   the relevant diffs, file history, plans, and related documentation.
3. Infer the smallest coherent commit series in chronological order. Keep each
   matching implementation, plan, smoke-test, postmortem, and README update in
   the commit it describes. Cover every safe, reviewable change, even when the
   worktree contains multiple unrelated groups.
4. Classify each change. Do not stop for ordinary mixed or ambiguous changes:
   isolate them into separate commits when the file-level boundary is clear,
   and leave only genuinely unsafe or unreviewable items as reported residuals.
   Never stage secrets, credentials, caches, generated output, machine-local
   files, or content whose ownership and intent cannot be safely established.
5. Identify and run the smallest relevant checks before staging. For a bug
   fix, require a failing reproducer or test first when practical. If a check
   fails, record it as a warning, continue with independent safe groups, and
   continue attempting the affected reviewable group as well when the failure is non-safety; never claim that failed validation passed.
6. Keep documentation accurate for the requested scope; README recruiter sync runs only on explicit user request.
7. For each planned commit, in oldest-to-newest order:
   - stage only its intended files or hunks, keeping pre-existing staged work outside that group out of the commit without discarding it;
   - inspect the staged diff and confirm no secrets, credentials, caches,
     generated output, or machine-local files were included;
   - create a concise Conventional Commit-style subject with a minimal body of
     concrete bullets; and
   - record its short SHA, run `git status --short`, and run any commit-specific validation that the
     change requires. If one commit fails, record the failure and continue with
     independent safe groups whenever possible.
   - account for every dirty path before the next commit. Use separate clean
     delivery state when necessary without moving or hiding unrelated work.
8. Always make a best-effort delivery attempt. After the planned groups, rerun
   status and make another safe commit attempt for any remaining reviewable
   change. Do not claim a clean worktree if prohibited or unresolved residuals
   remain.
9. Attempt one push to the configured upstream after the complete best-effort
   series, not after intermediate commits. If the upstream is absent, unclear,
   rejected, or non-fast-forward, report the condition without rewriting
   history; safe local commits still stand.
10. Report the final commit subjects and short SHAs, validation evidence and
    warnings, branch and push destination, and every residual path with its
    reason.

## Guardrails

- In execution mode, treat this as permission to execute a safe inferred commit plan across the
  whole dirty worktree, not as permission to bundle unrelated work into one
  commit for speed.
- Respect pre-existing user changes. Never discard, overwrite, stage, or bundle
  work outside the requested and verified scope. Best effort means shipping
  safe, reviewable groups—not guessing about ownership or intent.
- For planning only, use the read-only mode above and stop before delivery.
- Do not use it when the user explicitly wants one current dirty-worktree
  commit; use `commit-dirty` instead.
- Do not use it for current-session-only work; use `commit-session` instead.
- Never invent README claims, commands, install steps, or recruiter copy.
- Do not amend, rebase, squash, reset, force-push, or rewrite history unless
  the user explicitly asks.
- Never leave a completed best-effort series unpushed unless the user explicitly
  requests another cadence; if push fails, report the exact failure.

## Output Contract

After a successful run, report:

- the final commit subjects and short SHAs in execution order;
- the validation commands or manual checks that ran, including warnings and
  failures that did not block independent delivery;
- the branch and push destination; and
- the remaining worktree state, including every residual path and why it was
  not shipped.

## Public privacy gate

Immediately before every commit attempt, run
`python3 scripts/executable_privacy-gate check` from the repository root,
using the same `GIT_INDEX_FILE` when committing an isolated candidate. Treat
findings and scanner errors as blocking safety failures; repair and restage the
candidate before retrying. Preserve the active Git hooks. Plumbing commits must
pass the exact immutable tree OID with `--tree OID` to the same shared gate.
See the root README privacy-gate section for activation, private rules and limits.

When the privacy gate blocks a commit or push, sanitize by default instead of
stopping, bypassing, or skipping the push: run
`python3 scripts/executable_privacy-gate sanitize` (dry-run), then `--apply`
only when the user or a standing instruction for this run allows it (automated
runs never use `--apply` otherwise; unattended night runs need the `/goal` text
to grant `--apply` for sanitize explicitly; without it, report the dry-run plan).
After applying, commit the sanitized version and `SANITIZED.md` (the table of
placeholders the user must fill in manually), rerun `check`, and push only the
feature/night branch. Never rewrite pushed history yourself.
