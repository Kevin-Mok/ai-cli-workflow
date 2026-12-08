# Update the Fortnite Infinite budget

Update `fn-budget` for Fortnite Infinite Season 1. Enter a current kill count to see a daily plan to reach 40, with optional Sprite Dust budgeting in the same table.

## Scope and decisions

`fn-budget` and `dust-budget` share `dot_local/bin/executable_dust-budget`. Keep dust input and reserve handling, Toronto calendar dates and explicit midnight cutoff overrides. Remove Extractors, Accelerators and upgrades. Use `-k` or `--kills` for a nonnegative current count. Front-load whole-kill remainders. Counts at or above 40 need zero additional kills. The default planning window includes December 5, 2026 through March 3, 2027 in Toronto, with midnight after March 3 as the planning boundary. Leave `fn-progress` and existing unrelated edits alone. The budget source and its tests began clean. README and smoke tests had unrelated edits.

## Implementation and verification

- [x] Capture dirty state and inspect the shared command and its documentation.
- [x] Update `tests/test_dust_budget.py` and observe RED with `python3 tests/test_dust_budget.py`.
- [x] Implement the two budgets, update README and the existing smoke check, and rerun the focused suite.
- [x] Refresh the managed command and manually verify kills, combined dust and kills, and an already-met goal through `fn-budget`.

## Verification evidence

- RED exited 1. The original command rejected `--kills`, output an extra upgrade column and accepted the retired gizmo flags.
- GREEN exited 0 with 10 tests covering the full default date window, Toronto midnight, the existing dust shorthand and reserve, custom cutoffs, kill remainders, zero or completed goals, and invalid input.
- Scoped `refresh-config` exited 0. It applied only the two managed budget paths and bypassed global shortcut regeneration. `cmp dot_local/bin/executable_dust-budget ~/.local/bin/dust-budget` exited 0.
- The three installed `fn-budget` examples in `docs/smoke-tests.md` exited 0. They finished March 3 with 40 kills, with 40 kills and 25,000 dust, and with 42 kills respectively. The last run scheduled zero additional kills.
- Scoped `git diff --check` exited 0. The unrelated README and smoke-test changes remain in the working tree. No commit or push was performed.

An exact downtime hour may shorten the last play day. Use `--cutoff` to pick an earlier midnight. Roll back by reverting this task's hunks and refreshing the managed target.

## Follow-up: Level 120 in `fn-progress`

Set the level goal to 120 and use the same Toronto planning window as `fn-budget`. The old window has ended, so it prevents `fn-progress` from reaching the pace calculation. The `fn-progress` function and its test already had edits for the previous season. Carry their existing pace behavior forward and preserve other files' unrelated edits.

- [x] Change the fixture and expected output in `tests/test_fn_progress.sh`. RED exited 1 with the old dates and goal.
- [x] Update `fn-progress.fish` and the existing smoke check. The Fish test, `fish --no-config -n dot_config/fish/functions/fn-progress.fish` and all 10 budget tests exited 0.
- [x] Run scoped `refresh-config`, compare the source and installed function bytes, then run the installed function without a level and with levels 75 and 120. All passed, including a zero-day projection at 120.

The first clean-Fish probe missed the function search path. The retry added the installed function directory and exited 0. The targeted postmortem-memory check accepted the reviewed hash and reported zero errors. See [the incident](../docs/postmortem/2026-12-08-fn-progress-clean-fish.md).

Reverting the follow-up hunks and refreshing the Fish function restores the prior dates and goal. March 3 remains the last calendar day for planning.

## Follow-up: Show Infinite Kills in progress

Accept `fn-progress 20 -k 7` and show the level pace and kills summary in the same view. Use `fn-budget --summary` to share the existing goal and daily rate without printing the calendar table. The two installed commands, standalone budget table, and `--plain` remain supported. Roll back these follow-up hunks and refresh both managed sources if needed.

- [x] Reproduce the missing kills line with `bash tests/test_fn_progress.sh` and the rejected summary flag with `python3 tests/test_dust_budget.py`. Both RED commands exited 1.
- [x] Add the shared summary mode and Fish argument handling. Update the manual check and run both suites.
- [x] Refresh the managed commands only. Installed combined, plain, and standalone runs exited 0. The [incident](../docs/postmortem/2026-12-08-fn-progress-kills-flag.md) passed the targeted postmortem-memory check.

## Follow-up: Compare kills pace with the goal

Show the 40-kill season pace, days ahead or behind, current kill rate and projection, and the daily average required from now. Use elapsed Toronto time in live runs and midnight for an explicit `--as-of` date. Preserve the whole-kill schedule. The calculation belongs in the budget script so the Fish view and standalone budget agree.

- [x] Pin ahead, behind, on pace, and reached-goal examples in `tests/test_dust_budget.py`. RED exited 1 with four missing pace assertions.
- [x] Implement pace lines and update the smoke check and README. `bash tests/test_fn_progress.sh` and all 12 budget tests passed. Scoped refresh exited 0 and installed source byte comparisons passed.
- [x] Verify the installed combined view, an already-met goal, and a dated behind-pace example. December 8 at 14:47 Toronto with 7 kills showed 12.0 days ahead, 1.94 kills/day so far, about 17 days to the goal, and 0.39 kills/day needed. At 40 it showed 0.00 needed. March 2 with 35 kills showed 9.1 days behind and 2.50 kills/day needed.

Cursor review prompt:

```text
Review the Fortnite kills pace changes. Run bash tests/test_fn_progress.sh and python3 tests/test_dust_budget.py, then exercise the fn-progress and fn-budget commands in the Fish Helpers smoke checklist.
```

## Follow-up: Show the time per kill

Add the reciprocal of the required kill rate to the shared Needed pace line. Calculate it from the exact remaining time and kills. At the goal, show zero needed with no interval. Revert these follow-up hunks and refresh the budget command to remove the interval.

- [x] Pin the days-per-kill text and zero-kills edge case. RED exited 1 with two missing intervals.
- [x] Update the shared output, README and smoke check. `bash tests/test_fn_progress.sh` and `python3 tests/test_dust_budget.py` both passed with 12 Python tests. Scoped refresh and installed byte comparison passed.
- [x] Check the installed combined view, a fractional interval, and the completed goal. The runs printed 2.6 days per kill, 0.4 days per kill, and zero kills per day respectively. All exited 0.

## Follow-up: Make progress easier to scan

Show the season deadline once, then group each goal under a heading with the current count and target. Lead the kills section with the action and use ordinary words for pace and projections. Leave the daily `fn-budget` table and arithmetic in place. Preserve color-free ASCII output with `--plain`. Roll back the display hunks and refresh both managed commands to restore the old presentation.

- [x] Pin the combined layout, goal reached state, and compact kills summaries. The Fish regression exited 1 on the original layout.
- [x] Update Fish and the shared kills output, align the README and smoke check, and pass Fish syntax, the focused Fish test, and all 12 budget tests. Pace and projection comparisons now display whole days, and sub-day kill intervals display hours.
- [x] Refresh the managed commands only and compare both installed files with source. Installed `fn-progress 20 -k 7` showed the three sections and 1 kill every 2.6 days. `fn-progress 120 -k 40 --plain` showed two completed goals. `fn-budget -k 35 --as-of 2027-03-01 --plain` retained the three daily rows and reached 40 on March 3. All exited 0.

## Delivery milestone

`feat(fortnite): track Infinite season goals` covers the budget, Fish progress view, focused tests, and this plan. Scope is based on recorded session edits because the scope helper did not recognize the session's write calls. Include only the Fortnite sections of the README, smoke checklist, lessons, and postmortem ledger. Carry forward the complete progress implementation and tests while preserving the original tracked file mode. Leave unrelated dirty paths and earlier local commits outside this delivery.

The recruiter README gate returned `pass_no_change`. The Fish syntax check, focused progress test, and 12 budget tests passed. Local `main` and `origin/main` have divergent histories. Prepare a session-only commit on the upstream tip for a fast-forward push without incorporating the earlier local commits.
