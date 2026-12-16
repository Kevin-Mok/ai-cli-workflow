# Overnight hold · 11:02 p.m. Toronto

The guard rejected a changed weekly quota window at 11:02:22 p.m. and verified interruption of the exact Django turn at 11:02:30 p.m. Eight of 25 variant cards had returned complete receipts before the interruption. Django did not return a receipt; do not count it or replay it blindly. At 11:10 p.m., independent readback showed no active turn and the exact controller in failed state.

- Original quota window: reset Dec 17 at 12:57:02 p.m. Toronto, began at 96% remaining. Last valid sample: 93% remaining at 11:01:42 p.m. Toronto. This is 3 displayed percentage points used, not exact token counts.
- Subsequent fresh provider sample: 100% remaining, reset Dec 18 at 11:10:34 p.m. Toronto. That is a different provider window; no assumption about why the provider moved it, no rebasing and no consumption inferred from the jump.
- No further Codex dispatch without a verified recovery under the original budget window or Kevin's approval of a new budget. Window mismatch is not queue exhaustion. The 09:35 handoff and 10:00 hard-stop timers remain installed as backups. Preserve partial files locally and continue review, evidence checks and handoff preparation without model launches on the affected meter.

11:20 p.m. Toronto independent read: Codex app server and quota CLI both exposed a 10,080-minute window, 0% used, and the same reset timestamp. The timestamp advanced by about ten minutes between the 11:10 and 11:20 reads, staying exactly one week after the sample. This is not proof of a normal scheduled reset, usable allowance, or continuity with the original window. Do not loosen the guard or guess an allowance.
