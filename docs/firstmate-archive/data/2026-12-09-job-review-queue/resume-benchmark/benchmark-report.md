# Private résumé benchmark

One previously captured employer page was compared with the current public AI + Web Dev PDF and one private final draft. The published and initial bank-backed versions each directly supported 5 of 22 employer list items. The revised draft supported 6 of 22. The gain was tangible evidence of retry and backoff. The result measures the stated rubric at capture time.

## Inputs and evidence

The receipt in intuit-source.receipt.json identifies source URL, requisition, capture timestamps, HTTP result and SHA-256. source-identity.json independently checks the published baseline PDF bytes and live-on-disk variant configuration, records repository HEAD and per-file agreement with HEAD, and contains the captured identity. No additional source request was made. Each résumé uses the same inherited education, title/dates, skills and summary. Legacy employer bullets on the published baseline remain visible in the comparator; the bank-backed drafts keep its established role/dates but omit legacy bullets lacking matching approved bank evidence. The added project's month is the date of the verified work, not a claimed project duration.

All 138 previously public-reviewed bank records among 515 resolved to their named author's Git commit, file and immutable blob. This inventory verifies provenance, not the full wording of all 138 bullets. The draft used 9 selected verbatim bank bullets. benchmark-manifest.json contains their exact prior IDs, wording, source repository/commit/file/blob and manually reviewed line spans. initial-claim-proof.json does the same for the initial eight. Source fixtures stay under source-blobs/. comparison.json records the published wording, each corresponding ID or missing counterpart, and limitations. In particular, some baseline destinations and legal links were not demonstrated by the cited snapshot, and the cited contact route returns a service error when storage is absent. These details received no credit. The drafts chose a separately verified UI example and protected revalidation route.

## Comparison and one revision

The 12 responsibilities and 10 qualifications are reproduced once in comparison.json. For every exact employer item it lists supporting IDs visible in each version, a direct/adjacent/gap judgment, and the remaining material limitation. One direct core behavior or qualification earns one point. Several adjacent examples still earn zero. A direct item can include unproved secondary clauses.

| Version | Direct | Adjacent | Gap |
|---|---:|---:|---:|
| Published | 5 | 11 | 6 |
| Initial bank draft | 5 | 9 | 8 |
| Revised bank draft | 6 | 9 | 7 |

R5 was the largest actionable gap. The initial bank draft showed request validation but lacked evidence of recovering from transient failures. The revision exchanged one parser detail for two previously reviewed project bullets supported by the wallet receipt pool's committed tests and retry interface. These support endpoint backoff and recovery; launch bug bashes remain open. The contribution does not demonstrate TDD, production on-call, customer tax upload agents, traces, partner-team commitments or the other unfilled requirements. The scoring is editorial, not candidate eligibility or an application decision.

## Rendering and layout

baseline.pdf is the original current public file (SHA-256 f8e66c6e949b0f9379f2148ef0d9e3efd651b6737332ecbd8799f4447fec4614). initial.pdf is the proof-constrained intermediate; draft.pdf is the sole final draft (SHA-256 e52998c5da3f3fa9efd443ed8bb73d728750aba34dbc8c65ffa2754cc056106c). The private renderer loads the existing portfolio React PDF components, CMU fonts and print stylesheet read-only, supplies a local variant in memory and substitutes embedded SVGs for the Next image wrapper. Headless Google Chrome ran inside a network-isolated namespace. Its PDF printout embeds both CMU Serif fonts. It sends nothing.

Poppler verified 1 page at 612 × 792 pt for each. The selectable published/final text matched 22/21 ordered checks across sections, headings and all bullets. Their rendered text bounds were [32.25, 4.89, 579.75, 710.21] and [32.25, 4.89, 579.75, 710.96] pt. I inspected the local rendered page density maps side by side: a centered header, two contact columns, distinct section breaks and clear bottom margins, with no edge contact. All decoded words were in bounds; raster ink stayed within each page and no two independent lines substantially overlapped. The actual full-resolution local PNGs and geometry are available for owner review; the visual inspection used reduced, text-obscuring density maps. No employer or personal details were sent out. Layout checks do not constitute accessibility certification.

## Replay and limitations

Run bash replay.sh from this private directory on this host with permission for network-isolated bwrap/Chrome. The guard rereads the exact employer capture/receipt plus the local bank and immutable source blobs. A fresh process rebuilt identical selected IDs, source fingerprint, input JSON and HTML. Word text/coordinates and every raster pixel matched the first render. PDF bytes vary with Chrome metadata. Altered description, alternate requisition, alternate canonical URL, missing selected claim, and changed response bytes each returned an explicit hold. replay-receipt.txt records those results. Rendering can be reproduced using select.py, render.cjs, layout.sh and measure.py, with score.py rechecking the fixed matrix. All artifacts are private review copies. Only one posting was evaluated. Vacancy status beyond the recorded capture and adversarial changes to local proof files are outside this check.
