# Handoff: OpenDesign ai-pace row percentages

## Launch this session
- Agent/harness: OpenCode CLI in fish
- Session id: ses_d66513f8fffebHuF37gzwN6XBN
- Working directory: /home/kevin/linux-config
- Resume: `opencode -s ses_d66513f8fffebHuF37gzwN6XBN`

## Goal and Done Criteria
Goal: Give the OpenDesign Go-Plus lane the same ai-pace row UX as other lanes: overall `7d N%` and daily `%/d` pace, no `$` in the row.
- DC1: Wide table OpenDesign row shows `7d N%`, `rolling 7d`, pace advice, and `%/d` with no `$`.
- DC2: Mobile card shows `7d N%`, `%/d`, `reset rolling 7d` with no `$`.
- DC3: Percentages derive from local 7d spend vs $74 pool; details line keeps the dollar reconciliation and manual-check note.
- DC4: Live `~/.local/bin/ai-pace` matches the repo source.

## Constraints
- Preserve pre-existing dirty work in the repo (jarvis, plans, smoke-tests, other handoffs).
- Do not commit or push without user authorization; repo has concurrent unrelated changes.
- Details/context services still expose dollar spend as the local manual-check estimate.

## Decisions
- Rolling 7d window uses `days_left = 7.0`; `remaining_pct` from `(74 - spend) / 74 * 100`, `sustain_pct_day = remaining / 7`, burn from 7d spend rate vs sustain.
- Row keeps status `INFO` (`ℹ️ Info`) and drops the `manual check` cell; honesty marker lives in `--details`.
- Details line keeps `$`; only row loses dollars.

## Current State
- Branch: main (dirty, unrelated work present).
- Changed: `dot_local/bin/executable_ai-pace`, `tests/test_ai_pace_lanes.py`, `tests/test_ai_pace_mobile.py`, `docs/user/opendesign-testing.md`, new handoff file.
- Applied live via scoped `chezmoi apply --no-tty "$HOME/.local/bin/ai-pace"`.

## Evidence and Failed Attempts
- DC1 — met — `pytest tests/test_ai_pace_lanes.py -k opendesign` → 14 passed; new test `test_opendesign_row_uses_pct_pace_like_other_lanes` → row `7d 95%`, `push 21x`, `🔥 13.6%/d`.
- DC2 — met — `pytest tests/test_ai_pace_mobile.py` → new test `test_opendesign_card_shows_pct_pace_without_dollars` passed.
- DC3 — met — `pytest tests/test_ai_pace*.py -q` → 125 passed, 8 subtests passed; details line `local 7d opendesign/* spend: $3.40/$74` still asserted.
- DC4 — met — `diff -q ~/.local/bin/ai-pace dot_local/bin/executable_ai-pace` → APPLIED, no diff.
- Failure: mobile test broke before `rolling 7d` line — Attempts: 1 — Changed since: loop break condition now waits for `rolling 7d` — Retry when: none needed.

## Artifacts
- [executable_ai-pace](dot_local/bin/executable_ai-pace): computed OpenDesign pct/burn/sustain and row rendering.
- [test_ai_pace_lanes.py](tests/test_ai_pace_lanes.py): wide-row regression test.
- [test_ai_pace_mobile.py](tests/test_ai_pace_mobile.py): mobile-card regression test.
- [opendesign-testing.md](docs/user/opendesign-testing.md): updated smoke command and expected output.

## Blockers
- Unknown — commit/push authorization not given and unrelated dirty files block a scoped commit.

## Ordered Next Actions
1. Owner: user — Action: review `git diff dot_local/bin/executable_ai-pace docs/user/opendesign-testing.md` — Expected: only pct/daily/dollar removal changes — Stop if: unexpected edits appear.
2. Owner: agent — Action: run `python3 -m pytest tests/test_ai_pace*.py -q` — Expected: 125 passed — Stop if: any failure.
3. Owner: user — Action: decide whether to commit these files (and whether `manual check` should return to the row) — Expected: commit or explicit local-only instruction — Stop if: unrelated dirty work would be staged.
