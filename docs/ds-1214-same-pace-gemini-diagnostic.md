# Diagnostic: what plans do I need to run ds-1214 at the same pace?

Paste this to Gemini. It asks which paid plan or limit envelope lets me run
`ds-1214` (`opencode-go/deepseek-v4.1-flash#low`) at the same measured pace I
use it now: interactive daily driver plus swarm workers, with no nightly or
scheduled jobs. All numbers below are measured from fresh local `ai-pace`
output unless marked unverified. Verify current prices and terms on the web,
cite URLs with the date read, and mark missing facts unverified instead of
filling them from memory.

## Question

1. At the measured pace on OpenCode Go (30d 32% left with 22.77 days left,
   2.56x monthly burn, 9.41%/day daily burn vs 1.405%/day sustainable), how
   much ds-1214 throughput can the current free + Go stack absorb before a
   window throttles?
2. What plans or limit envelope do I need to keep using ds-1214 at this same
   pace — around 5,200 paid ds-1214 steps/day and ~380M total tokens/day in
   bursts — with exact all-in C$/month? Compare staying on Go, upgrading to Go
   Plus, adding another flat-rate ds-1214 plan or top-up, and dropping or
   redirecting another existing plan.
3. Give one recommendation with routing rules and a 7-day keep/cancel check,
   including what changes when the limited-time free ds-1214 promo ends.

## Constraints

- Existing paid stack from prior setup: Claude Pro, OpenCode Go, Z.ai Lite,
  about C$73.64/month total. Treat added spend separately; prior ceiling was
  C$50/month new spend, so show both "under C$50 extra" and "best overall if
  over".
- Flat-rate or hard-capped prepaid only. No uncapped pay-as-you-go. Must work
  from a Linux terminal through OpenCode.
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST (local tool constants;
  verify if quoting new prices).
- No secrets, workspace IDs, message bodies, or personal data. Aggregate
  numbers only.
- No nightly or scheduled jobs are running. Measured load is ad-hoc interactive
  plus swarm bursts; do not model it as scheduled nightly load.
- The free tier is a limited-time promo; flag expiry or pricing risk separately
  from steady-state math.

## Current setup (Sun 2026-12-20 19:03 EST)

- Free model: `opencode/deepseek-v4.1-flash-free` ($0), 200k context / 32k
  output, no published rate cap, limited-time promo.
- Paid model: `opencode-go/deepseek-v4.1-flash#low`, called ds-1214.
- Routing: free first; paid Go fallback when free is exhausted or its 24h
  buffer is reached. Free and paid quotas are independent.
- Swarm setup: 3–6 parallel worker clones (max 8), each writer in its own
  worktree/branch; coordinator is Sonnet medium, workers are ds-1214 low.
  Swarm usage is not separately tagged in logs, so state assumptions explicitly.

### OpenCode Go now (`ai-pace --details --plain`)

| Window | Left | Resets in | Pool | burn_multiple | Pace source | Raw status |
|---|---|---|---|---|---|---|
| 5h rolling | 69% | 45m | US$12 | 0.5179 | 1214 | SURPLUS |
| 7d weekly | 100% | 6d 23h | US$30 | 6.2876 | 1214 | ON PACE |
| 30d monthly | 32% | 22d 18h | US$60 | 2.5625 | quota | THROTTLE |

- Lane status is THROTTLE from the worst window (30d monthly); the dashboard
  shows `7.2x fast · ease off`.
- Monthly sustainable allowance is US$0.843/day (1.405%/day); measured daily
  burn is 9.41%/day (US$5.65/day on Go). 7d burn 6.2876 is an early-cycle local
  1214 estimate right after the window reset; treat it as an early estimate,
  not steady state, and verify the math.
- Plan constants in the tool (verify): Go US$10/month = C$16.30; Go Plus
  US$40/month = C$65.20 (+C$48.90/month); Go Plus pools US$120/month,
  US$60/week, US$24/5h; daily Go Plus ceiling US$4.00. Pools are assumed shared
  at list-rate USD; request metering and sharing are unverified.

### Free ds-1214 pool now

| Metric | Value |
|---|---|
| Status | EXHAUSTED / BUFFER (routing to paid Go) |
| 24h usage | 207 steps, 12,578,186 tokens, 3 limit hits/24h |
| 24h limit estimate | 12,578,186 tokens / 207 steps (track: buffer reached) |
| Resets in | 46m (until 2026-12-21T00:48:40Z) |
| Read | Free pool ceiling is roughly 200–400 steps/day before paid fallback, regardless of monthly paid plan |

### Measured OpenCode workload

From `~/.local/share/opencode/opencode.db` via `ai-pace --json`:

| Window | Total steps | Paid ds-1214 steps | Free ds-1214 steps | Z.ai glm-5.4 steps | Haiku steps | Total tokens | Modeled DeepSeek list cost |
|---|---|---|---|---|---|---|---|
| 24h | 5,692 | 5,243 | 235 | 40 | 174 | 383.9M | US$10.00 |
| 3d | 8,649 | 7,698 | 619 | 156 (+2 other) | 174 | 570.3M | US$14.00 |

- No nightly job is consuming quota; measured load follows interactive sessions
  and swarm bursts.
- Assumed ds-1214 list rates used locally (verify): US$0.15/M input,
  US$0.003/M cache-read, US$0.60/M output.
- Local session cost model: 15-turn slice US$0.29, 25-turn interactive
  US$0.53, 50-turn marathon US$1.36.
- Recorded Kimi K3.1 Pro and MiniMax M4 spend in the last 24h is $0; all recent
  OpenCode load is ds-1214 plus 40 Z.ai and 174 Haiku steps.

## Files to attach for context

Temporary attachment set:
[/tmp/web-handoff-ai-pace-PobeWA](/tmp/web-handoff-ai-pace-PobeWA)

1. `/tmp/opencode/ai-pace-handoff-src/ai-pace-details-plain.txt` — fresh
   `ai-pace --once --details --plain` dashboard snapshot (all lanes/windows).
2. `/tmp/opencode/ai-pace-handoff-src/ai-pace-json.json` — fresh `ai-pace
   --json` state with per-window metrics, workload aggregates, and plan
   constants (`db_path` removed).
3. `/tmp/opencode/ai-pace-handoff-src/gemini-ds-1214-swarm-payback-diagnostic.md`
   — earlier 2026-12-17 ds-1214 plan/throughput diagnostic and terms to recheck.
4. `/tmp/opencode/ai-pace-handoff-src/executable_ai-pace` — local routing and
   pacing tool source, including pool assumptions and pace math.
5. `/tmp/opencode/ai-pace-handoff-src/ai-pace-go-worst-burn-postmortem.md` —
   incident explaining why the lane uses worst-window burn (30d THROTTLE).

## What to calculate

1. Verify official free, Go, and Go Plus terms: price, 5h/weekly/monthly pools
   or request caps, whether pools are shared across models, how tokens/requests
   are metered, and whether any ds-1214 top-up/credit option exists. Cite
   official URLs and date read.
2. Reconcile the Go pace math: 30d 32% left with 22.77 days left, 2.5625x
   monthly burn, 9.41%/day daily burn vs 1.405%/day sustainable; and whether
   the 7d 6.2876x early estimate is an artifact of a just-reset weekly window.
3. Estimate how many paid ds-1214 steps/day and tokens/day Go absorbs at the
   measured pace before the 5h, 7d, or 30d window binds; translate into
   concurrent workers and sessions/week using the session costs above.
4. Build a break-even table comparing: stay on Go, upgrade to Go Plus, add
   another flat-rate ds-1214 plan/top-up, or redirect existing Claude Pro/Z.ai
   Lite spend. For each option compute marginal C$/month, extra ds-1214
   steps/day or tokens/day justified, usable tokens per C$, and when it is not
   worth paying.
5. Recommend a swarm operating envelope that keeps ds-1214 at the current pace
   inside the recommended plan: max concurrent workers, context per worker,
   turns or hours per session, daily step/token budget, and when to wait for
   free reset or use Z.ai off-peak.

## Ask

1. Confirm or refute the official free, Go, and Go Plus terms and current
   ds-1214 list rates on the web; cite URLs and dates read; mark gaps unverified.
2. State how much paid ds-1214 capacity remains at the measured pace and which
   window (5h, 7d, or 30d) binds first.
3. Give one recommendation: exact all-in C$/month, the model as daily driver
   and subagent/swarm worker, context ceiling, and expected steps per 5h/7d/30d.
4. Provide routing rules per lane (interactive driver, subagents, overnight
   workers, vision) across Go/Go Plus, free ds-1214, Codex Free, and Z.ai Lite
   so no window runs above 1x pace on a normal day.
5. Give a 7-day check with exact thresholds readable from `ai-pace --details`
   or `--json` (5h/7d/30d remaining %, burn_multiple, free-track status),
   pass/cancel conditions, and what changes when the free promo ends.
6. Name the single number in this doc that would have to be wrong for your
   recommendation to fail.

## Reuse boundary

- Snapshot timestamp: 2026-12-20 19:03 EST. Append a new dated snapshot or
  create a new file when the decision changes.
- The free-track estimate, workload, and plan terms change; re-run
  `ai-pace --json` and `ai-pace --details --plain` before trusting any quota
  figure.
