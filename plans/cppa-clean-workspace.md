# CPPA clean workspace checks

## Goal and scope
Apply commit-plan-push separately to each repository touched by a task. Check the delivery checkout after every commit. Preserve unrelated changes and private files.

## Implementation and verification
- [x] Define CPP and CPPA in the canonical delivery reference.
- [x] Add the per-commit status rule to the existing canonical delivery reference.
- [x] Keep plans, implementation and scope notes with the change.
- [x] Check the staged diff for whitespace and run the executable privacy gate before committing.

## Rollback and review
Revert this documentation commit to remove the default. An empty delivery checkout does not imply the owner's separate workspace is clean. No destructive clean, automatic stash, or changes to personal files are part of this policy.

Follow-up: document push-by-default on a commit request, local-only exception, and verified push/PR updates. Validate with the staged diff and privacy gate.

Review follow-up: keep the existing AGENTS and skill entry points unchanged; the already-routed delivery reference now owns the policy. Verify the net PR diff contains only the reference and plan.
