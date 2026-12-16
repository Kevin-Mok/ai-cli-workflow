# Overnight job-search handoff

Open the saved inbox to decide which postings need a fresh description, eligibility evidence, or PDF review. The task log records the exact tests and private-branch releases.

## Open and verify the saved result

Working directory: `/home/kevin/coding/firstmate/data/2026-11-12-job-e2e/job-search-discord-mvp/.worktrees/2026-12-10-morning-verified-main`. No sudo or pre-run owner smoke test is needed.

/home/kevin/.local/share/fnm/node-versions/v22.15.0/installation/bin/node src/review-queue.mjs --show /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/morning/queue.json --plain

**Expected output**

```text
0 ready for review, 5 need evidence, 3 ineligible, 0 duplicate.
```

/home/kevin/.local/share/fnm/node-versions/v22.15.0/installation/bin/node src/review-queue.mjs --show /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/morning/queue.json --plain --html

**Expected output**

```text
Saved private review screen at /home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/morning/review.html
```

google-chrome --new-window file:///home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/morning/review.html

**Expected screen**

```text
Posting review
Saved postings
```

## Verified observations

- 2026-12-10T14:45:05+00:00 | handoff | 465a4ff8908e80d3a764c35acf612f83e367870d | 0 ready for review, 5 need evidence, 3 ineligible, 0 duplicate.
- Recorded HTTP · night-20261209-csc-first · 1 recorded HTTP requests, 100 raw listings, 0 retained. Response captured 2026-12-10T01:25:48.359Z.
- Recorded HTTP · night-20261209-csc-morning · 1 recorded HTTP requests, 100 raw listings, 0 retained. Response captured 2026-12-10T13:30:02.600Z.
- Stored comparison: 8 unchanged, 0 changed, 0 added, 0 absent from this inventory.

[Open the private review screen](review.html) · [New entry-level review guidance](review-guidance.md) · [Read the text inbox](inbox.txt) · [Structured queue](queue.json) · [Release evidence](../progress.md) · [PR dependencies](../pr-queue.md) · [Independent review](../review-notes.md)

The review screen is a private static copy. Previously exported files keep the content they contained when created. Rebuild the screen from the current queue after evidence or eligibility changes.

## What the tests established

An offline fixture produced a one-page PDF and kept two sets of approved evidence paired with their respective employer requirements. Replaying an unchanged role reused the packet. Changing the posting reopened review. Chrome verified the keyboard flow, PDF opening and capture expiry. The December 2 role's local one-page PDF was also verified separately. The stored inventory and the recorded HTTP observations above give the actual overnight result.

## Decisions and manual checklist

The run kept existing source holds, used the one authorized Lever search and prepared local review files. A low fit score still permits a packet if eligibility and evidence are verified. Evidence gaps stay visible for a human decision.

- **M1.** Open a role in the private screen and read its next action. For a role worth pursuing, review the current eligibility evidence and authorize specific claims for that posting version. Review any resulting PDF before deciding whether to apply.
- **M2.** Review packets locally. Get a separate audience and content decision before sharing any posting or PDF.
- **M3.** Open the two private drafts in the benchmark evidence, compare the grounded requirements and remaining gaps, and check eligibility and the work arrangement before making a decision.
- **M4.** Keep detailed steering in private notes. Use a short sender-first heading for deliberate Discord updates. The [sender-label release record](../../2026-12-09-discord-sender-labels/progress.md) lists the last verified service state, failing privacy cases and exact resume point.
- **M5. Proposed value test for a separate run.** Use three verified junior software postings with clear eligibility. For each, save the employer source, requirement-to-approved-evidence fit and locally reviewed draft. Compare time to a manual decision with a timed manual baseline. Record corrections, unsupported claims and Kevin’s pursue/hold/pass decision. The overnight run did not collect or benchmark these roles.
- **Release review.** Charlie owns any remaining feature PR merges. See the private release log for the last observed state, exact heads and test receipts.

## Additional private evidence

- [Budget, completion criteria and unfinished work](../context-handoff.md)
- [Exact employer target, source replay and holds](../benchmark-source-proof.json)
- [Real-posting résumé comparison and local render checks](../benchmark-results.md)
- [Synthetic forwarded-alert pilot proof](../intake-rehearsals/synthetic-plnbvsjk/receipt.json)

[Workarounds, decisions and resume steps](../../2026-11-12-job-e2e/job-search-discord-mvp/.worktrees/2026-12-09-job-review-queue/NIGHT_NOTE.md) · [Operating plan](../plan.md)

Latest recorded weekly balance: 49.0% at 2026-12-10T14:44:45+00:00. The final readout uses saved evidence.

## Release and remaining hold

Charlie merged all 17 private job-search PRs. Verified landed main `465a4ff8908e80d3a764c35acf612f83e367870d` passed all 22 offline tests. At the 09:45 time gate there were zero active helpers and 49% weekly allowance left. Account-wide usage is shared between samples. The 08:30 search filled its first page of 100, kept zero matches and left later pages unverified. All eight saved entries were already on file. [Immutable release evidence](../release-landed.json).

The separate Discord candidate has no PR. Two offline controls still fail on replayed sender attribution and quoted multiword credentials. The original routing service was active at handoff. The next authorized attempt should accept deliberately public summaries, suppress unverified free-form text and pass both held cases before publishing. [Candidate and exact proofs](../../2026-12-09-discord-sender-labels/successor-checkpoint.json) · [Rehearsed release and rollback](../../2026-12-09-discord-sender-labels/deployment-plan.md).
