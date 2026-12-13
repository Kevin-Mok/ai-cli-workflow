---
name: morning
description: Use only when I explicitly invoke `morning` to pick up after a `night` run. Read `NIGHT_NOTE.md` and the night branch's git history, summarize what happened, list up to five numbered A/B/C questions with recommendations, then act only on the answers I give.
disable-model-invocation: true
disallowed-tools: AskUserQuestion
---

# Morning

I'm back. Report on the `night` run and get my decisions.

## Required Workflow

1. Read `NIGHT_NOTE.md` at the repo root first. If it is missing, say so and
   fall back to recent local branches and `git log`.
2. Use `git log` and `git diff <base>...<night-branch> --stat` to see what
   changed on last night's branch. If `gh` is installed and authenticated,
   also check CI status and new issues and PRs.
3. Start with three to five sentences on what was done overnight, including
   what was tested and what is still untested.
4. Surface "Manual actions for morning" from `NIGHT_NOTE.md` before questions:
   include every open item (no five-item cap), in dependency/priority order,
   with its ID, exact action/location, success check, and resume step. Distinguish
   suspected needs from confirmed blockers. Keep resolved items out of the action
   list; if the section is absent in an older note, derive actions from blockers
   and untested work and label uncertain ones. Do not infer that an action is done.
5. Then list the questions only I can answer, up to 5, numbered. Give each
   two or three options labeled A, B, C, and mark the recommended one with a
   one-line reason. Ask in plain text, not a question pop-up.
6. When I reply like `1A, 3B`, do what I picked. If I say "the rest as
   recommended", apply your recommendations for the rest. Do not touch
   anything I did not mention, and do not push or merge unless I ask.

After a reported manual action, verify its success condition before marking it
resolved in `NIGHT_NOTE.md`; resume only the work I authorized.
