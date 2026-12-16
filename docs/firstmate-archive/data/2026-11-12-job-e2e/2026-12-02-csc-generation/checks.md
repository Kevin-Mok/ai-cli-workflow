# CSC Generation job delivery checks

This record links the current posting, résumé, and Discord receipts and describes the checks that were run.

| Requirement | Result | Evidence |
|---|---|---|
| Current employer posting | Verified. Lever returned the exact open posting and the employer-hosted application form was available. The first Discord send re-fetched the employer record and matched its posting version. | [Source](source.json), [posting](https://jobs.lever.co/cscgeneration-2/61ba3ce6-b92b-45b4-932d-0c66e5e19185), [application](https://jobs.lever.co/cscgeneration-2/61ba3ce6-b92b-45b4-932d-0c66e5e19185/apply) |
| Eligibility | Verified for selection. The role accepts relevant project or early-career experience. The candidate confirmed current Canadian work authorization, no sponsorship requirement, and ability to interview in Toronto. | [Fit and eligibility](manifest.json) |
| Tailored PDF using verified claims | Verified. Ten exact contribution claims match the original approval hashes. The existing renderer validated the bound profile, title, company, and required text. Poppler rendered one Letter page with embedded CMU fonts. The visual check confirmed legibility and no clipping. | [PDF](Kevin-Mok-CSC-Generation-Junior-Software-Engineer.pdf), [manifest](manifest.json) |
| One approved Discord message | Verified. The existing bot sent the employer link and the PDF together to the explicitly authorized #career channel in the Pistolfist personal server. Discord reported that the server default role can view the channel before the user explicitly approved that audience. | [Message](https://discord.com/channels/401422081025245184/1022249898353111150/1577764272799354911), [receipt](discord-receipt.json) |
| Attachment opens and matches | Verified. Downloaded the actual Discord attachment. SHA-256 matched local bytes. Poppler opened the downloaded PDF, counted one page, and extracted the employer and title. | [Receipt](discord-receipt.json) |
| A non-match sends nothing | Verified offline through the same delivery entry point. The non-match issued zero HTTP requests and wrote no send intent. The changed employer posting also issued zero Discord POSTs. | [One-message tests](one-message-checks.log) |
| Retry creates no duplicate | Verified live. Invoked the same entry point again with the saved intent and receipt. Discord returned the same message and attachment. Recent channel history held one matching message. Offline tests also cover recovery after a lost POST response and hold after a corrupted attachment. | [Live retry](discord-retry.json), [one-message tests](one-message-checks.log) |
| Existing project regression checks | Verified freshly. 81 tests passed across five files using the checkpoint snapshot, zero skipped. The task-specific one-message harness passed five checks. | [Focused checks](focused-tests.log) |

An independent read-only evidence review verified all eight rows. It re-extracted the exact title, employer, and ten approved claims, checked the posting and PDF hashes, and reconciled the initial and retry receipts. No finding remained open.
