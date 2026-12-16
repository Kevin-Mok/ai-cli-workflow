# Discord coordination log POC

This illustrates the proposed Discord experience: one edited overview, separate workstream threads, and short event updates. Nothing in this example has been sent to Discord. Times are illustrative; progress and limitations use the last verified local evidence. Thread links and buttons describe proposed navigation.

## Pinned overview in #firstmate

```text
🧭 FIRSTMATE · OVERNIGHT RUN
Goal: LinkedIn leads → full descriptions → tailored résumés
Stop: Fri 10:00 a.m. Toronto
Updated: 11:45 p.m. ET · next check-in by 11:55 p.m.

NOW
🟡 Jobs       Held draft generated; eligibility review pending
🟡 Browse     Local setup ready; Chrome extension/pairing needed
🟡 Discord    Validation paused; I’m reviewing the findings

READY TO REVIEW
📄 Quo · Junior Fullstack — HELD résumé preview, stored locally
📋 4 employer postings: 3 complete, 1 partial
✅ Job code: 994 tests passed; build passed

WHAT’S NEXT
Me: resolve Discord’s validation gate and finish Browse readiness.
You: the setup/review cards below; nothing was applied or messaged.

Other work: private Firstmate PR is pushed but has 7 failed CI
checks. It stays unmerged; details live in its own thread.

[Jobs thread] [Browse trial] [Discord setup] [All holds]
```

## Jobs thread: short milestone log

```text
23:20  ✅ CHECKPOINT SAVED
Added Ashby posting capture and immutable tracking.
Verified: 994 tests + build pass. Code is local, not pushed.
Next: map complete descriptions to your approved résumé evidence.

23:37  📄 REVIEWABLE DRAFT
Quo · Junior Fullstack Engineer
Used: your portfolio facts + the complete employer description.
Result: one-page CMU résumé preview and quoted fit/gap notes.
Status: HELD — work authorization and job eligibility unconfirmed.
Evidence gap: source does not establish the requested 2 years.
Draft remains local; no application, upload or message was sent.

23:38  ⏸ THIS PATH IS PAUSED
Production tailoring/delivery still refuses the held posting.
I can continue other tasks without making up eligibility.
[Review draft details] [See fit notes] [Explain this hold]
```

## One actionable setup card in Browse trial

```text
🧑 NEEDS YOU · BROWSE SETUP
Needed: Chrome’s normal Add extension and pairing steps.
Prepared: pinned local CLI, isolated profile and guided launcher.
Why: a paired extension is required to use the actual Browse tool.
Afterward: I test a synthetic page, then a public employer posting.
LinkedIn: still held; no successful Browse capture claimed yet.

[Open setup instructions] [Explain permissions] [Defer]
```

## Natural conversation and acknowledgment

```text
You: What are you doing right now? Anything I need to handle?

Firstmate: I’m reviewing Discord’s validation findings. The job
checkpoint and Quo held preview are saved. Browse needs its one-time
Chrome setup; real-job readiness needs your eligibility facts.
No new scraping or applications are running.

You: Prioritize getting Browse tested. Keep the résumé draft for later.

Firstmate: Received — requesting Browse priority. I’ll confirm when
the coordinator has acted; this acknowledgment is not completion.

Firstmate: ✅ Priority updated. Browse is first among unblocked work.
Chrome pairing still needs you; I’ll continue independent work.
```

The conversation above is a proposed UI behavior, not a steering message or a claim that the live Discord roundtrip works.

## Reporting rules

- Update the same overview rather than reposting dashboards. Show observation time and a promised next check-in; mark stale status honestly.
- Put detailed progress in one thread per workstream, with a child thread per posting when useful. The overview links to them.
- Milestones answer: what changed, evidence, next step and owner. Failed attempts add impact and next action, not raw command transcripts.
- Send one check-in at the chosen cadence only while work is active; send explicit paused/done updates. Do not repeat the same blocker every few minutes.
- Group human actions into stable cards, update those cards after replies and clearly distinguish user-owned from Firstmate-owned blockers.
- Distinguish received, queued, acted-on, complete and verified. Never display an old CI pass as current or call a held preview application-ready.
- Detailed logs, commands, commits, process IDs and traces belong behind a details link. They are available when asked, not the default view.
- Owner commands remain ordinary conversation. Approval requests must state exact scope; neither quoted examples nor other users authorize actions.
