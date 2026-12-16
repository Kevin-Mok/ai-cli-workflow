# Running the three-role pilot

Use one frozen role packet for both methods. Time each method through Kevin’s private decision, audit what the reviewer saw, then run the scorer. The worksheet starts with six unrun rows. Use a working copy beside the original so its relative paths still resolve.

## Prepare and freeze the cases

1. Use the three roles and order in worksheet.json. Affirm and WELLSTAR have hash-pinned copies of the employer response in inputs/. Confirm identity, source date, open status at capture, job text and hard requirements from the local receipt before admitting a case. The WELLSTAR URL token is the listing identifier. Affirm 8222698003 is the public posting ID (internal requisition P-BE-L4-NA-27). Konrad currently has a check receipt only. Leave it unrun until the complete employer text can be frozen. A closed, blocked, materially changed or mismatched posting stays on hold. Record the reason in the unrun arm’s decision_note. No substitute posting.
2. Both arms get the same exact posting, starting résumé and evidence inventory. Hash each local file with SHA-256. The baseline and 138-record bank are pinned to the existing private benchmark. The bank verifies source provenance. Validate the precise wording at the indicated commit/file/blob and verify disclosure before using it. Freeze an identical set of local source extracts for both reviewers if needed. Use 2024 University of Toronto CS and approximately two years of internships. Never convert internships to full-time professional tenure. Record outstanding eligibility questions separately.
3. Before the trials, give each responsibility, qualification and hard gate an ID and record its exact employer wording. Freeze the private answer_key with one expected grade and cited basis per ID. Grade the fit demonstrable from the shared inputs. Direct requires a supported core requirement, adjacent means related evidence with a material gap, and gap means no substantiation. Cite the exact posting phrase, approved claim and immutable source span, or explain the gap. Keep the expected labels and other arm’s decisions, scorecards and drafts hidden. Save the worksheet digest with the trial log before either arm. Retain the unscored original and both preliminary outputs.

## Run six trials

| Role | First | Second |
| --- | --- | --- |
| Affirm | Manual | Assisted |
| Konrad | Assisted | Manual |
| WELLSTAR | Manual | Assisted |

Use the same operator, decision maker, resources, environment and 15-minute cap. In the manual condition, use an ordinary editor, local text/PDF reader and the shared sources. In the assisted condition, run the normal local automated preparation from the same inputs, then review and correct its output. Start from a clean copy in both arms. Existing sprint drafts are historical artifacts. Preloading one after starting the timer would omit its preparation cost. Space repeats apart, hide previous outputs and log prior familiarity. Three roles cannot eliminate practice effects.

Start the wall clock immediately before releasing the packet for that arm, before any search within the evidence, selection, preparation or generation. Stop when Kevin records pursue, hold or pass and a short reason privately. Use the same review checklist for both arms. Exclude discovery from both clocks. Include generation, waiting and human corrections before decision. Separately time Kevin’s active reading, editing and decision intervals with a stopwatch. Exclude unattended compute and waiting from that active measure. Never derive active time from process runtime. Record machine wait, interruptions and any prior exposure in the local log. A fast hold/pass is a legitimate outcome. Do not continue preparing a PDF after the stop and credit it to the trial.

If there is no decision by 900 seconds, record status timebox, the full wall duration, actual active seconds and no verdict. If a trial is interrupted such that it cannot be compared, preserve its raw log separately, invalidate it explicitly and repeat only from an untouched packet with the deviation recorded. Never convert an incomplete run into zero or quietly drop failed packets.

## Fill the worksheet

For each attempted arm, set status to decided or timebox. Copy the three actual input digests into input_hashes. Record start and stop in UTC ending in Z, active_s in seconds, decision, owner_decision, and decision_note. Use the independently kept clock/decision log for a local JSON receipt. Pin it in log using an object with path and sha256. Paths resolve relative to the worksheet. All JSON receipts below are local. The scorer verifies bytes and field agreement. It cannot authenticate a human decision.

The log must include req, arm, start, stop, active_s, status, decision, owner_decision, input_hashes and answer_key_sha256. Before starting, obtain the per-role key digests using the scorer’s --key-hashes option on the filled worksheet. Both receipts must bind the same pretrial reference grades. Reuse the row’s types and values for matching fields. Include the source clock observations, human-active intervals, deviations and review reason in that same record. Use a different receipt per trial.

| Field | How to fill and score |
| --- | --- |
| answer_key | For each ID, store an object with grade and basis. Include exact text, evidence locator and limitation in basis. Freeze across arms. |
| grades | Map the requirement ID to the arm’s submitted direct/adjacent/gap judgment. Matches divided by **all** reference items give grade agreement. An omission earns zero. |
| claims | Audit every distinct factual assertion presented to the decision maker, including those outside the fixed requirements. Each entry has text, verdict (supported, unsupported or unverified), locator, and corrected (boolean). Preserve rejected or removed initial assertions here; mark corrections and keep the before/after text in the log. Report supported / total with unsupported, unverified and corrected counts. An empty audit is unmeasured. Unproved assertions receive zero support. |
| pdf_state | Enter unassessed, missing, draft or approved as of the decision. Pin draft and approved PDF bytes in pdf. A preexisting or generated PDF alone cannot earn approval. |
| pdf_review | For approved, pin a JSON review receipt containing role_req, pdf_sha256, reviewed_utc (by the decision deadline), and explicit true values for owner_approved, role_identity_checked, eligibility_verified, claims_checked, facts_checked and order_and_layout_checked. The reviewer reads the page for clipping, order and correct role/candidate facts. The scorer additionally checks one Letter page and selectable text with Poppler. Approve only if the presented claim audit is complete and clean. Keep a corrected problematic packet as a draft for this trial’s conservative endpoint. |

Review packet quality blind to arm where feasible. Report whether the two decisions agreed. Report ready PDFs per three assigned roles per arm, showing draft, missing, unassessed and timeboxed counts separately. Review still matters when the quickest arm omitted claims, missed a hard gate or finished with a different decision.

## Count discovery independently

All three supplied links and the Intuit control have prior seed evidence. Each contributes zero discoveries even if rediscovered or converted to a draft. No blind search ran in this pilot. The zero is a count for the enrolled targets, not an observed search yield.

For a future separately authorized blind cohort, retain the employer listing snapshot, official role URL, canonical requisition, seen time, method and prior seed inventory before exposing any target. Set origin to independent only after verifying no prior seed and the captured listing actually led to the target. Pin the JSON receipt in origin_evidence. It contains employer, req, url, employer_listing_url, seen_utc, discovered_by (manual or assisted), seed_exposure ("none") and listing_snapshot (path and SHA-256). The scorer accepts same-host employer-index evidence and rejects known seed IDs; a cross-host index/ATS transition needs manual adjudication. Keep unique employer/requisition counts and disclose search time, search inputs and deduplication separately. This selected three-role comparison cannot estimate discovery recall.

## Read the output

Run the scorer on the worksheet from this lane. Its JSON reports per-role/per-arm times, decisions, claim and grade counts, PDF states, and provenance. Positive manual-minus-assisted seconds mean the assisted trial was faster for that matched role. Wall time and Kevin-active time have separate deltas. The median needs all three complete pairs. Interpret it alongside quality, completion and decision disagreement. These descriptive results apply only to the measured trials. See [current results](result.md).
