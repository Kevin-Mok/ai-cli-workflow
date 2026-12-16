# Job search Night: implementation cards for Sol

**Reviewed design, not launch approval.** Charlie prepared and verified the
file-level draft. Firstmate completed a 6.2 Astra Max Standard Plan Mode
review and approved it with amendments; those decisions are incorporated
below. The prior longer consult was timeboxed and stopped. Read
`firstmate-implementation-review.md` for the verdict and
`charlie-verification.md` for independent checks. No Sol work has started.
The Firstmate watcher and exact cutoff still need the separate preflight.

Execute the next card, not a new plan. Firstmate coordinates one Sol lane,
default Medium Standard; budget/clock/quiet rules in `night-plan.md` override
every card. Before dispatch confirm fresh quota, exact ownership, stop route,
and this document's reviewed state. No application form request, submission,
employer contact, Discord publication, production install, or direct main push.

## A. Score and verify a bounded shortlist

**First dispatch (A1):** One 25-minute Sol checkpoint on CSC Generation
`linkedin:4489524886`. Return either a fresh official requisition and
evidence-backed fit decision or a specific HOLD in `shortlist.json`. If held,
the next dispatch advances to the next candidate. Start B only after the
mandatory eligibility gates are clear.

- Read only the 45 saved lead rows in
  `/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/zoho-historical-pilot/posting-leads.json`.
  The map key is `provider:id`; each value has `url` and `fields` containing
  `title, company, location, requisition`; the latter is null in all 45.
  Keep the seed bytes unchanged. Exclude exact board IDs `linkedin:4484414902`
  (Intuit) and `linkedin:4489599326` (Citi) from new output. Exclude known exact
  previously drafted provider/employer IDs from the pre-reset handoff and
  archive, not the entire companies. Hold McKesson `linkedin:4500258854` for
  unresolved same-title identities (`JR0157778` versus `JR0157779`) and missing matching low-code evidence.
- Private outputs under
  `/home/kevin/coding/firstmate/data/2026-12-10-budgeted-night/artifacts/`
  (owner-only). Write `shortlist.json`: input SHA-256, timestamp, one disposition
  per examined ID, ordered candidate IDs, and reasons. Hard exclude explicit
  senior/lead/staff, clearly non-software and out-of-region. Prioritize explicit
  early-career, Toronto/GTA or remote-Canada, and AI/platform/React/TypeScript
  fit. An alert is not evidence of an open vacancy or eligible level.
- Start with this bounded lookup order, not promises of fit:
  CSC Generation `4489524886`, Myticas `4499613889`, Blue J `4491591060`,
  Carbonhound `4497563444`, Push Operations `4500607030`, and Branch
  `4499851961`. Search by quoted title plus exact company, then the employer's
  career domain or its linked ATS. At most two evidence-bearing open detail
  lookups per candidate. First closed/unknown stays held; continue the queue.
- For an exact match, save `artifacts/<company>--<req>/source-review.json` with
  `boardKey, employerKey, company, title, location, req, postingUrl, applyUrl,
  retrievedUtc, sourceSha256, availability, responsibilities, required,
  preferred, eligibility, evidence, gaps, disposition`. Keep the normalized
  official description beside it. Official page and ATS identity must agree
  on company/title/location plus exact requisition where given. Record that unique match as the basis for linking the alert; hold unidentified clients. Put any conflict
  on HOLD. HTTP 200 without exact posting evidence is not OPEN. Copy the
  official apply href from the detail; do not visit the form. Preserve required
  vs preferred and quote any years, grad window, internship and location rule.
  Pursue only if no disqualifier and at least two material work requirements
  map to distinct approved experience/project claims. Ambiguous mandatory
  requirements or unverified eligibility are HOLD, not a reason to inflate fit.
- If none qualifies, use one pre-authorized, read-only bounded batch only if
  the verified local credential route and remaining budget allow it. The
  prior pilot reads a maximum of 20 confirmed alerts from LinkedIn/Indeed in
  30 days and writes next to itself. Copy only `pilot.py` and
  `forwarded_alerts.py` into a fresh private `artifacts/zoho-fallback/` directory
  before executing `python3 -B pilot.py` from there. No token output, no search
  expansion or tracking requests; stop the fallback if auth/sandbox is denied.
  Compare against the seed before looking up three new promising candidates.
  If nothing qualifies, save the disposition summary and move to C or D.
  **Done:** one official fresh eligible result with all fields; or named HOLD
  reasons and explicit record of fallback used/skipped.

## B. Produce and replay one local review packet

- Read the portfolio bullet bank and coverage at
  `/home/kevin/coding/portfolio-site/.local/job-search/2026-12-09-resume-bullets/`.
  Select relevant allowed bullets, ordered by material requirement coverage;
  cite exact claim/line/evidence in `claim-map.md`. Do not assume unapproved
  claims, dates, work authorization or metrics. Record gaps separately from
  fit summary; one strong excerpt per mapped requirement.
- Work under the role's private run directory, not the main portfolio or job
  repo. Copy the verified format from
  `/home/kevin/coding/job-search-discord-mvp/.local/resumes/.layout-review/intuit-ms-layout.tex`
  to the role directory as `resume.tex`. Copy format only; replace employer-specific language and all
  bullets from the approved evidence. Use `pdflatex -no-shell-escape
  -interaction=nonstopmode -halt-on-error -output-directory "$PWD" resume.tex`
  from the role directory. If the existing Lever renderer inputs are valid
  and verified, `node src/render.mjs PRIVATE_DIR` is an alternative only for
  its documented Lever schema; do not forge an approval or bend a non-Lever
  capture into that schema.
- Check the artifact with `python3 -B /home/kevin/coding/job-search-discord-mvp/scripts/check-resume-layout.py
  --portfolio-root /home/kevin/coding/portfolio-site "$PWD/resume.pdf"`.
  Require one Letter page, selectable text, no overflows, and passing margin
  check. Read `pdftotext -layout resume.pdf -` locally, and render
  `pdftoppm -r 200 -f 1 -l 1 -singlefile -png resume.pdf resume-preview`.
  Inspect PNG; if inspection unavailable or the bounds cannot be met with
  true bullets, leave the packet as a draft. Do not shrink or pad.
- Write a local `packet.json` pointing to exact absolute PDF/PNG/source-review
  paths, title/company/req, official links, and short supported fit explanation.
  Bind employer key and SHA-256 of the normalized official source, the exact
  selected claim IDs and approved text/source hashes, final TeX, PDF and PNG.
  Use a stable role directory keyed by employer+req. Replay recomputes each
  binding and requires a fresh official capture (no more than 24 hours old).
  Unchanged verified inputs and outputs reuse the same path with zero additions
  rather than recompiling or writing a second packet.
  Changed source or PDF holds the old review; no silent overwrite. Record
  actual prep time and seconds to replay. **Done:** one fresh private packet
  (not an application), with exact eligibility uncertainty if any; no
  archived public posting. Do not call a delivery CLI.

## C. One test-backed improvement only if there is a real gap

- Use the current checkout's `src/forwarded-intake.py`,
  `src/forwarded_review.py` and `test/forwarded-intake.test.mjs` first. Read
  only these seams unless the proven issue lives elsewhere. Run
  `node --test test/forwarded-intake.test.mjs`. Compare frozen observer proof
  under `/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/intake/`.
- Reproduce two actionable worklist items from different provider IDs pointing
  to the same *verified* canonical ATS ID. Two provider observation rows alone
  are correct and not a failure. Additional synthetic proof: two matching titles
  on the same board with distinct public requisitions must remain separate;
  same ID replay adds zero; contradictory IDs or missing exact employer
  identity stay HOLD. Build a new isolated fixture, never use live job/applicant
  data as test. If the new test already passes, or grouping changes persisted
  schema/callers beyond this scope, do not change production code; record the
  proof and advance to D. Otherwise change only the identified report or
  resolver boundary to group by exact ATS identity and preserve provider
  aliases; never merge by title. Require exactly one action item with both aliases,
  with status still held when exact identity or certainty is missing. Leave the
  persisted provider observations intact. Companion resolver statuses stay separate.
- Run the new test red then green; run full `node --test` and
  `git diff --check`; account for two companion dependency skips unless tested.
  Push only independently reviewable, public-safe approved branch changes
  under existing Night Git authority. No direct main push or unattended merge.
  **Done:** both pass/fail evidence and exact commit/branch, or skip with cause.

## D. Decide next card or hand off

After each card note elapsed time, starting/latest weekly remaining, exact
evidence paths, and which remaining card is useful within the reserve. If a
first actual packet is healthy, repeat A/B for up to two distinct leads from
the verified queue; do not count stalled, stale or duplicate packets as
output. If workload is too expensive, do C's fixture checks or finish with
the minimal useful subset. Log lack of an independent measured human
comparison, not a time-savings claim. End each turn with controller receipt
`NIGHT_STATUS: NEXT`, `NIGHT_STATUS: DONE` or `NIGHT_STATUS: BLOCKED`.
In the 9:40 handoff and 10:00 cutoff preserve exact scores, failures and
remaining actions under the run's private absolute path.
