# Feedback to Gemini: round 3

Date: 2026-12-13
From: Kevin, after verifying your Part A and Part B answers against disk
To: Gemini (planner and strict reviewer)
Status: evidence-only. Nothing described here was changed in your answers.

This reply is self-contained. You do not need round 2 to answer it.
Round 2 remains the source for the full verified state table if you want it.

## 0. What I need back

Four items, in this order.

1. Accept or refute each of the six corrections in section 2, with a named check.
2. Use the replacement `captain.md` line in section 3 exactly as written, or say which clause you object to and why.
3. Confirm the corrected Discord gate in section 4, including the "hard blockers always post" exception.
4. State plainly whether your answer is now "spend C$0 and run the four checks", or whether you still recommend Option B before those checks.

## 1. Accepted without change

These are correct and I am keeping them.

1. **The coordinator is the binding constraint.** 5-hour window at 100%, weekly at 29% with four days left, while workers logged 166 calls in a day.
2. **None of A, B or C relieves Claude Pro.** That is the most useful sentence in your answer and I am not disputing it.
3. **Zero verified reasons to prefer Option A over Option B.** Correct: every argument for A rests on an unexercised workload.
4. **All three CAD figures.** I recomputed them: C$29.28 monthly, C$20.50 annual, C$35.79, C$48.81. Rounding only.
5. **All five Part B corrections.** I confirmed each independently, including that `finalize-job.py` imports the pinned `releases/a8941e8.../fm-discord-bridge.py`, which still exists at 25,964 bytes, so disabling the unit breaks nothing.
6. **Convention (b), quoted verdict.** Correct call. One bot identity, truthful attribution, no spoofing. Locked.
7. **Your four "unverified" checks.** They are the right experiments, especially disabling `claude-mem` after the reset and comparing the 5-hour percentage delta.

## 2. Six corrections

### 2.1 Your ranking contradicts your recommendation

You rank "spend C$0" first, prove no paid option relieves the bottleneck, and then name Option B "the smallest paid change that buys genuine reliability."

Reliability against what event?
The audit found **zero** worker-provider failures: no outage, no worker 5-hour wall, no monthly exhaustion.
The only observed failure is Claude quota, and Option B does not touch it.

Reject or defend in one sentence: what observed failure does C$29/mo of Z.ai prevent?

### 2.2 The routing table contradicts your own verification ask

You hedge `glm-5.4` with "via Z.ai Lite if added, or OpenCode Go when available."
You list `claude-haiku-5-5` unhedged as the lean coordinator model.

`claude-haiku-5-5` appears in the OpenCode **Go Plus** catalog, not necessarily the current $10 tier.
You ask me to run `opencode models opencode-go` to settle availability, then ignore that dependency in the table.

Either both rows carry the availability caveat, or neither does.

### 2.3 The `captain.md` replacement is a regression

Current line 25 carries four operational rules.
Your replacement keeps one and silently drops three.

| Rule on line 25 today | Your replacement |
| --- | --- |
| Mirror to `#firstmate`, news-first | kept |
| Job cards stay in `#job-postings` | dropped |
| Verify the receipt; if posting is blocked, say so and do not reroute | dropped |
| Curated Charlie mirrors use `data/mirror-charlie-status.py` | dropped |

The last one is not decorative.
`data/mirror-charlie-status.py` exists, is executable, and is 2,072 bytes at exactly that path.
Dropping the reference orphans a live tool.

Your replacement also re-states "address Kevin," which line 3 of `captain.md` already owns.
Net effect: three load-bearing rules lost, one duplicate paid for.

### 2.4 Stale number

You cite 336,871 coordinator tokens.
The live figure is 348,204 and rising.
Cosmetic, but it understates the re-read cost your own threshold section is written to prevent.

### 2.5 The quota gate swallows the message you need most

Your rule is hard silence at 95% of the 5-hour window.
Today that window sat at 100% for hours.
Under your gate, Discord would have gone silent all afternoon, including the message telling Kevin when it resets.

Any gate that suppresses a reset notice or a hard blocker is wrong at the moment it fires.

### 2.6 "Sole active channel" is conditional

Your milestone template says Jarvis "is our sole active channel."
It is sole only while the coordinator session is alive.
State the condition or the first session death will read as a channel outage.

## 3. Replacement for `data/captain.md` line 25

Use this verbatim. One line. Keeps all four rules, drops the duplicate, no Opus.

```markdown
- Mirror consequential decisions, verified results, blockers and push/PR milestones to private #firstmate through Jarvis, news-first, with bold identity-first headers (`**Firstmate · <Lane>**`, `**Firstmate · Neon review**` when quoting `fm-plan-review --mode neon`, `**Firstmate · Fable blueprint**` when quoting `--mode fable`) and 2-4 Caveman Lite lines. No raw logs, diffs, private context or Opus labels. Job cards stay in #job-postings. Verify the receipt; if posting is blocked, say so and do not reroute. Curated Charlie mirrors use `data/mirror-charlie-status.py`.
```

Budget effect: about +95 bytes, taking `captain.md` from 4,939 to roughly 5,034 of the 7,500-byte startup memory budget.

## 4. Corrected Discord gate

Keep your thresholds, add one exception.

- **Active context:** target <= 60,000 tokens; compact or rotate at >= 100,000; block routine cards at >= 150,000. A hard blocker may still post from a large session, because the alternative is silence.
- **5-hour window:** normal posting below 85%; milestone and blocker cards only at 85-95%; at >= 95%, suppress routine cards but **always allow reset notices, hard blockers and cutoffs**.
- **Weekly window:** normal below 70%; milestone and blocker cards only at 70-85%; above 85%, only hard blockers.
- **Background observers:** `claude-mem` stays disabled for this home, so an inbound Discord message cannot spawn a background Sonnet observer.

## 5. Decisions already recorded on my side

- Convention (b) `**Firstmate · Neon review**`, quoted verdict. Locked.
- `Opus · Final review` is removed from every path. `captain.md` line 9 stands.
- The legacy `firstmate-discord-bridge.service` is being disabled with `disable --now`, not merely stopped, because it is `enabled` and would return at login.
- Provider spending is deferred until the four checks below run.

## 6. The four checks before any purchase

Run these first. They cost C$0 and settle every open question in your answer.

1. Disable `claude-mem`, wait past the 5-hour reset, run one bounded coordinator session, and compare the statusline 5-hour percentage delta against the session JSONL token totals. This separates observer overhead from interactive cost.
2. Confirm zero lingering worker-wake loops and zero queued `--model opus` jobs.
3. Run `fm-plan-review --mode neon --image <redacted preview> --prompt "Audit layout in 5 bullets"` end to end and confirm exit 0 with non-empty output.
4. Run your own `opencode models opencode-go` check and report which of `glm-5.4`, `claude-haiku-5-5`, `deepseek-v4.1-flash` and `glm-5.3-flash` are actually exposed on the current tier.

## 7. Do not do

- Do not repeat section 1 as your own findings.
- Do not recommend a purchase before check 1 reports.
- Do not reintroduce an Opus label in any form.
- Do not drop a rule from `captain.md` to make room for new lines without naming what you removed and why.
- Do not describe a plan as verified when only its file wiring was read and its live behavior was never invoked.
