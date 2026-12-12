# Concurrent session commits shared staged index

- Date: 2026-12-12.
- Symptom: While this session's yt-dl playlist/SRT feature set sat fully staged
  (nine files, verified with a stat review and a staged-set guard), a
  concurrent session committed the shared index as
  `d2ff6fe` "fix(claude): drop API cost estimate from status line". That
  commit swept up all nine yt-dl files next to its own
  `dot_claude/executable_statusline-command.sh` change and published them
  under the claude status-line subject.
- Impact: The yt-dl work landed content-complete but under a misleading mixed
  commit message that was pushed to `origin/main`; the intended focused
  `feat(yt-dl)` commit could not be created afterwards (the index was
  empty when this session went to commit).
- Evidence: `git show d2ff6fe --stat` lists the script, tests, `docs/yt-dl.md`,
  `docs/smoke-tests.md`, `README.md`, the plan, the n-challenge postmortem,
  and both postmortem-memory files alongside
  `dot_claude/executable_statusline-command.sh`;
  `git status -sb` shows `main...origin/main` with no ahead commits.
  This session's pre-commit guard had also aborted one attempt with an
  unexpected staged set / patch failure once the index had been reset.
- Root cause: Concurrent agent sessions share one Git index. Staging a large
  verified set leaves a long race window during which another session's
  `git commit` publishes the entire index, not just its own staged file.
- Resolution: The mixed commit is already public and the no-history-rewrite
  rule applies, so it stands. Content integrity was verified post-hoc: the
  committed script contains the `--playlist`/`--srt` implementation, the
  ledger counts 311 findings / 771 reports with
  `local-n-challenge-player-update` exactly once, and the docs hunks match
  this session's intent. This follow-up commit records the deviation in the
  ExecPlan, appends the local lesson, and registers this report.
- Status: Resolved (content delivered; attribution recorded here).
- Remaining limits: The commit message on `origin/main` misattributes the
  yt-dl work to the claude status-line subject; splitting it would require
  an owner-approved history rewrite, which was not requested.
- Follow-up: In multi-session repositories, keep the stage-to-commit window
  minimal, re-verify the staged file set immediately before committing, and
  commit a session's focused work before starting long background steps.
