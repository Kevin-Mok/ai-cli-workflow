# Job-search flow on this home

How a job lead becomes a reviewed résumé, and where Firstmate fits.
This describes the flow as of 2026-12-13.
Keep applicant data, employer names, and message IDs out of this file.

## Repositories

| Path | Role |
|---|---|
| `~/coding/firstmate` | Coordinator. Dispatches and supervises workers. |
| `~/coding/job-search-discord-mvp` | Canonical job-search app and artifacts. |
| `~/coding/portfolio-site` | Résumé source, variants, layout and PDF scripts. |
| `~/linux-config` | Machine policy, `fm-plan-review`, and the operator guide `docs/firstmate.md`. |

## Flow

Paths below are relative to `job-search-discord-mvp` unless stated.

1. **Lead.** Take a job alert, an employer Lever API response, or the OpenClaw SQLite ledger. Nothing ingests on a schedule.
2. **Queue.** `node src/review-queue.mjs` builds a review queue from the ledger. Add `--show <queue.json> --html` for browser review.
3. **Verify.** Check the employer posting, eligibility, and requisition identity.
4. **Tailor.** Pick bullets from `content/resume-bullet-bank.md`. Each needs a measured number and approved evidence. Write `candidate.json`, `evidence.json`, `approval.json`, and `fit-review.json`.
5. **Render.** `node src/render.mjs <private-run>`, with `JOB_RESUME_MODULE` and `PORTFOLIO_ROOT` set. Check layout and page count, then inspect the page.
6. **Review.** Open one draft PR per requisition and variant, following `docs/resume-pr-review.md`. Revise until the reviewer accepts.
7. **Finalize.** `.local/resumes/finalize-job.py --post <review.json> <resume.pdf>` archives the PDF, updates the index, and posts to Discord.
8. **Apply.** Manual.

## Intended Firstmate session

```sh
cd ~/coding/firstmate
claude            # or: claude --resume
```

1. Describe the outcome.
2. Plan or review with `fm-plan-review --mode neon --prompt "..." --file <text-file>`. It reads text only, not PDFs or images.
3. Firstmate dispatches an OpenCode Go worker (`opencode-go/glm-5.3`) in an isolated worktree, through a persistent TUI.
4. The Claude Stop hook keeps the watcher armed. See [`supervision-protocols/claude.md`](supervision-protocols/claude.md).

## Known gaps

This session flow has not been verified end to end.

- Local `config/` and `data/captain.md` still select Codex and forbid Claude. Fix them before dispatching a worker.
- `finalize-job.py` depends on the Codex Discord bridge.
- The job-search review docs name a different reviewer than the newest captain rule.
