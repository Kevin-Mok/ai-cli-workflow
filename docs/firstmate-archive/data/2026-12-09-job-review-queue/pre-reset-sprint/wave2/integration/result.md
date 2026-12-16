# Bind forwarded snapshot status to posting identity

Use the existing employer-snapshot input to forwarded intake. A small offline Greenhouse adapter can translate wave-one proof into the row's existing status field before intake runs. The parent replay captures establish status at 16:41 UTC on December 10, 2026.

The verified checkout is at `465a4ff8908e80d3a764c35acf612f83e367870d`. In `src/forwarded-intake.py:71–73`, every job passes through `forwarded_review.resolve`. In `src/forwarded_review.py:228–246`, the resolver requires an unambiguous match, a supported ATS route, a unique employer ID, and a supplied status of exactly `open`. It interprets that status as input. A producer that sets it from the final HTTP code loses the distinction between a job and a board listing. A generic URL itself already fails the route check. The case needing protection is a row that keeps the requested job URL but labels its generic response open.

| Frozen observation | Adapter status | Intake consequence |
| --- | --- | --- |
| Retired ID 8181185003 redirects to a generic 200, exact API returns 404, complete inventory omits the ID | closed | Hold at source-status gate |
| Generic board 200 alone, conflicting URL, or US sibling 8222697003 presented for Canada | unknown | Hold at source-status gate |
| Canadian ID 8222698003 agrees across canonical page, exact API and inventory | open | Continue through existing freshness, description and eligibility checks |

For this Affirm adapter, bind the target to the snapshot's exact direct URL. Reuse wave one's verified evidence loader and classifier. Replace the producer's status even when a row already claims open. Keep the requested posting URL and original observation time. Preserve the three-way verdict in the adapter evidence. Production source and report schema need no change for an external producer.

## Reproduce the frozen observations

From this lane run `python3 -B ../../validation/replay.py --plain retired`, then repeat with `canada` and `wrong-country`. Expected outcomes are RETIRED (exit 0), OPEN (exit 0), and HOLD (exit 2). [Frozen inputs and interpretation](../../validation/result.md)

The captures cover one employer and board. They establish neither present availability nor applicant fit. The retired title and location are unknown. This proposal covers the Python forwarded-intake path. The Node review queue consumes a separate ledger.

## Adapter and landed intake proof

[External adapter](source_adapter.py) · [Regression suite](test_source_adapter.py). The adapter imports wave one's classifier and the landed Python resolver. It pins the fixture manifest, reads the receipt observation times, and requires the candidate URL, employer and observation time to match the frozen target. An open verdict additionally requires exact title and location agreement. The adapter returns a new row and the replay verdict. Only the status field changes.

Run from this integration directory with Python 3 and no sudo. These commands use the local snapshots even when run later.

| Command | Expected output |
| --- | --- |
| `python3 -B source_adapter.py --plain retired` | RETIRED / closed / hold at the source-status gate |
| `python3 -B source_adapter.py --plain generic` | HOLD / unknown / hold at the same gate |
| `python3 -B source_adapter.py --plain live` | OPEN / open / hold at the later description gate because the minimal demonstration row has an empty body |
| `python3 -B -m unittest -v test_source_adapter` | 12 adapter and integration tests pass |

The strongest regression invokes the untouched `src/forwarded-intake.py` CLI twice against one private lane-local output directory. The first run sees the canonical Canadian capture plus explicitly fictional eligible qualifications and produces one `manual_review` job. The second sees generic-board evidence for the same target. The resulting report has the same job, zero additions, and a source-status hold. The fixture's invented description and profile exercise the state transition only. They provide no evidence about the real applicant or the job's qualifications.

The unadapted resolver control reaches the description gate when a synthetic row for the retired ID claims open. This demonstrates the input trust boundary. No production misclassification was observed. The independent wave-one suite passed all 12 cases in this turn. The adapter suite passed all 12, including a stale live capture, a substituted body at the expected URL, a US sibling, a relabelled timestamp and a redirect with a blocked detail API.

## Limits and placement

Supply adapter-produced rows through the existing `--sources` option. Other callers can still supply their own status. An unreadable or corrupt evidence bundle aborts this fixture before generating a row. A previously saved intake report still describes its previous inputs. The current report combines closed and unknown under the same user-facing hold; the external verdict preserves the distinction. The adapter does not attest the description body or establish the original board-alert-to-employer association. A production producer would need its own per-capture receipt set and evidence binding for those facts.

The Node path in `src/reviewed-fit.mjs:40–59` reconstructs a Lever packet from recorded ledger responses and checks its URL and body. Adding Greenhouse packet support there would change a separate contract. The fixture exercises just the Python snapshot producer boundary. It requires this frozen checkout and the sibling validation directory in their current layout.
