# Coordinated planning handoff

## Purpose and scope

Give a supervising Dot and a Firstmate planning session one way to produce a
decision-complete implementation plan for a separate Sol execution phase.
Store the reusable procedure in this repo; store work-specific plans in the
owning repo or a private, ignored Firstmate run directory. Planning must not
grant permission to launch or change the model, tier, usage cap, or stop time.

- [x] Require a pre-quiet-time blocker scan and state the cutoff in both docs.

## Decisions and progress

- [x] Keep the planning exchange separate from Night execution, context
  handoff, and commit delivery. No changes to those workflows.
- [x] Admit the new text-only skill under the existing lean gate. Preserve the
  old routing corpora, append one positive and one unrelated case, and record
  measured costs in the current-main admissions ledger.
- [x] Verify skill format, repository admission, and routing. 7/7 admission
  tests pass; 48/53 lexical exact matches; all 51 prior case outcomes unchanged.
- [x] Check installed inventory parity; six host-catalog entries were already
  missing or stale and are outside this scope. No new drift before install.

## Verification

Run `scripts/trigger-eval --check --plain`,
`python3 -B -m unittest discover -s tests -p test_skill_admissions.py`, and
`scripts/sync-vetted-skills --check`. Compare host-catalog warnings with the
pre-change inventory. Verify the managed installed SKILL.md matches source.
Lexical results do not establish model routing accuracy. A live run requires
separate approval and is not part of this adoption check.

## Protected state and rollback

Preserve the existing dirty checkout. These changes are confined to the skill,
its admission, routing cases/baseline, inventory and these plan notes. Roll back
only this change set and its exact managed user skill file if needed. Do not
apply all of the configuration to install or roll back this one skill.

- Applied only the new managed skill; installed bytes match source.
