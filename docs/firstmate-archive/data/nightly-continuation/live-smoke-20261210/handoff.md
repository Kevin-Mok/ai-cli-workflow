# Live continuation dry run handoff

`continuation-live-20261210T1815` completed both authorized cards in order. The final decision was `backlog_exhausted` with zero occupied slots at 18:18:28.419747 UTC.

| Assignment | Native worker | Start to end (UTC) | Result |
| --- | --- | --- | --- |
| A `source-replay` | `/root/continuation_worker` | 18:16:41.686807 to 18:17:04.437222 | `RETIRED`, `OPEN`, `HOLD` in `A.classifications.txt`. Exits 0, 0, 2. |
| B `worksheet-smoke` | `/root/continuation_worker` | 18:17:50.021425 to 18:18:05.654832 | PASS, exit 0, in `B.smoke.log`. |

The coordinator selected and claimed B after verifying A's end and accepted output. The start and end receipts identify the same native worker and service cgroup. Native status after B was `completed`. This Codex native interface has no separate close action for a completed child.

Launch was 18:15:17.521157 UTC on 2026-12-10. Handoff was due at 18:27:17.521157 UTC and cutoff at 18:30:12.521157 UTC. The cap was 1, reserve 10%, and hard floor 5%. Before-A and before-B used actual 100% Codex weekly readings sampled at 18:15:48.508000 and 18:17:20.422000 UTC respectively. The fresh claim and ack snapshots also match the provider log. The launcher requested GPT-6.2 Sol xhigh Standard for the coordinator and the native worker inherited its default.

`before-{A,B}`, `claim-{A,B}`, and `ack-{A,B}` snapshots and outputs record the two sequences in `ledger.sqlite`. The deliberate duplicate A claim returned `already_claimed` with exit 3 and produced no dispatch. `finished.output.json` records exhaustion. Read-only verification checked the two ledger rows, both acknowledgments, matching quota records, assignment order, artifacts, and zero final occupancy.

The first A acknowledgment preparation read the wrong timestamp field and stopped before entering the ledger. A schema-reference lookup supplied no applicable prior remedy. The corrected acknowledgment used `startedAt` and recorded the verified start once. A's test had already ended when that snapshot still listed it active. Before-B reconciled the completed native status and end receipt before any new claim. Test results apply to the frozen offline fixtures.
