# Context Update for Gemini: Should I Add The X Subscription Premium (~$40 CAD)?

Paste this into the Gemini thread that evaluated the non-OpenAI Firstmate workflow / hybrid AI pipeline. Use it to decide whether adding the Grok plan makes sense now, with current quota burn, AI pacing state, Cursor usage, and Firstmate context.

---

## Decision Requested

Decide whether adding **The X Subscription Premium** (`$30 USD/month`, roughly **$40 CAD/month**, which matches the "$40 Grok plan") is worth it **specifically for usage that fits Kevin's CLI / harness workflow** — especially whether its included usage can be used from **other harnesses like OpenCode / Firstmate**, or whether it is locked to first-party Grok/Cursor clients.

Reframing from Kevin (2026-12-14): the question is not just “is Grok Bot a nice front door?” It is: **“Is it worth buying Grok for whatever usage actually flows into my CLI workflow — i.e. being able to use Cursor/plan usage in other harnesses like OpenCode?”**

Key proposed value to test:
- **Grok Bot** (cloud AI teammates) can act as a phone/chat front door and relay to local **Firstmate**.
- The plan bundles **Cursor Pro** and a **shared weekly Grok-model usage pool** across Grok and Cursor.
- If that quota can be used from OpenCode/Firstmate/other CLI harnesses, it could be a real CLI capacity lane; if it is locked to Grok 4.7 in the first-party client or Cursor GUI only, its CLI value is much lower.
- It may reduce dependence on current throttled / low-limit lanes, but compare against OpenCode Go / Go Plus which already expose `opencode-go/grok-4.7`.

This is research and decision support only. No purchase, account change, or provider switch is authorized.

---

## Current Stack and Monthly Cost

Snapshot date: **Mon 2026-12-14, 13:33 EST (Toronto)**. FX used: **1 USD = 1.44 CAD** (Wise/XE check on 2026-12-14). Prices are before applicable tax unless noted.

| Lane | Plan / price | Role now | Notes |
| --- | --- | --- | --- |
| Claude Pro | **C$28/mo** recorded in local `docs/firstmate.md` | Firstmate coordinator + planning | Current live Firstmate host is Claude Code on Claude Pro |
| Z.ai GLM Coding Plan Lite | **$18 USD/mo ≈ C$25.92** | Vision / short slices | `2,000` credits/5h, `10,000` credits/week; postmortem showed it fails as a daily driver |
| OpenCode Go | **$10 USD/mo ≈ C$14.40** | Overflow / workers | Per-model monthly limits; activated ~Dec 13, so current burn includes day-1 spike |
| Codex Free | **$0** | Backup / overflow | 80% of 720h window left; throttled by pace |
| Grok | **Not set up** | None | `quota-axi --provider grok` reports `auth_required` |

- **Known recurring subscription run rate:** about **C$68/mo before tax** (`C$28 + $25.92 + $14.40`), plus Claude extra-usage spend of **`$5.71/$20`** shown in ai-pace.
- **Free lanes:** Codex Free.
- Budget bands from the existing Firstmate research brief: **C$100 target / C$150 acceptable / C$200 stretch ceiling** per month, all-in CAD, subscriptions + API + infrastructure separated. Verify current invoices, tax, and FX before final cost math.

---

## Current `ai-pace` Quota and Burn Rate Snapshot

Z.ai window at snapshot: **off-peak 0.5×**.

| Lane | Window | Remaining | Resets | Pace / burn | Status |
| --- | --- | ---: | --- | --- | --- |
| Claude Pro | 5h | 100% | in 3h 25m | on pace | 🟢 Surplus |
| Claude Pro | 7d | 70% | in 3d 4h | slow / surplus; 21.98%/day sustainable | 🟢 Surplus |
| Claude Pro | extra $ | 71% | — | `$5.71/$20` spent | info |
| Z.ai Lite | 5h | 98% | in 3h 53m | slow | 🟢 On pace |
| Z.ai Lite | 7d | 85% | in 6d 2h | **1.17× fast (throttle)**; 1,393 cr/day sustainable | 🔥 Throttle |
| OpenCode Go | 5h | 94% | in 3h 33m | slow / surplus | 🟢 Surplus |
| OpenCode Go | 7d | 97% | in 6d 5h | on pace | 🟢 On pace |
| OpenCode Go | 30d | 80% | in 29d 0h | **20.0%/day burn vs 2.76%/day cap (≈3.1× fast)**; $1.66/day sustainable; 3.1× fast | 🔥 Throttle |
| Codex Free | 720h | 80% | in 27d 21h | **2.9× fast**; 2.87%/day sustainable | 🔥 Throttle |

Important caveats:
- OpenCode Go was activated around **Dec 13**, so the `20%/day` figure is day-1 burn over a fresh monthly window, not a steady 30-day average. It still crossed the current ai-pace guardrail (`burn > 2.8%/day` or `<15% monthly remaining` → use free model).
- Z.ai weekly burn is elevated despite the 5h bucket looking healthy.
- Claude is the healthiest paid lane right now (70% weekly left, surplus).
- `ai-pace` active routing context:
  - Editor / quick coding: **`opencode --model opencode-go/deepseek-v4.1-flash`**
  - Planning / architecture: **`claude --model opus --effort high -p`**
  - Vision / feature slice: **`opencode run --model zai-coding-plan/glm-5.4 --variant low`**
  - Overflow / subagents / overnight: **`opencode-go/deepseek-v4.1-flash`**
  - Rules: Z.ai `glm-5.4 low` only when Toronto off-peak AND 5h >30% AND weekly >15%; OpenCode Go monthly <15% or burn >2.8%/day → use `opencode/deepseek-v4.1-flash-free`; Claude Opus `-p` only before 15:00 Toronto and frozen 14:30–20:00.

Quota semantics explicitly notes: **“The Grok Bot weekly window is an independent resource.”** Verify how this interacts with The X Subscription's shared weekly pool.

---

## The X Subscription Premium Facts (Current Official Sources)

Official announcement: **“Introducing The X Subscription”**, grok.com/news/x-subscription, **12 Oct 2026**, accessed **2026-12-14**.

Official plan table from that page:

| Plan | Price | Included usage |
| --- | ---: | --- |
| Free | $0 | Limited daily Grok + starter Cursor allowance + standard X |
| Plus | $8/mo | Base; more Grok/Cursor usage, X checkmark/creator tools/fewer ads |
| **Premium** | **$30/mo** | Benefits of **SuperGrok + Cursor Pro + X Premium+** (previously $90/mo combined); **4× Plus usage** |
| Super | $100/mo | All Premium features; **15× Plus usage** |
| Ultra | $200/mo | All Premium features; **50× Plus usage** |

Key claims to verify against current terms before purchase:
- Paid plans include a **pool of Grok-model usage shared across Grok and Cursor**; each plan includes at least 2× the coding usage of the comparable Cursor plan. **Grok Bot** is listed as included in Premium/Super/Ultra; community/forum reports say Grok Bot also draws from the same weekly pool, but the official announcement sentence names Grok and Cursor — confirm Grok Bot's exact metering with official docs/support.
- Third-party models remain available in Cursor on Premium and above, **billed separately at API list prices through top-ups**.
- Existing SuperGrok/Cursor/X Premium subscribers can keep old plans or switch; verify regional pricing, annual/monthly terms, tax, and whether CAD billing adds FX fees.
- At $30 USD/month × 1.44 = **≈C$43.20/mo before tax**, matching the “$40 plan” label. At current stack cost, adding it without dropping anything moves run rate from ~C$68 to **~C$111/mo before tax** (within the $150 acceptable band but above the $100 target). Replacing one lane could keep it near target.

---

## Grok Bot ↔ Firstmate and Cursor Context

Local evidence (snapshot, not a vendor guarantee):
- `grok-bot` package **0.79.4** is installed at `/usr/bin/grok-bot` (`/opt/Grok Bot/grok-bot`), but **not signed in** (`quota-axi --provider grok` = `auth_required`).
- **CLI model availability observed by Kevin (2026-12-14):** the unified Cursor CLI is shipped as `grok` (`~/.local/bin/grok`, `grok 2.0.21 ... [unified]`; legacy `cursor-agent`/`agent` symlinks point to the same host). On Free, its `/model` picker offers **only `Grok 4.7 (current)`** — no Cursor Auto/Composer/third-party model menu; the Cursor desktop GUI is needed for Cursor editor/chat usage. Kevin pushed back explicitly: **“Grok only allows me to use Grok 4.7.”** Treat the CLI as a **single-model Grok 4.7 lane** unless paid plan terms explicitly unlock more models. Do not repeat the mistake of implying full Cursor CLI model access.
- **OpenCode already exposes Grok 4.7 via OpenCode Go:** local `opencode models` lists `opencode-go/grok-4.7` (OpenCode Go is `$10/mo`; Go Plus is `$40/mo`). Gemini must compare buying The X Subscription Premium against simply using or upgrading OpenCode Go / Go Plus, and verify whether the X Subscription's shared pool can be accessed **inside OpenCode or other harnesses at all**.
- Firstmate repo `/home/kevin/coding/firstmate` treats **Grok as a verified co-primary harness** alongside Claude Code and Pi (`README.md:63–80`), with a Grok background-notify supervision protocol (`docs/supervision-protocols/grok.md`) and `GROK_BOT.md` describing Firstmate as the coordinator that delegates to crewmates. `grok --trust` is required once per clone for hooks.
- Current live Firstmate host is **Claude Code on Claude Pro**, not Grok. Existing durable guide: `docs/firstmate.md` (Claude Pro C$28/mo; OpenCode Go workers).
- Historical workflow: Kevin used **Grok Bot chat as a phone/natural-language front door** and it relayed approvals to local Firstmate. A Discord replacement for that interface was attempted but is disabled / not verified as same-session interactive control.
- **Critical distinction:** Grok Bot chat is a separate cloud system from the local Firstmate process. “Can talk to Firstmate” must mean verified multi-turn ingress, wake during idle, ongoing-turn steering, correlated replies, owner identity/approval boundaries, and no duplicate supervisor. Do not count success until tested; prior docs warn not to assume parity.
- `GROK_BOT.md:11` says software/code work should go through a crewmate and that crewmates drive **Cursor cloud agents**; the coordinator itself should not call Cursor cloud agents directly. This is the other reason the bundle's Cursor Pro usage matters.
- Privacy/retention: Grok Bot and Cursor are cloud services. Code, prompts, and transcripts may leave the machine. Compare against current local-first/private-work constraints and do not send unrelated personal/job-search data to a new provider.

---

## Questions for Gemini

1. **Direct recommendation:** Add The X Subscription Premium now, wait, or skip? State confidence and whether it replaces Claude Pro, Z.ai Lite, OpenCode Go, or nothing (i.e., pure add-on).
2. **Budget math:** Recalculate the 30-day all-in CAD run rate for each option, including tax/FX uncertainty, extra usage, and what gets canceled. Show which options fit the C$100 target vs C$150 acceptable vs C$200 stretch band.
3. **Quota/burn value:** Given current throttling (OpenCode Go day-1 20%/day, Z.ai weekly 1.17× fast, Codex Free 2.9× fast) and Claude Pro surplus, how much real capacity does the shared Grok/Cursor pool add? Is the shared pool better or worse than separate quotas under heavy interactive coding?
4. **Cross-harness reachability (primary question):** Which parts of The X Subscription Premium can actually be used **outside first-party Grok/Cursor clients** — e.g. from OpenCode, Firstmate, Claude Code, or other CLI harnesses? Specifically verify from official current docs/terms, not assumptions:
   - Can `grok login` / xAI OAuth credentials be used as an OpenCode provider, or is that first-party-only / unsupported / a terms risk?
   - Is Cursor Pro / the shared weekly Grok-model pool usable in OpenCode or other harnesses, or only inside Cursor desktop/CLI, Grok apps, and Grok Bot?
   - Does paid Grok CLI unlock additional models beyond Grok 4.7, or stay single-model?
   - Does the subscription include API credits or only first-party client usage? (Separate API billing at list prices is not the same thing.)
   - If quota is locked to first-party clients, compare value with OpenCode Go Plus at ~$40/mo (verify official price/limits) which already gives multi-model CLI access including `opencode-go/grok-4.7`.
5. **Grok Bot + Firstmate value:** Is Grok Bot's ability to talk to Firstmate and hand off to Cursor cloud agents worth the plan cost, or is it a nice-to-have front door rather than a real substitute for the existing Claude/OpenCode setup? What exact checks prove it before relying on it?
6. **Staged pilot:** If recommending a trial, define a bounded pilot (e.g., one month or shorter), pass/fail thresholds for: phone-to-Firstmate same-session wake/reply/steering, no duplicate writer, Cursor Pro usage value, shared-pool burn rate, cross-harness usability, privacy boundary, and rollback. What must be measured by host/billing controls rather than trusting model claims?

## Required Answer Format

Return a concise decision report with:
1. Direct recommendation + confidence.
2. Comparison table of ≤4 options (keep current, add/replace each candidate, OpenCode Go Plus, etc.) with monthly CAD range, primary host, worker route, Grok Bot role, Cursor role, **which harnesses the quota can actually be used from**, and key risk.
3. Cost math and assumptions (FX, tax, annual/monthly, overages, credits excluded).
4. Verification checklist / pilot with concrete stop conditions and rollback.
5. Official source list with URLs and access dates; flag anything not verified.
