# Full job-search workflow sprint

Integrate the two completed research reports and synthesis package into the existing OpenClaw POC before 2026-11-06 18:15 America/Toronto, leaving a durable handoff for the next reset/week. Implementation is owned by the existing isolated Ultra/Fast ship worker.

## Request and sources

The current request restores the full workflow immediately: Job intake -> Discord -> fit scoring -> tailored resume/PDF -> manual application review. The latest request and detailed build contract are in brief.md. Immutable research snapshots and hashes are in inputs/manifest.json. Live scope/deadline is in sprint-window.json; it supersedes older 18:32 timing and scoring/resume deferrals.

## Done criteria

- DC1: Actual isolated worker is running gpt-6.1-sol with Ultra reasoning and Fast service, and has the latest full scope/deadline.
- DC2: Alert intake through canonical dedupe/eligibility to initial Discord thread has executable verification, including replay/restart/retry cases.
- DC3: Explained fit score is persisted separately from eligibility; low-score eligible jobs still get durable tailoring work.
- DC4: Tailored resume uses verified facts and job-version inputs; exact private PDF bytes are validated and bound to the same thread, or the incomplete stage is durably and honestly blocked with its next step.
- DC5: Manual review/application outcomes persist without automatic submission.
- DC6: By cutoff, implementation/plan/docs and exact branch/HEAD/dirty state, tests, pipeline/PR state, blockers, next actions and continuation prompt are saved for the next reset/week. Unfinished requirements remain visibly incomplete.

## Protected state and delivery

Keep SQLite canonical and Discord reconstructible; all eligible jobs remain queued regardless of score. No production mailbox/account connections, Discord messages or applications are authorized by this sprint. No credentials in model prompts/artifacts. Preserve primary OpenClaw docs/TODO.md and config/indeed-alerts.json, portfolio calibration/canonical variants, all live sessions and unlanded work. No merge is authorized. No-mistakes alone owns the selected review/publication path; do not add a separate manual reviewer gate.

## Operational pointers

- Actual branch/worktree: fm/job-search-1h-sprint in /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/openclaw-7c41c4/2/openclaw.
- Current worker: firstmate-drawing-night-2026-11-05:fm-job-search-1h-sprint; use the home-bound Firstmate tools.
- Root context: /home/kevin/coding/firstmate, FM_HOME=/home/kevin/coding/firstmate.
- Local launcher workaround: /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/2/firstmate, commit f520ccb3; local-only, no push/merge. Read data/codex-ultra-launch/report.md if runtime recovery is needed; ordinary primary launcher lacks native Ultra compatibility.
- Retained failed-launch shell @62 is inert, contains an unsubmitted source command, and must never receive Enter. Preserve retained-failed-launch.json and old slot/lease until guarded cleanup.
