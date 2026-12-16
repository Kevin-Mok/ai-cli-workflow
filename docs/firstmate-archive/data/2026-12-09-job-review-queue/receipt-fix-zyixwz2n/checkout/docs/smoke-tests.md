# Local review queue checks

Use private or synthetic inputs to verify that the same posting produces one review row and that a changed version reopens the review. All queue checks run locally.

## Employer receipt and stored jobs

**Action** — Build the queue using the README command with an existing collector receipt. Read the private output, then rebuild from the same ledger, inputs and receipts.

**Expected** — Each HTTP observation has its own raw and retained counts. A zero-match run may coexist with older jobs. Canonical IDs, version hashes, queue statuses and verified PDF hashes stay the same on unchanged replay.

## Positive fixture and changed description

**Action** — From this checkout, point OPENCLAW_FIXTURE_ROOT to the compiled OpenClaw checkout with its fixtures and PORTFOLIO_ROOT to the read-only checkout with matching renderer assets. Run `node test/review-queue-integration.test.mjs`.

**Expected** — The test passes without skipping. Its injected Lever response and synthetic profile produce one locally verified one-page PDF. A second CLI process reuses it. Empty evidence holds the role. A changed description leaves the same canonical lead on hold and preserves the prior bytes. The test needs local Chrome and Poppler; it makes no employer or Discord requests.

## Legacy inbox excerpts

**Action** — In a disposable saved queue, omit `quotes` on one held row, use a string on another and leave a valid excerpt on a third. Open the file with `--show` and `--plain`.

**Expected** — All three rows retain their status and next action. Only the saved excerpt appears. The held rows have no PDF link.

## Morning inbox

**Action** — Open a saved private inbox with the README's `--show` command. Add `--plain` to save the displayed report as text.

**Expected** — The first line shows actionable counts. Capture receipts identify HTTP responses and retained leads. Each stored posting has its own capture age, publication date or explicit unknown, canonical link and reason or PDF. A formerly ready but expired posting asks for a refresh and rebuild and has no current PDF link.

## Capture receipt consistency

**Action** — Run the documented offline collector-to-queue integration test with the local renderer enabled. It compares the receipt to the stored run and repeats the CLI with a contradictory receipt.

**Expected** — Successful and corroborated stopped runs retain their recorded outcome. Conflicting stop state fails before publication, and the last saved queue stays byte-identical.
