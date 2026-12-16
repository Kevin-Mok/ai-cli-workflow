# Verified controller queue handoff

- Cause: written guidance could propose the next task, but the legacy controller accepted a worker's DONE as the end of the whole run.
- Change: the controller now consumes a claim-bound receipt and advances through the reviewed queue. Time, budget, exact ownership and proof remain gates.
- Offline: 6 legacy, 5 queue-helper, 7 controller tests passed on an independently replayed copy of the staged patch. The running loop advanced from a dry source through two fallback cards. An independent cutoff left a simulated foreign turn untouched.
- Live: at 7:30 p.m. Toronto Rose Rocket card reported DONE with source-empty evidence (SHA-256 34ea6066e3783d3c577df51a6d10fd42234ce2a97a1d5e7547e9ec40853c3d34). The trusted ledger accepted it and started Affirm's distinct card at 7:30:12 p.m. without a nudge. Weekly remaining 97%, Sol Low. This proves the specific transition.
- Both queue-mode cutoff timers were verified armed at 9:40 a.m. and 10 a.m. Toronto before starting this run. Their actual morning execution is pending.
- Reusable queue helper: Firstmate PR #8 merged as faf0e0adff86c685191be52083d6e10c9d33fe3c. The tested, date-specific wiring remains private.
- Limit: a fixed queue cannot invent additional trusted work. Future Night plans should seed more than one useful fallback up front, with proof and explicit stop reasons.

The 7:41 p.m. Toronto check verified that all three live cards completed with their exact proof hashes. Affirm was held; the private queue reconciliation completed; the pinned session was idle. This launch proves live automatic progression through the approved queue and honest exhaustion at 97%, not continuous work until morning.
