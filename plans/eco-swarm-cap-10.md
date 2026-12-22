# Raise swarm cap to 10 for OpenDesign 1214 eco

## Context

Question: raise max subagents on `opendesign/deepseek-v4.1-flash-eco` from 5 to 10?

**Verdict: yes, as a ceiling for eco only. Keep 5 for every other model.**

| Check | Evidence (2026-12-22) | Reading |
|---|---|---|
| Quota | `ai-pace`: 92% of 7d pool left, 5d 3h to reset, `push 11x`, `Surplus` | Doubling burn is safe |
| Provider limit | Go-Plus is recorded as 20 concurrent, no 5h cap; 16 concurrent direct calls returned 200 | 10 leaves half for other sessions |
| Real use | Local DB peak: 8 overlapping worktree sessions, 10 eco sessions in total | Near 10 already happened |
| Errors | No 429 among recorded eco message errors; 5 `ECONNRESET`, 2 transient `invalid_api_key` | No sign of throttling |
| RAM | About 90 MB per `opencode run` client; 45 GB available | Not a limit |
| CPU | 12 threads, load average 8.6 to 13.9 with 5 workers and the desktop running | **Real limit** when workers build or test together |

The cap was cut from 8 to 5 on 2026-12-19 (`5cff36ef`). The commit gives no reason.
It predates the OpenDesign setup records, which start 2026-12-20.

Caveats: the DB counts session overlap, not simultaneous API requests. The pool
percentage is a local estimate, not a provider reading. The coordinator still
merges one branch at a time, so 10 workers will not be 2x faster than 5.

## Change

File: `dot_agents/skills/xqc-swarm/SKILL.md`, two lines.

1. "Size swarm by speed" rule:
   - Maximum 10 when all workers use `opendesign/deepseek-v4.1-flash-eco`; otherwise 5.
   - Concurrency = min(independent ready shards, cap). Never add filler agents.
   - The cap is machine-wide: subtract eco workers already running in other sessions
     (`pgrep -fc '^opencode run -m opendesign/'`).
   - Above 5, workers run only their focused done-check. The coordinator runs full
     builds and test suites, one at a time.
   - Drop back to 5 on any 429, repeated connection resets, or 1-minute load above 12.
   - Change "5+ shards: pipeline them" to "More ready shards than the cap: pipeline them".
2. "cubicle-maxxing / hyperswarmed / zerg it" entry: replace "max 5" with "the swarm cap above".

Unchanged: `handoff-sa` stays sequential unless the user says "swarm"; `ai-pace`
keeps `concurrency: 20`, which is the provider limit and not our cap.
Skipped: a semaphore in the `handoff-sa` script. Add one if sessions overshoot the cap.

## Steps

- [x] Capture `git status --short`; leave existing dirty files alone.
- [x] Run the `skill-audit` gate on the edit; proceed only on PASS and record the verdict.
- [x] Copy this plan to `plans/eco-swarm-cap-10.md`.
- [x] Edit the two lines and add an entry to `docs/task-status.md`.
- [x] Apply live with a scoped `chezmoi apply ~/.agents/skills/xqc-swarm/SKILL.md`.
- [x] Commit only these paths, then fetch, rebase and push.

## Verification

- `grep -n "max 5" dot_agents/skills/xqc-swarm/SKILL.md` returns nothing.
- `python3 -m unittest tests.test_skill_admissions tests.test_vetted_skills` passes.
- `diff dot_agents/skills/xqc-swarm/SKILL.md ~/.agents/skills/xqc-swarm/SKILL.md` is empty.
- On the next real swarm with more than 5 shards, record 429s, resets, peak load and
  wall-clock time. Return to 5 if it is not faster.

Rollback: revert the commit and rerun the scoped apply.
