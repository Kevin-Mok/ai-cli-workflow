# Matcher audit | overnight extension
Objective: fewer misleading job matches without losing credible junior roles.
Only use saved alerts, already captured official descriptions, existing tests
and previously approved résumé evidence. No new mailbox, external browsing,
application, Discord, package download, agents or model fan-out. Use the same
single Firstmate lane. Current booking: 09:40 handoff, 10:00 Toronto stop,
weekly baseline 99%, no new at 90, interrupt at 89, hard floor 87. Budget is
a ceiling and pacing input, not a request to fill time without useful proof.

Inputs: the 45-entry read-only posting-leads.json from the Dec 9 historical
pilot; artifacts/shortlist.json and private captured descriptions in the
budgeted-night directory; src/reviewed-fit.mjs, review-queue.mjs, tests in
job-search-night/test. Authoritative user correction: Java is not a strength;
do not infer language proficiency or years from a teaching app, linked
repository, adjacent contributions or language-name overlap. More general:
distinct approved tasks do not automatically prove production scale, specific
experience tenure, current eligibility or other role-specific hard gates.
Internships count when the role permits them. Preferred skills are not hard
requirements. Missing full posting or contradictory facts -> HOLD, not READY.
Titles and snippet-only alerts can contribute dedupe or HOLD examples, not
definitive fit labels. The older Affirm Disputes and Search IDs were 404;
the separate Backend I posting is a scale-fit hold, not a stale-link hold.
Use PheedLoop and Harbor as positive/reference examples, not newly found.

Deliverables: a pre-change baseline, freeze case IDs/labels and expected
reasons before implementation, fixed train/held-out partition, before/after
counts for false READY, missed eligible and correct/wrong HOLD, actual ID
coverage, and synthetic tests that correspond to the defect. Keep evaluation
cases, Applicant-specific outcomes, logs and full private report only in
matcher-audit/. Do not modify approved evidence, prior receipts, or owner files.
If the baseline has no real defect, show it passing; don't add speculative
gates. Any proposed tracked patch goes only into the existing isolated
job-search-night checkout, with synthetic fixtures, exact paths, test output
and stable diff; no direct main, no Git commits/push from the worker. Charlie
will review a tracked change separately before delivery.

If a card is not applicable, prove why with concrete evidence and a receipt,
then finish that card so the next independent task can run. Do not return
BLOCKED for ordinary missing data or an empty source; use it only when no
safe proof or next action is possible. No invented evidence or padding.
After each card, make a private mode-0600 artifact and receipt, copy the
host-issued turn identity verbatim, and end NIGHT_STATUS: DONE. This means
one card completed. At the final card, leave RESULTS.md: one page, strongest
findings, tests, unresolved uncertainty, what is safe to ship, and one useful
next hypothesis if warranted. Do not claim unseen labels are independently
blind if the same session could read them. Preserve the held-out set; no
tuning on it.
