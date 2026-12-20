# ai-pace Go worst burn and worst-window priority

## Purpose

Make `ai-pace` use the worst available burn rate for each OpenCode Go window and
make lane pace/status reflect the worst window across 5h, 7d, and 30d.

## Context

- Live `quota-axi` reported OpenCode Go monthly `35%` left, `burnMultiple 2.4707`,
  status `ahead`, projected exhaustion `2026-12-25T07:42:56Z`.
- `ai-pace` displayed `30d 35%` but `on pace 1.1x`, because `build` replaced the
  live quota burn with a 1214-only DB spend estimate (~$17.86 vs ~$39 used).
- `lane_pace` and lane status ignore session windows such as Go `rolling` (5h).
- Protected pre-existing dirty work includes watch-reload edits in
  `dot_local/bin/executable_ai-pace` and their tests; keep them untouched.

## Assumptions

- Worst burn means the maximum available burn multiple for a window across the
  live quota estimate and the local 1214 spend estimate, and then the maximum
  across all of the lane's limit windows (including 5h/session windows).
- 30d monthly burn participates equally with 5h/7d in lane pace and status.
- Existing `%/d` sustainable allowance semantics stay unchanged.

## Implementation

- [x] Add RED regressions for monthly quota burn winning over 1214-only spend,
      5h worst burn driving lane status, and all-window worst pace selection.
- [x] Update Go window burn to keep the worse of quota and 1214 estimates.
- [x] Make lane pace/status consider all non-info windows including 5h.
- [x] Run focused and full ai-pace tests.
- [x] Record living postmortem and ledger finding; apply live config.
- [ ] Commit only this task's hunks and push safely.

## Evidence

- RED: monthly burn `0.0001` instead of `2.47`; rolling burn `0.0` instead of `3.0`.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_agy`
  ran 92 tests with only the pre-existing missing `opencode.json` error.
- Live: scoped `chezmoi apply ~/.local/bin/ai-pace` installed byte-identical
  script; live output shows OpenCode Go `Throttle`, `2.5x fast · ease off`,
  `30d 35%`.
- `postmortem_memory.py check --postmortem` passed with no errors.

## Verification

- `python3 -m unittest tests.test_ai_pace_lanes.AiPaceMiniMaxBenchmarkTest`
- `python3 -m unittest tests.test_ai_pace_lanes`
- `ai-pace --once --details --plain` shows OpenCode Go `2.5x fast · ease off`
  and Throttle from the 30d window while live monthly remains 35%.
- `python3 dot_agents/skills/postmortem-memory/scripts/postmortem_memory.py check --postmortem <report>`

## Rollback

Revert the focused commit; live file can be restored with `chezmoi apply` after
checkout. Pre-existing watch-reload work remains in the worktree.

## Progress

- [x] Captured protected dirty state and snapshotted files for selective staging.
- [x] Located live evidence and postmortem-memory lookup (no matching Go worst-burn
      finding; daily-allowance finding only covers `%/d`).
