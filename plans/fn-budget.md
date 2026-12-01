# Fortnite Inventory Budget

Use one command to plan how much Sprite Dust, how many Portable Extractors,
and how many Extraction Accelerators to use each day. Provide any combination
of the three balances to see their daily use and remaining stock together.

## Scope and decisions

Expose `fn-budget` with `--dust`, `--extractors`, and `--accelerators` flags.
Reuse the installed `dust-budget` implementation and preserve its positional
usage. Dust keeps the thousands shorthand. Gizmo balances are whole-item
counts. Each supplied resource gets its own integer allocation, with extra
units placed on the earliest days. Keep the December 4, 2026 local-midnight
cutoff, allow a cutoff override, and keep `--target` as the optional dust
reserve. Gizmo targets are zero. The calendar is shared and input balances are
supplied by the user on every run.

## Checklist

- [x] Commit the existing dust calculator and protect unrelated dirty work.
- [x] Run failing CLI regressions for flags, combined output and whole items.
- [x] Extend the existing calculator and add the managed umbrella command.
- [x] Update the README and shared smoke check.
- [x] Verify both installed entry points and the existing regressions.

## Verification and rollback

Run `python3 tests/test_dust_budget.py` and `bash tests/test_fn_progress.sh`.
With a November 26 start, run `fn-budget -d 187 -e 12 -a 5 --plain --as-of 2026-11-26`
and expect eight rows with final balances of zero. An extractors-only
invocation should use the exact item count. Confirm `dust-budget 187` remains
available. Apply only the reviewed managed targets if a broad refresh would
import unrelated edits. Roll back by removing the new link and restoring and
reapplying the previous managed executable.

## Observed evidence

- The standalone calculator was committed locally as `f0abd29`. The identical
  patch was published to `origin/main` as `cb257a2` from an upstream checkout.
  The README gate and privacy gate passed. The session helper lacked recorded
  writes, so the staged paths and documentation hunks were checked against
  edits observed in the conversation. Unrelated worktree changes were excluded.
- The new CLI tests initially failed on unsupported flags. The final run passed
  all seven tests. The existing `fn-progress` regression also passed.
- Verified the combined plan, extractor-only plan, and legacy dust invocation in
  fish. The eight-date combined plan used 23,375 dust, two extractors, and one
  accelerator on day one and reached zero across all three on December 3.
- The exact-target ChezMoi apply succeeded for both paths. The umbrella command
  resolves to the same executable. The broader refresh had pending unrelated
  updates. The README and smoke checklist document both entry points.

Suggested commit subject: `feat(cli): combine Fortnite inventory budgets`

## Cursor verification prompt

> Review the umbrella budget behavior in `plans/fn-budget.md`. Run
> `python3 tests/test_dust_budget.py` and `bash tests/test_fn_progress.sh`, then
> exercise the installed commands in the shared smoke checklist. Check that
> both entry points use the same implementation, the item flags take exact
> counts, and the last row respects the dust reserve and zero gizmo targets.

## Commit milestone

`feat(cli): combine Fortnite inventory budgets` includes the shared executable,
managed command link, tests, this plan, and the exact README and smoke-check
replacements. The session scope helper lacked recorded writes, so the candidate
was scoped to direct edits from this conversation. Unrelated edits to the
documentation and other worktree changes stay unstaged. Publish the same patch
from the upstream base to preserve the diverged local and remote histories.

## December 5 cutoff update

The first local clock reading after the request was November 30, 2026 at
14:57:47 EST. Adding 119 hours gives December 5, 2026 at 13:57:47 EST. Use
that fixed instant for both budget entry points and include the final partial
date in the daily allocation. Explicit date overrides still end at midnight.
With no explicit starting date, the default budget expires at the cutoff.
The separate level-progress command is outside this update.

- [x] Inspect the shared executable and capture the initial dirty status.
      The README and smoke checklist already have unrelated edits.
- [x] Observe the default-cutoff CLI regression fail against the old schedule.
- [x] Update the shared executable and the affected README and smoke entries.
- [x] Run the budget and adjoining regressions. Apply only the managed
      budget executable and verify both installed names and a date override.

Rollback by restoring the prior shared executable and reapplying that target.
Run `python3 -B tests/test_dust_budget.py` and
`bash tests/test_fn_progress.sh`, then reproduce the installed examples in
the shared smoke checklist.

RED exited 1. The old default reported December 4 at midnight, generated
eight combined rows, and missed the cutoff instant in both clock tests.

GREEN passed all eight budget tests and the separate `fn-progress` check,
both exit 0. The scoped ChezMoi dry run and apply exited 0. The installed
executable matches the source, and `fn-budget` links to that executable.
All three installed smoke commands exited 0 and produced the documented
rows. The live command from November 30 showed six spending dates, ending
with a zero balance on December 5. The full refresh would include unrelated
pending changes, so only the budget target was applied.

Suggested commit subject `fix(cli): update Sprite Dust cutoff`.

Cursor verification prompt

> Review the December 5 cutoff update in `plans/fn-budget.md`. Run
> `python3 -B tests/test_dust_budget.py` and `bash tests/test_fn_progress.sh`.
> Run the three budget smoke commands from `docs/smoke-tests.md` in Toronto
> time. Verify the final partial day, expiry at the exact cutoff, and the
> midnight date override for both installed entry points.

## Toronto time by default

Use the Toronto calendar for the cutoff, today's starting date, and date
overrides. Keep the December 5 cutoff instant from the preceding update.
Both installed names should work without setting `TZ`.

- [x] Reproduce the wrong cutoff display and starting date from another zone.
- [x] Set the shared calendar zone in the executable and update command docs.
- [x] Confirm the tests pass and exercise both installed names without `TZ`.

Use the same tests and scoped install as the December 5 update. To roll back,
restore and reapply the preceding shared executable.

RED under UTC exited 1 with three failures. A Kiritimati process scheduled an
extra December 6 row. At 00:30 UTC on December 5, the program treated December
5 as today's date and lost the December 4 Toronto spending row.

GREEN passed all eight tests under `TZ=UTC`, including subprocess cases in
Kiritimati. The `fn-progress` regression exited 0. The scoped ChezMoi dry run
and apply exited 0 while the full refresh still had unrelated pending entries.
Both installed names produced the documented Toronto output without a `TZ`
prefix. An installed Dust run with Kiritimati's `TZ` also displayed the
December 5 Toronto cutoff. The installed executable matches the source.

Suggested commit subject `fix(cli): default Fortnite budgets to Toronto time`.

Cursor verification prompt

> Run `TZ=UTC python3 -B tests/test_dust_budget.py` and
> `bash tests/test_fn_progress.sh`. Run the three budget commands in
> `docs/smoke-tests.md` as written. Check that Toronto controls the current
> date and explicit date cutoffs as well as the reported default instant.

## Cutoff and Toronto delivery milestone

`fix(cli): update Sprite Dust cutoff and timezone` contains the shared
executable, regression tests, this plan, the budget-only README and smoke
check edits, and the preparation postmortem with its reviewed ledger entry.
`HEAD` and `origin/main` already contain the shared executable and its command
link. The scope helper did not recognize the recorded edits. Scope comes
from the captured pre-write status and the successful file edits observed
in this session.

Use the three installed smoke commands, the budget suite under UTC, and the
targeted postmortem check for release verification. Local main already has
other commits that are absent upstream. Preserve both histories by applying
the same scoped patch to a checkout of the configured upstream for delivery.

## Full weapon upgrades

Count complete Grey -> Legendary upgrades from spendable dust after the reserve.
Show the daily rate and a per-date Upgrades column, carrying unspent upgrade dust forward.
Each costs 300 + 600 + 1,200 + 2,500 = 4,600 dust. Verify the threshold,
remainder and item-only output with the dust budget CLI suite.

Delivery milestone `feat(cli): budget full weapon upgrades per day`. All ten
dust-budget tests and the season-progress regression passed. With 192k over
five days, the installed CLI reports 8, 8, 9, 8, 8 upgrades and 3,400 dust left.
