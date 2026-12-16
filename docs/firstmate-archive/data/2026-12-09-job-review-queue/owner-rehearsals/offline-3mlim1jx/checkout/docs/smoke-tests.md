# Local review queue checks

Use private or synthetic inputs to verify that the same posting produces one review row and that a changed version reopens the review. All queue checks run locally.

## Employer receipt and stored jobs

**Action** — Build the queue using the README command with an existing collector receipt. Read the private output, then rebuild from the same ledger, inputs and receipts.

**Expected** — Each HTTP observation has its own raw and retained counts. A zero-match run may coexist with older jobs. Canonical IDs, version hashes, queue statuses and verified PDF hashes stay the same on unchanged replay.

## Positive fixture and changed description

**Action** — From this checkout, point OPENCLAW_FIXTURE_ROOT to the compiled OpenClaw checkout with its fixtures and PORTFOLIO_ROOT to the read-only checkout with matching renderer assets. Run `node test/review-queue-integration.test.mjs`.

**Expected** — The test passes without skipping. Its injected Lever response and synthetic profile produce one locally verified one-page PDF. A second CLI process reuses it. A damaged private input copy is preserved, restored from the synthetic approval source, and rerendering reuses the original verified PDF. Empty evidence holds the role. A changed description leaves the same canonical lead on hold and preserves the prior bytes. The test needs local Chrome and Poppler; it makes no employer or Discord requests.

## Legacy inbox excerpts

**Action** — In a disposable saved queue, omit `quotes` on one held row, use a string on another and leave a valid excerpt on a third. Open the file with `--show` and `--plain`.

**Expected** — All three rows retain their status and next action. Only the saved excerpt appears. The held rows have no PDF link.

## Morning inbox

**Action** — Open a saved private inbox with the README's `--show` command. Add `--plain` to save the displayed report as text.

**Expected** — The first line shows actionable counts. Capture receipts identify HTTP responses and retained leads. Each stored posting has its own capture age, publication date or explicit unknown, canonical link and reason or PDF. A formerly ready but expired posting asks for a refresh and rebuild and has no current PDF link.

## Full posting detail

**Action** — Copy the exact ID of a held posting from the private inbox. Add `--posting 'EXACT_ID' --plain` to the same `--show` command. Repeat with a partial ID, then point the full-ID command at a pre-upgrade queue.

**Expected** — The exact ID opens one posting, including text after the last excerpt, both source and posting links, capture metadata and the OpenClaw hash. A partial ID with no exact match exits unsuccessfully. The older queue shows capture metadata and a rebuild instruction, withholds the body and exits with status 1.

## Evidence on a ready posting

**Action** — Open the synthetic ready posting with the individual posting command. In a disposable copy, change one copied evidence statement and reopen it.

**Expected** — The intact detail shows the verified PDF and the selected statements under their quoted requirements. The altered copy gives a rebuild action and withholds both evidence and PDF.

## Private browser review

**Action** — With the synthetic ready packet in an owner-only queue directory, run the README's HTML export. Open the printed file in Chrome with networking disabled. Use the posting selector by keyboard at desktop and phone widths. Open the verified PDF, compare a requirement and its supporting claims, then select a held role. Reload that selection.

**Expected** — The ready detail shows exact requirement and claim text, a readable one-page PDF and its separate visual-inspection state. The held posting stays selected on reload and gives its own next action. The page fits the viewport. Receipt request times and posting capture ages carry separate labels.

**Action** — Use a disposable queue copy and damage a packet input. Re-export and inspect the row. Separately leave an intact ready snapshot open across the 24-hour capture deadline.

**Expected** — Damaged input produces a rebuild instruction and omits that role's PDF and evidence from the new HTML. Expiry removes the button and matched claims from the open view and asks for a refresh. An older exported file still contains its historical private bytes.

## Employer capture in the browser

**Action** — Export a private test queue and expand **Employer capture and eligibility** using the keyboard. Compare a ready role with its terminal posting detail. Select a held role with a partial, hash-verified description. Repeat after removing the hash or changing the body in a disposable queue copy, re-exporting each time.

**Expected** — The panel switches to the selected identity and displays all captured lines, completeness, capture timestamp, source URL and versions. The ready row also shows its bound eligibility reason. Partial source remains readable for a held role. A missing hash calls for recapture. Changed bytes give a rebuild instruction. Both cases omit the unverified text from the generated file.

## Search filters and run membership

**Action** — Supply synthetic receipts for a full first Lever page, a second filter using a stored response and a zero-match run. Open each saved posting through the CLI detail and the browser's employer-capture panel. Expand the global capture observations.

**Expected** — A posting lists only runs with a verified retained ID matching its own. The zero-match run stays in global observations. Reused data shows its stored origin. A filled page reports its skip, limit, returned count and unverified further pages. Unknown retention, a truncated response and ambiguous lead identities give no verified association.
