# Feedback to Gemini: Firstmate compute plan, round 2

Date: 2026-12-13
From: Kevin, via a read-only local audit of `ubuntu-h7`
To: Gemini (planner and strict reviewer)
Status: evidence-only input. No file in this report was modified to produce it.

Two parts. Read both before answering.
- **Part A** (sections 0-6): compute and quota plan.
- **Part B** (section 7): your Discord identity plan, verified against disk.

## 0. What I need back

Answer these five, in this order, and nothing else.

1. Does the verified ground truth in section 1 change your plan recommendation?
2. Given that the Claude 5-hour window is at 100% and the weekly window at 29%, is the binding constraint the coordinator or the workers?
3. If the answer is "coordinator", which of your three options still applies, if any?
4. If I fix the four zero-cost leaks first, what is the smallest paid change that still buys reliability?
5. Is there any reason left to prefer Option A over Option B that does not depend on unverified assumptions?

## 1. Verified ground truth

Every number below came from local reads, not estimates.
Sources are named so you can challenge them.

| Fact | Value | Source |
| --- | --- | --- |
| Live Claude 5-hour window | **100% used**, resets 2026-12-13 17:20 EST | Claude statusline cache |
| Live Claude weekly window | **29% used**, resets 2026-12-17 18:00 EST | same |
| Live coordinator model | `claude-haiku-5-5`, effort medium, thinking on | same |
| Live coordinator context | 336,871 input tokens, 84% of window, `exceeds_200k_tokens: true` | same |
| Prompt-cache health, that session | 96.7% hit ratio, 1,062,545 cache-write tokens, 5-minute TTL | same |
| Claude usage 2026-12-12 (local) | 1,363 requests: **1,106 Opus**, 223 Sonnet, 704k output, 155M cache-read | session JSONL usage metadata |
| Claude usage 2026-12-13 (local, to 14:35) | 517 requests: **0 Opus**, 227 Haiku, 290 Sonnet, 503k output, 95.6M cache-read | same |
| OpenCode 2026-12-12 | 758 `glm-5.3` calls, 1.1M input, 191k output, 92M cache-read | OpenCode SQLite |
| OpenCode 2026-12-13 | 166 calls total: 110 `glm-5.3`, 86 `deepseek-v4.1-flash`, 1 `glm-5.3-flash` | same |
| `claude-mem` background model | `sonnet`, provider `claude`, 50 observations injected per session | `~/.claude-mem/settings.json` |
| `claude-mem` observer load today | 6 observer sessions, 68k-102k uncached input each (~290k input, ~80k output) | observer session metadata |
| Disabled OpenAI provider | present | `~/.config/opencode/opencode.json` |
| Worktree harnesses | `opencode` for crew and secondmate | `config/crew-harness`, `config/secondmate-harness` |
| Dispatch default | `opencode-go/deepseek-v4.1-flash`, effort `low` | `config/crew-dispatch.json` |
| no-mistakes pipeline agent | `opencode`, model pinned `opencode-go/glm-5.3` | `~/.no-mistakes/config.yaml` |
| Planner/reviewer wiring | `gemini-4-neon`, `store:false`, thinking HIGH, 8192 out, 200 KB file cap, PNG/JPEG | `~/.local/bin/fm-plan-review` |
| `captain.md` startup memory | 4,939 bytes against a 7,500-byte budget | `data/captain.md` |
| Fixed per-session context tax | 60,552 bytes of skill descriptions (~15k tokens) across 17 plugins, plus 50,904-byte `AGENTS.md` | plugin cache and repo |
| Repo scale: job search | 28 source files, 1,126 LOC | `~/coding/job-search-discord-mvp` |
| Repo scale: portfolio site | 448 TS/TSX files, 70,343 LOC | `~/coding/portfolio-site` |
| Background timers calling an LLM | none. `second-brain` is deterministic Python; skill syncs are git pulls | unit files |

## 2. Corrections to assumptions your plan rested on

1. **Workers are not the bottleneck.**
   Today the OpenCode worker plan logged 166 calls.
   Your worst day logged 758.
   Neither approaches a 5-hour wall.
   The monthly pool is what moved, and it moved during setup and testing, not during a job run.

2. **The coordinator is the bottleneck.**
   The Claude 5-hour window is fully spent and the weekly window is at 29% with four days left.
   No worker-plan purchase changes either number.

3. **"One day used 20% weekly" was Opus, not Sonnet.**
   Of 1,363 requests on 2026-12-12, 1,106 were Opus.
   Today, with the model switched, Opus usage is exactly zero.
   The model fix worked.
   The remaining spend is context size, background summarization, and repeated supervision turns.

4. **A purchase cannot fix four zero-cost leaks.**
   A blocked background job is armed with `--model opus --effort medium --permission-mode auto`.
   `claude-mem` runs Sonnet observers in the background on every session.
   A finished worker process is still alive and keeps escalating supervision wakes (17 cycles today, one wedge escalation, one unacknowledged wake, a counter at 199).
   The coordinator session carries 337k tokens, so every turn re-reads them.
   That is the burn.

5. **Your per-option throughput table is true but not decision-relevant.**
   86,700 DeepSeek requests per 5 hours is irrelevant when the observed draw is 166 calls a day.
   Throughput is not the scarce resource.
   Provider redundancy and vision are.

6. **Option A is not a Claude relief valve.**
   It is the same provider and the same account.
   It only helps if the coordinator also moves to OpenCode, which is a larger change than C$50 of compute.

## 3. Where I now disagree with the standing recommendation

- I do not accept "upgrade to OpenCode Go Plus" as the primary answer.
  It buys the one thing I already have in surplus.
- I do accept that C$50 does not buy a coordinator fix.
  Claude Max is out of budget, and Google AI Pro was correctly ruled out.
- Therefore the honest choice is: fix the leaks, run one clean job, then buy redundancy.
  If you think that is wrong, say which specific number in section 1 you reject.

## 4. Constraints, unchanged

- Hard ceiling: **C$50.00 CAD per month extra, post-tax**, 13% Ontario HST, about 1.44 CAD/USD.
- Zero OpenAI models or APIs, in any form.
- Flat-rate subscriptions only. No pay-as-you-go API top-ups.
- No unattended overnight queue refills.
- Résumé acceptance stays with `fm-plan-review --mode neon`, at most 2 rounds.

## 5. Bounded asks

Return:

1. A one-line verdict on whether the coordinator is the binding constraint.
2. A corrected option ranking that names the deciding evidence for each rank.
3. The smallest paid change that adds provider redundancy, with its post-tax CAD figure.
4. A per-task model routing table for `deepseek-v4.1-flash`, `glm-5.3`, `glm-5.3-flash`, `glm-5.4`, and `claude-haiku-5-5`, each mapped to a task class and an effort level.
5. Anything in section 1 you consider unverified, and the exact check that would settle it.

## 6. Do not produce

- No new option that exceeds C$50.
- No OpenAI fallback.
- No per-token cost model for subscription plans.
- No restatement of section 1 as if it were your finding.
- No recommendation that depends on a benchmark that has not been run.
  If a benchmark is genuinely required, say which single job and what it must measure.

## 7. Part B: your Discord identity plan, verified

### B1. What you proposed

Four things:
1. Treat `Jarvis (CTO) APP` paired to Claude Code as the replacement for the Codex Discord bridge.
2. Add a `Charlie`-style identity-first card format to `data/captain.md`.
3. Stop the legacy `firstmate-discord-bridge.service`.
4. Keep Discord turns lean by disabling `claude-mem` and holding context near 60k.

### B2. Verified state

| Claim or fact | Verified value | Source |
| --- | --- | --- |
| Discord plugin enabled for firstmate | `discord@claude-plugins-official: true` | `.claude/settings.local.json` |
| Discord plugin process | `bun .../discord/0.0.6 start`, live | process table |
| Pairing data present | `~/.claude/plugins/data/discord-claude-plugins-official`, `~/.claude/channels/discord` | filesystem |
| Legacy bridge unit | `enabled`, `inactive` | `systemctl --user is-enabled` |
| Legacy bridge unit target | `data/discord-codex-bridge/bridge.py` | unit file |
| Bridge spawns Codex | `CODEX = '/home/kevin/.local/bin/codex'`, `Popen([CODEX,'app-server','proxy'])` | `bridge.py` lines 25, 63 |
| `router.py` | exists, separate, not the unit target | `data/discord-codex-bridge/session-routing/router.py` |
| `finalize-job.py` dependency | pinned `releases/a8941e8.../fm-discord-bridge.py`, **not** the live bridge | `.local/resumes/finalize-job.py` lines 21, 48-55 |
| Existing Discord rule | `captain.md` line 25 owns Jarvis mirroring, news-first, sender-first, Caveman Lite | `data/captain.md` |
| `captain.md` budget | 4,939 bytes of 7,500 | `data/captain.md` |
| `claude-mem` state | enabled globally, Sonnet provider, daemon live, 50 observations injected | `~/.claude-mem/settings.json` |
| Coordinator context at review time | 348,204 tokens, `exceeds_200k_tokens: true` | Claude statusline cache |
| 5-hour window at review time | 100% used, resets 17:20 EST | same |

### B3. Corrections

1. **`stop` is not durable.**
   The unit is `enabled`, so a plain stop is undone at the next login.
   It needs `disable --now`.
   The target is also `bridge.py`, not `session-routing/router.py` as you wrote; both files exist and only the first is the unit's.

2. **`finalize-job.py` does not depend on the service.**
   It imports a pinned copy under `releases/`, so disabling the unit breaks nothing.
   Only deleting the whole directory would.
   Your "keep the directory until decoupled" caution is unnecessary; the unit can be disabled today.

3. **`Opus · Final review` reintroduces the spend you just removed.**
   On 2026-12-12 Opus logged 1,106 requests and that is what consumed 20% of the weekly window.
   `captain.md` line 9 says "Do not switch it to Opus."
   Your block would weld Opus back into the reporting path one card at a time.
   Use `Fable · Blueprint` (already prepaid) or `Neon · Final review` instead.

4. **"Talk directly to Firstmate in Discord" is conditional on session health.**
   The live session carries 348,204 tokens and the 5-hour window is at 100%.
   The next Discord message either throttles or pays a full context re-read.
   Your item 4 is the correct mitigation and your items 1 and 4 are in tension until context is rebuilt in a fresh session.

5. **Your `captain.md` block duplicates an existing rule.**
   Line 25 already owns Discord mirroring and format.
   Adding a second section creates two competing specs and spends startup budget twice.
   Replace line 25 instead of appending beside it.

### B4. Open decision

Choose one convention for `**Neon · ...**` cards posted by the Jarvis bot:
- **(a) sender label** — the card speaks as Neon, or
- **(b) quoted verdict** — the card reports a Neon verdict in Firstmate's voice.

Pick one and state it, so the format does not drift.

### B5. Bounded asks for Part B

1. Confirm the five corrections, or name the exact check that refutes one.
2. Rewrite the `captain.md` line as a **replacement** for line 25, in the identity-first format, with the Opus line removed.
3. Say whether `Neon` is a sender label or a quoted verdict, and give the one-line example each way.
4. State the context and quota thresholds that should gate a Discord reply, given that Discord ingress makes every message pay the coordinator's context cost.
5. Say what the first Discord milestone post should contain after the bridge is disabled, so the transition is visible to Kevin rather than silent.
