# Overnight job review queue

Prepare privately reviewable employer postings using evidence already approved for the posting. Prove recovery and local PDF verification before live discovery. Keep run-specific observations and candidate data outside Git.

- [x] Read mixed legacy queues when optional excerpts are missing or malformed. The plain CLI regression reproduced a missing-array error before the fix and now verifies every held row, its original action and the one valid excerpt.
- [x] Expose local PDF verification through the existing CLI. A synthetic regression first failed for the missing entry point. Local checks cover an unreviewed packet, changed employer and truncated PDF. Six offline tests passed with Poppler.
- [x] Prove interrupted packet recovery and safe reuse on changed inputs. Seven offline cases pass, including a leftover PDF, failed replacement, corrupted bytes and unchanged replay. A separate actual historical render produced one Letter page and its repeat reused the same bytes.
- [x] Build a read-only local queue with requirement quotes, separate HTTP observations and held, duplicate or ready statuses. Each ready role has a locally verified one-page PDF. The opt-in collector-to-real-renderer test checks unchanged replay, zero claims, changed descriptions and preservation of prior bytes through the actual CLI.
- [x] Present the saved queue as a morning inbox with counts, sources, per-role reasons and current ages. A reader regression verifies that an expired ready packet becomes an actionable hold without changing its saved snapshot.
- [x] Bind successful Lever board receipt membership to the stored board response, filter and ingestion time. The CLI rejects omitted IDs and future receipt times, preserves the previous queue, and distinguishes cache-only replay.
- [x] Surface existing source holds before optional approval inputs. A synthetic killed Lever source remains held with and without a review directory.
- [x] Suppress ambiguous stored employer identities before preparing review packets. The real CLI returned two rows in a collision fixture before the change and now returns one explicit hold with the sorted internal identities and no PDF, preserving the prior file.
- [x] Recheck the actual PDF before presenting a ready link. A synthetic damaged file was previously shown as ready; the reader now withholds it, gives a rebuild action, and preserves the saved queue.
- [x] Recover partially written packet inputs. Replay restores canonical bytes from the private review inputs, keeps the damaged bytes separately, and reuses the verified PDF; the real CLI integration covers this interruption.
- [x] Withhold a saved PDF if its ready flag conflicts with the recorded eligibility, description or holds. The real reader was exercised against a valid one-page fixture with both unknown and ineligible decisions.
- [x] Open one saved posting by exact inbox ID. The private snapshot keeps the full captured body and its original OpenClaw hash. The reader verifies the bytes before displaying even a partial or held capture. The initial CLI regression failed because the inbox omitted the ID. The synthetic CLI checks cover exact selection, omitted or altered text, old queues and terminal controls. The collector integration also read the complete description from a source-held row. Node 22.15.0 passed all 15 offline tests with the local renderer and Poppler.
- [x] Give missing source hashes a distinct recapture action. A local rebuild alone cannot authenticate a ledger record that never stored a digest.
- [x] Give a distinct action for an empty fit review, a stale version, an unquoted requirement or a missing approved claim. The real CLI regression verifies the held requirement is explained in the individual posting detail.
- [x] Open the verified PDF, exact source and selected approved claims in one ready posting view. The reader verifies all packet input hashes and withholds both the link and claims when a saved input changes.
- [ ] Exercise a later fresh board observation separately from a cache replay, subject to existing source controls.

Use a synthetic fixture and an actual private PDF for separate acceptance checks. Record actual runtime behavior and any unverified live or visual steps. Restore a previous version by selecting its verified packet; preserve private evidence and the current delivery journal.

## Private browser snapshot

Provide an owner-only offline view of the saved queue for a manual posting review. Reuse the same packet and capture checks as the terminal reader. Keep generated HTML, PDF bytes, claims and screenshots outside the repository.

- [x] Expose the screen through the existing reader. The synthetic CLI test first failed on the missing HTML option. It now checks file permissions, duplicate identity refusal, literal markup handling and exclusion of held evidence.
- [x] Bind the displayed capture time, stable employer posting identity and source URL to the verified packet inputs. Embed the exact PDF bytes that passed hash, one-page and text verification. The real-renderer integration covers changed evidence, a damaged PDF and mismatched identity and capture metadata.
- [x] Verify role selection, item-specific action, receipt timestamps and PDF access offline. Chrome showed two verbatim requirements, each with exactly its own approved claim IDs. It opened the embedded PDF in its native viewer, retained the held selection on reload and withdrew the action and evidence when the 24-hour deadline passed on an open page. Widths of 390, 768, 1280 and 1440 pixels had no horizontal overflow. The browser recorded zero HTTP(S) requests.
- [x] Document the private export and manual smoke. A new export picks up changed source or approval inputs. File owners retain access to bytes already exported or opened. Remove the private HTML to retire a snapshot.

The initial browser probe looked for a top-level PDF embed. Chrome displays the same native viewer in an extension child frame for the blob and the standalone fixture. The final probe checked the native frame and the rendered page. Node 22.15.0, local Chrome and Poppler passed all 16 offline tests with the renderer fixture enabled.

## Employer capture in the review screen

Compare the selected posting's full employer text with its evidence in one private view. Use the terminal reader's saved-body verification and keep eligibility statements tied to their ledger lookup.

- [x] The synthetic CLI regression initially failed because the export omitted the capture. Both readers now hash the original bytes before removing display controls. Tests compare their hold messages for missing text, missing hashes and changed bytes.
- [x] Store a digest of each version-specific decision with the posting identity and capture. Ready rows show the matching reason. An edited decision withholds the packet and requests a rebuild. Older queues can still show verified packets and source text, and require a rebuild to display the reason.
- [x] Show source URL, completeness, capture time, posting and description versions, body hash and verified text under a keyboard-accessible disclosure. Offline Chrome switched among ready, partial, missing-hash and damaged rows at 390, 768 and 1280 pixels. It displayed literal source markup, withheld held evidence and made zero HTTP(S) requests.
- [x] Document the view, legacy behavior and manual smoke. All 16 offline Node tests passed with the renderer enabled. The generated file had mode 0600 inside a mode-0700 directory.

## Search provenance for each posting

Use saved run plans, request records and retained IDs to explain a posting's association with a search. Keep coverage scoped to the response on record.

- [x] The first synthetic posting-detail test failed because the run name was absent. The CLI detail and employer-capture panel now share the endpoint, filters, selection limit, origin and pagination summary. Exact membership excludes other leads, missing membership and conflicting identities. Identical repeated receipts appear once for the selected role. Conflicting records with the same run ID have no verified association.
- [x] The fixture ledger demonstrates that HTTP status 200 can coexist with a truncated raw record. The queue preserves the request and withholds its page count and retained IDs. Cache-only runs label their stored page size and origin separately.
- [x] The real CLI and offline Chrome exercised a 100-listing first page, separate title filters, cached replay, an empty match, an unverified age-filtered run, archived inventory and a legacy snapshot without pagination or known retention. At 390 and 1280 pixels the selected posting showed only its own verified runs. The browser made zero HTTP(S) requests.
- [x] Document the views and manual checks. The 17 offline tests pass with the local renderer enabled. Later pages and board totals remain unknown.
