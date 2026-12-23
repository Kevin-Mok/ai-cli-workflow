```python
with open("01-ai-pace-details-plain.txt") as f:
    txt = f.read()
print("=== 01-ai-pace ===")
print(txt[:1500])

fx = 1.44325
hst = 1.13
mult = fx * hst
print(f"\nFX Dec 18 2026: {fx}, with 13% HST: {mult:.6f}")
print(f"Max USD under C$50.00 (pre-fee): US${50/mult:.2f}")

# Check combos in USD & CAD (pre-fee, and noting CC fee headroom)
combos = [
    ("GOAT ($10) + OpenGateway eco ($20)", 10+20, 0),
    ("GOAT ($10) + OpenDesign Go-Plus ($20 reg / $16 mo1)", 10+20, 10+16),
    ("GOAT ($10) + OpenDesign Go ($10 reg / $8 mo1)", 10+10, 10+8),
    ("OpenDesign Go-Plus ($20 reg / $16 mo1)", 20, 16),
    ("Upgrade OpenCode Go -> Go Plus (+$30)", 30, 30),
    ("GOAT ($10) + OpenDesign Go ($10) + OpenGateway eco ($10)", 30, 28),
    ("Command Code Pro ($20)", 20, 20),
    ("Command Code Pro ($20) + GOAT? (can't stack same acct)", 20, 20),
    ("CC MOAT ($10) + $20 eco? (2x rate, worse)", 30, 30),
]

for label, reg, mo1 in combos:
    print(f"{label:56s} | mo1: US${mo1:2d} = C${mo1*mult:5.2f} | reg: US${reg:2d} = C${reg*mult:5.2f}")

# Verify exact 10/85/5 token math from context artifact!
# 10% fresh, 85% cached, 5% output
def blended_per_m(p_in, p_cache, p_out, split=(0.10, 0.85, 0.05)):
    return split[0]*p_in + split[1]*p_cache + split[2]*p_out

# OpenGateway eco <=256K: $0.030 / $0.0006 / $0.120
og_eco_le = blended_per_m(0.030, 0.0006, 0.120)
# OpenGateway eco >256K: $0.060 / $0.0012 / $0.240
og_eco_gt = blended_per_m(0.060, 0.0012, 0.240)
# Command Code list off-peak / GOAT credit draw: $0.15 / $0.003 / $0.60
cc_list_off = blended_per_m(0.15, 0.003, 0.60)
# Command Code MOAT off-peak: $0.06 / $0.0012 / $0.24
cc_moat_off = blended_per_m(0.06, 0.0012, 0.24)
# OpenDesign Go-Plus: list off-peak rate is $0.15/$0.003/$0.60 (or 0.5x quota? check!)
# Direct DeepSeek off-peak: $0.15 / $0.003 / $0.60 (Wait! artifact had 0.63B for $30 -> $30/0.63B = $0.0476/M! That's 0.30/0.006/1.20 or 15%?)
ds_peak = blended_per_m(0.30, 0.006, 1.20)
ds_off = blended_per_m(0.15, 0.003, 0.60)

print(f"\n10/85/5 blended $/1M:")
print(f"  OG eco <=256K: ${og_eco_le:.5f}/M -> $20 = {20/og_eco_le/1000:.2f}B, $30 = {30/og_eco_le/1000:.2f}B")
print(f"  OG eco >256K:  ${og_eco_gt:.5f}/M -> $20 = {20/og_eco_gt/1000:.2f}B, $30 = {30/og_eco_gt/1000:.2f}B")
print(f"  CC GOAT ($100 off-peak credits): ${cc_list_off:.5f}/M -> $100 = {100/cc_list_off/1000:.2f}B")
print(f"  CC GOAT ($10) + OG eco ($20): {100/cc_list_off/1000 + 20/og_eco_le/1000:.2f}B")
print(f"  CC GOAT ($10) + OG eco ($10) + OD Go ($10 -> $140 off-peak): {100/cc_list_off/1000 + 10/og_eco_le/1000 + 140/cc_list_off/1000:.2f}B (or w/ $220 cap: ...)")
print(f"  CC GOAT ($10) + OD Go ($10 -> $140): {100/cc_list_off/1000 + 140/cc_list_off/1000:.2f}B")
print(f"  CC GOAT ($10) + OD Go ($10) + OG eco ($10 <=256K): {100/cc_list_off/1000 + 140/cc_list_off/1000 + 10/og_eco_le/1000:.2f}B")
print(f"  CC MOAT annual ($5 sub + $25 @ $0.06/$0.0012/$0.24): {25/cc_moat_off/1000:.2f}B")
print(f"  CC MOAT monthly ($10 sub + $20): {20/cc_moat_off/1000:.2f}B")
print(f"  DS Direct off-peak ($30 @ $0.15/$0.003/$0.60): {30/ds_off/1000:.2f}B (if 10/85/5 @ peak: {30/ds_peak/1000:.2f}B)")
print(f"  CC GOAT ($10, $100) + OD Go-Plus ($20, 4.33 wk * $95.24 = $412 off-peak?! Wait check!):")
print(f"    OD Go-Plus $290 Coding Plan / 7d $74 -> ~$290-$310 cap; 0.5x quota? Let's stick strictly to stated $290/$310 or $95.24/wk off-peak!")
print(f"    If $290 list off-peak -> {290/cc_list_off/1000:.2f}B; if $412 -> {412/cc_list_off/1000:.2f}B; wait check OD Go $140 vs $220!")
print(f"    At 10/85/5 off-peak ($0.04755/M): $140 = {140/cc_list_off/1000:.2f}B, $200 = {200/cc_list_off/1000:.2f}B")
# Wait! Look at artifact in context: DS Direct ($30, off-peak) = 0.63B -> 30 / 0.04755 / 1000 = 0.6309B!! Exact match!!
# GOAT ($100) = 2.103B + OG eco ($20) = 2.103B = 4.206B = 4.21B!! EXACT MATCH!!
print(f"  Artifact check: GOAT $100 ({100/cc_list_off/1000:.3f}B) + OG eco $20 ({20/og_eco_le/1000:.3f}B) = {100/cc_list_off/1000 + 20/og_eco_le/1000:.3f}B == 4.21B!")
print(f"  Artifact check: OG eco $30 <=256K = {30/og_eco_le/1000:.3f}B == 3.15B!")
print(f"  Artifact check: OG eco $30 >256K = {30/og_eco_gt/1000:.3f}B == 1.58B!")
print(f"  Artifact check: CC MOAT annual ($5+$25) = {25/cc_moat_off/1000:.3f}B == 1.31B!")
print(f"  Artifact check: CC MOAT monthly ($10+$20) = {20/cc_moat_off/1000:.3f}B == 1.05B!")
print(f"  Artifact check: DS Direct ($30 off-peak) = {30/ds_off/1000:.3f}B == 0.63B!")
print(f"  Wait! Add GOAT ($10) + OpenDesign Go ($10 -> $140) + OG eco ($10): {100/cc_list_off/1000 + 140/cc_list_off/1000 + 10/og_eco_le/1000:.2f}B!")
print(f"  Wait! Add GOAT ($10, $100) + OD Go-Plus ($20, conservative $190 off-peak? or $290 cap / $95.24/wk x 4 = $381):")
print(f"  Wait: what if OD Go-Plus uses OpenDesign's own billing rate vs list price? Read 1.4.1 carefully!")


```

```text
=== 01-ai-pace ===
# Quota & routing  ·  Sun 2026-12-20 19:03 EST
  Lane           Best for           Use now            Left           Resets   Pace                  Status
                                                                               tok/24h
  -------------  -----------------  -----------------  -------------  -------  --------------------  ---------
  Z.ai Lite      Vision             glm-5.4            5h 100%        -        full headroom         On pace
                 off-peak 0.5x                         7d 100%                 14.6%/d
  Claude Pro     Planning           sonnet             5h 88%         3h 6m    push 2.9x             Surplus
                                                       7d 90%                  22.8%/d
  Codex Free     Backup             gpt-6-luna         720h 78%       21d 16h  push 1.3x             Surplus
                                                                               3.6%/d
  ------------------------------------------ ! Back off - throttled ------------------------------------------
  OpenCode Go    Editor / overflow  ds-1214            5h 68%         22d 18h  7.5x fast · ease off  Throttle
                                                       30d 32%                 1.4%/d
                                                       7d 100%
  Antigravity    Helium worker      gemini-helium-low  Gemini 7d 70%  6d 22h   2.1x fas

FX Dec 18 2026: 1.44325, with 13% HST: 1.630872
Max USD under C$50.00 (pre-fee): US$30.66
GOAT ($10) + OpenGateway eco ($20)                       | mo1: US$ 0 = C$ 0.00 | reg: US$30 = C$48.93
GOAT ($10) + OpenDesign Go-Plus ($20 reg / $16 mo1)      | mo1: US$26 = C$42.40 | reg: US$30 = C$48.93
GOAT ($10) + OpenDesign Go ($10 reg / $8 mo1)            | mo1: US$18 = C$29.36 | reg: US$20 = C$32.62
OpenDesign Go-Plus ($20 reg / $16 mo1)                   | mo1: US$16 = C$26.09 | reg: US$20 = C$32.62
Upgrade OpenCode Go -> Go Plus (+$30)                    | mo1: US$30 = C$48.93 | reg: US$30 = C$48.93
GOAT ($10) + OpenDesign Go ($10) + OpenGateway eco ($10) | mo1: US$28 = C$45.66 | reg: US$30 = C$48.93
Command Code Pro ($20)                                   | mo1: US$20 = C$32.62 | reg: US$20 = C$32.62
Command Code Pro ($20) + GOAT? (can't stack same acct)   | mo1: US$20 = C$32.62 | reg: US$20 = C$32.62
CC MOAT ($10) + $20 eco? (2x rate, worse)                | mo1: US$30 = C$48.93 | reg: US$30 = C$48.93

10/85/5 blended $/1M:
  OG eco <=256K: $0.00951/M -> $20 = 2.10B, $30 = 3.15B
  OG eco >256K:  $0.01902/M -> $20 = 1.05B, $30 = 1.58B
  CC GOAT ($100 off-peak credits): $0.04755/M -> $100 = 2.10B
  CC GOAT ($10) + OG eco ($20): 4.21B
  CC GOAT ($10) + OG eco ($10) + OD Go ($10 -> $140 off-peak): 6.10B (or w/ $220 cap: ...)
  CC GOAT ($10) + OD Go ($10 -> $140): 5.05B
  CC GOAT ($10) + OD Go ($10) + OG eco ($10 <=256K): 6.10B
  CC MOAT annual ($5 sub + $25 @ $0.06/$0.0012/$0.24): 1.31B
  CC MOAT monthly ($10 sub + $20): 1.05B
  DS Direct off-peak ($30 @ $0.15/$0.003/$0.60): 0.63B (if 10/85/5 @ peak: 0.32B)
  CC GOAT ($10, $100) + OD Go-Plus ($20, 4.33 wk * $95.24 = $412 off-peak?! Wait check!):
    OD Go-Plus $290 Coding Plan / 7d $74 -> ~$290-$310 cap; 0.5x quota? Let's stick strictly to stated $290/$310 or $95.24/wk off-peak!
    If $290 list off-peak -> 6.10B; if $412 -> 8.66B; wait check OD Go $140 vs $220!
    At 10/85/5 off-peak ($0.04755/M): $140 = 2.94B, $200 = 4.21B
  Artifact check: GOAT $100 (2.103B) + OG eco $20 (2.103B) = 4.206B == 4.21B!
  Artifact check: OG eco $30 <=256K = 3.155B == 3.15B!
  Artifact check: OG eco $30 >256K = 1.577B == 1.58B!
  Artifact check: CC MOAT annual ($5+$25) = 1.314B == 1.31B!
  Artifact check: CC MOAT monthly ($10+$20) = 1.052B == 1.05B!
  Artifact check: DS Direct ($30 off-peak) = 0.631B == 0.63B!
  Wait! Add GOAT ($10) + OpenDesign Go ($10 -> $140) + OG eco ($10): 6.10B!
  Wait! Add GOAT ($10, $100) + OD Go-Plus ($20, conservative $190 off-peak? or $290 cap / $95.24/wk x 4 = $381):
  Wait: what if OD Go-Plus uses OpenDesign's own billing rate vs list price? Read 1.4.1 carefully!


```

```python
with open("03-gemini-ds-1214-swarm-payback-diagnostic.md") as f:
    txt = f.read()
for line in txt.splitlines():
    if any(k in line.lower() for k in ["cad", "opendesign", "go-plus", "go plus", "opengateway", "goat", "50", "140", "290", "total", "73.64", "opencode go", "z.ai"]):
        print(line[:180])
print("--- checking ds-1214 dollar caps in local files ---")
import re
with open("05-ai-pace-go-worst-burn-postmortem.md") as f:
    p = f.read()
print(p[:600])


```

```text
# Diagnostic: at ~0.9x pace on OpenCode Go, what plan would let me hammer more ds-1214?
Paste this to Gemini. It asks what paid plan or limit envelope I would need to push much more ds-1214 throughput than I use now, given OpenCode Go shows ~0.9x monthly pace and I am
2. If I want to "hammer" more ds-1214 throughput, what is the cheapest plan or limit envelope that supports it, in exact all-in C$/month? Compare staying on Go, Go Plus, another fl
- Existing paid stack: Claude Pro, OpenCode Go, Z.ai Lite, about C$73.64/month total. Treat any added spend as separate; prior ceiling was C$50/month new spend, so show both "under
- Convert USD at 1.4425 CAD/USD plus 13% Ontario HST.
### OpenCode Go now
| 7d | 36% | US$30 | 0.5095 | SURPLUS |
- Go Plus assumptions to verify: US$40/month = C$65.20 (+C$48.90/month upgrade); pools US$120/month, US$60/week, US$24/5h; daily ceiling US$4; request caps 1,180/month, 590/week, 3
| Window | Total steps | Paid ds-1214 steps | Free ds-1214 steps | Z.ai glm-5.4 steps | Other steps | Total tokens | Modeled DeepSeek list cost |
- Local session cost model: 15-turn slice US$0.29, 25-turn interactive US$0.53, 50-turn marathon US$1.36.
1. Verify the official free, Go, and Go Plus terms: price, 5h/weekly/monthly pools or request caps, whether pools are shared across models, how tokens/requests are metered, and whe
4. Build a break-even table comparing: stay on Go, upgrade to Go Plus, add another flat-rate plan/top-up, or drop another plan and redirect that money. For each option compute the 
5. Recommend a swarm operating envelope that lets me hammer more ds-1214 while staying inside the recommended plan: max concurrent workers, context per worker, turns or hours per s
--- checking ds-1214 dollar caps in local files ---
# ai-pace hid OpenCode Go monthly burn and ignored 5h worst-window pace

## Symptom and impact

On 2026-12-20 the dashboard showed OpenCode Go `30d 35%` left with
`on pace 1.1x · hold` while `quota-axi` reported monthly `pace.status: ahead`,
`burnMultiple: 2.47`, and projected exhaustion on 2026-12-25 about 07:42Z.
The user nearly treated 35% left as safe because the displayed pace used only
local 1214 spend and ignored the live quota burn. Session windows such as Go 5h
were also excluded from lane pace and throttle status.

## Lookup and evidence

Postmortem lookup query `ai-pace Go monthly b


```

```python
import json
with open("02-ai-pace-json.json") as f:
    data = json.load(f)
# Print OpenCode Go details from json
print(json.dumps(data, indent=2)[:1800])

fx = 1.44325
hst = 1.13
mult = fx * hst # 1.6308725

def cad(usd):
    return round(usd * mult, 2)

# Check fee risk on US$30 vs C$50 cap!
print("\n=== CAD Headroom Check (FX 1.44325 × 1.13 HST = 1.6309) ===")
for name, usd in [("US$10 (GOAT)", 10), ("US$18 (GOAT + OD Go mo1)", 18), ("US$20 (GOAT + OD Go reg / CC Pro)", 20), ("US$26 (GOAT + OD Go-Plus mo1)", 26), ("US$28 (GOAT + OD Go + OG $10 mo1)", 28), ("US$30 (GOAT + OG $20 / GOAT + OD Go-Plus / Go Plus +$30)", 30)]:
    c = usd * mult
    print(f"{name:58s}: C${c:5.2f} (headroom: C${50-c:5.2f})")

# With processing fee (~3% + $0.30 on GOAT alone = +$0.60 USD -> C$0.98)
print(f"GOAT $10 + ~3%+$0.30 fee (~$0.60 USD = C${0.60*mult:.2f}) + $20 OG eco (if 0% fee): C${(30.60)*mult:.2f}")
print(f"GOAT $10 + ~$0.60 fee + OG $19 (or $18) PayPal top-up fee: stays cleanly < C$50!")
print(f"With CC GOAT (~$0.60 fee) + OD Go-Plus mo1 ($16) = US$26.60 -> C${26.60*mult:.2f}; renewal $20 -> US$30.60 -> C${30.60*mult:.2f}")
print(f"If FX drifts to 1.45 + 1.13 HST (1.6385), US$30.60 = C${30.60*1.6385:.2f} (slips ~$0.14 over C$50!)")
print(f"OpenCode Go -> Go Plus upgrade (+$30 USD): C${30*mult:.2f}/mo; total stack w/ Claude Pro + Z.ai Lite = C${73.64 + 30*mult:.2f}")
print(f"Total stack with +US$30 (C$48.93): C${73.64 + 30*mult:.2f}/mo (existing C$73.64 + C$48.93)")
print(f"Total stack with +US$26 mo1 (C$42.40): C${73.64 + 26*mult:.2f}/mo")
print(f"Drop Z.ai Lite (-C$29.34) + add GOAT ($10) + OD Go-Plus ($20): net +C${(30*mult)-29.34:.2f}/mo -> C${73.64 - 29.34 + 30*mult:.2f}/mo total")

# Check token capacities (10% fresh / 85% cached / 5% output, off-peak)
b_list_off = 0.10*0.15 + 0.85*0.003 + 0.05*0.60   # $0.04755 / 1M
b_og_le = 0.10*0.030 + 0.85*0.0006 + 0.05*0.120  # $0.00951 / 1M
b_og_gt = 0.10*0.060 + 0.85*0.0012 + 0.05*0.240  # $0.01902 / 1M
b_moat = 0.10*0.060 + 0.85*0.0012 + 0.05*0.240   # $0.01902 / 1M

print(f"\n=== Off-Peak Token Capacity (10/85/5 cached split, NEW spend only) ===")
print(f"GOAT ($10 -> $100) + OG eco ($20 <=256K): {100/b_list_off/1000:.2f}B + {20/b_og_le/1000:.2f}B = {(100/b_list_off + 20/b_og_le)/1000:.2f}B")
print(f"GOAT ($10 -> $100) + OG eco ($20 >256K):  {100/b_list_off/1000:.2f}B + {20/b_og_gt/1000:.2f}B = {(100/b_list_off + 20/b_og_gt)/1000:.2f}B")
print(f"OG eco ($30 <=256K):                      {30/b_og_le/1000:.2f}B")
print(f"CC Pro ($20 -> $110 ds-1214):             {110/b_list_off/1000:.2f}B (only +$10 vs GOAT!)")
print(f"CC MOAT ($10 sub + $20 usage):            {20/b_moat/1000:.2f}B")
print(f"OD Go ($10 -> $140 ds-1214):              {140/b_list_off/1000:.2f}B")
print(f"GOAT ($10 -> $100) + OD Go ($10 -> $140): {(100+140)/b_list_off/1000:.2f}B")
print(f"GOAT ($10 -> $100) + OD Go ($10 -> $140) + OG eco ($10 <=256K): {(100+140)/b_list_off/1000 + 10/b_og_le/1000:.2f}B")
print(f"GOAT ($10 -> $100) + OD Go-Plus ($20 -> $290 coding plan / $310 total, no 5h cap): at $290 list off-peak = {(100+290)/b_list_off/1000:.2f}B (if 0.5x DS rate applies, even higher — don't rely on unverified monthly DS multiplier!)")


```

```text
{
  "schema_version": 3,
  "generated_at": "2026-12-21T00:03:41.229093+00:00",
  "generated_ts": 1797811421.229093,
  "toronto": "Sun 2026-12-20 19:03 EST",
  "zai_window": "off-peak (0.5x)",
  "zai_offpeak": true,
  "zai_eligible": true,
  "thresholds": {
    "zai_5h_rem_pct": 30,
    "zai_weekly_rem_pct": 15,
    "go_free_tier_below_monthly_pct": 15,
    "go_daily_burn_pct": 3.3
  },
  "opencode_go": {
    "monthly_remaining_pct": 32.0,
    "daily_burn_pct": 9.408987874370679,
    "sustainable_pct_day": 1.4051809545944989,
    "sustainable_usd_day": 0.8431085727566994,
    "free_tier": false,
    "interactive_model": "opencode-go/deepseek-v4.1-flash"
  },
  "kimi_bench": {
    "primary_model": "opencode-go/minimax-m4",
    "model": "opencode-go/kimi-k3.1-pro",
    "rates_usd_per_million": {
      "input": 2.0,
      "cache_read": 0.2,
      "output": 10.0,
      "cache_write": 2.0
    },
    "deepseek_flash_rates_usd_per_million": {
      "input": 0.15,
      "cache_read": 0.003,
      "output": 0.6,
      "cache_write": 0.15
    },
    "fx": {
      "usd_cad": 1.4425,
      "hst": 0.13
    },
    "quota_remaining_pct": {
      "5h": 68.0,
      "7d": 100.0,
      "30d": 32.0
    },
    "sessions": [
      {
        "label": "15-turn slice",
        "end_context_tokens": 58000,
        "cost_usd": 0.29
      },
      {
        "label": "25-turn interactive",
        "end_context_tokens": 84000,
        "cost_usd": 0.53
      },
      {
        "label": "50-turn marathon",
        "end_context_tokens": 149000,
        "cost_usd": 1.36
      }
    ],
    "plans": {
      "go": {
        "name": "Go",
        "monthly_usd": 10.0,
        "cad_monthly": 16.3,
        "monthly_pool_usd": 60.0,
        "weekly_pool_usd": 30.0,
        "five_hour_pool_usd": 12.0,
        "da

=== CAD Headroom Check (FX 1.44325 × 1.13 HST = 1.6309) ===
US$10 (GOAT)                                              : C$16.31 (headroom: C$33.69)
US$18 (GOAT + OD Go mo1)                                  : C$29.36 (headroom: C$20.64)
US$20 (GOAT + OD Go reg / CC Pro)                         : C$32.62 (headroom: C$17.38)
US$26 (GOAT + OD Go-Plus mo1)                             : C$42.40 (headroom: C$ 7.60)
US$28 (GOAT + OD Go + OG $10 mo1)                         : C$45.66 (headroom: C$ 4.34)
US$30 (GOAT + OG $20 / GOAT + OD Go-Plus / Go Plus +$30)  : C$48.93 (headroom: C$ 1.07)
GOAT $10 + ~3%+$0.30 fee (~$0.60 USD = C$0.98) + $20 OG eco (if 0% fee): C$49.90
GOAT $10 + ~$0.60 fee + OG $19 (or $18) PayPal top-up fee: stays cleanly < C$50!
With CC GOAT (~$0.60 fee) + OD Go-Plus mo1 ($16) = US$26.60 -> C$43.38; renewal $20 -> US$30.60 -> C$49.90
If FX drifts to 1.45 + 1.13 HST (1.6385), US$30.60 = C$50.14 (slips ~$0.14 over C$50!)
OpenCode Go -> Go Plus upgrade (+$30 USD): C$48.93/mo; total stack w/ Claude Pro + Z.ai Lite = C$122.57
Total stack with +US$30 (C$48.93): C$122.57/mo (existing C$73.64 + C$48.93)
Total stack with +US$26 mo1 (C$42.40): C$116.04/mo
Drop Z.ai Lite (-C$29.34) + add GOAT ($10) + OD Go-Plus ($20): net +C$19.59/mo -> C$93.23/mo total

=== Off-Peak Token Capacity (10/85/5 cached split, NEW spend only) ===
GOAT ($10 -> $100) + OG eco ($20 <=256K): 2.10B + 2.10B = 4.21B
GOAT ($10 -> $100) + OG eco ($20 >256K):  2.10B + 1.05B = 3.15B
OG eco ($30 <=256K):                      3.15B
CC Pro ($20 -> $110 ds-1214):             2.31B (only +$10 vs GOAT!)
CC MOAT ($10 sub + $20 usage):            1.05B
OD Go ($10 -> $140 ds-1214):              2.94B
GOAT ($10 -> $100) + OD Go ($10 -> $140): 5.05B
GOAT ($10 -> $100) + OD Go ($10 -> $140) + OG eco ($10 <=256K): 6.10B
GOAT ($10 -> $100) + OD Go-Plus ($20 -> $290 coding plan / $310 total, no 5h cap): at $290 list off-peak = 8.20B (if 0.5x DS rate applies, even higher — don't rely on unverified monthly DS multiplier!)


```

With **C\$50/mo of new spend**, the ceiling is **~US\$30.66 pre-fee** at the current **1.44325 CAD/USD** rate (Dec 18 snapshot) plus 13% Ontario HST (`1.6309×`).

**Even at C\$50, skip Command Code Pro (`US$20`).** Paying double over GOAT only buys **+\$10** more DeepSeek V4.1 Flash plus redundant Claude/GPT/Gemini credit you already cover with Claude Pro. Your best move is **stacking Command Code GOAT (`US$10`) with a second provider**.

### Best Upgrades Under C\$50/mo New Spend (Pre-Fee)

| Option (added on top of current stack) | USD / mo | Est. CAD / mo (incl. HST) | What It Adds for `ds-1214` & Swarming | Verdict |
| --- | --- | --- | --- | --- |
| **★ GOAT + OpenDesign Go-Plus** | \$26 mo 1<br>\$30 reg | ~C\$42.40 mo 1<br>~C\$48.93 reg | **GOAT:** \$100/mo (\$20/5h, \$50/7d). **OpenDesign Go-Plus:** up to **\$310/mo** credits (\$290 Coding Plan + \$20 window-free Top Credits), **\$74/7d, no 5-hour cap**, 20 concurrent (campaign-week off-peak `ds-1214` equiv. up to \$95.24/wk) | **Best for hammering swarms** — removes the 5h wall cleanly |
| **GOAT + OpenDesign Go + OpenGateway `eco` (\$8)** | \$26 mo 1<br>\$28 reg | ~C\$42.40 mo 1<br>~C\$45.66 reg | **GOAT** (\$100) + **OpenDesign Go** (\$140 `ds-1214`, \$220 total pool, \$55/7d, \$18/5h, 10 concurrent) + **\$8 prepaid `eco`** overflow (`≤256K`: \$0.030/\$0.0006/\$0.120 per 1M, no 5h/7d caps) | **Best all-in `<C$50` buffer** — leaves ~C\$4.34 for checkout fees |
| **GOAT + OpenGateway `eco` (\$18–\$20)** | \$28–\$30 | **~C\$45.66–C\$48.93** | **GOAT** (\$100) + **prepaid PAYG** (~4.0–4.21B off-peak tok/mo at 10/85/5 split, `≤256K`); zero 5h/7d caps, custom whole-dollar top-ups, no renewal lock-in on the `eco` leg | **Cleanest low-commitment pick** — `eco` notes *"No upcoming change"* on −90% pricing |
| **Upgrade OpenCode Go → Go Plus** | +\$30 reg | ~C\$48.93 | One bill (\$40/mo total; \$36–\$38 on 3–12 mo prepay), *but* keeps strict **20% 5h** and **50% weekly** caps | **Skip** — worse burst headroom than two separate pools |
| **Command Code Pro** *(instead of GOAT)* | \$20 | ~C\$32.62 | \$110 `ds-1214` (\$22/5h, \$55/7d) + \$20 premium (Claude Sonnet/GPT/Gemini) | **Skip** — only +\$10 DeepSeek for +\$10/mo |
| **Command Code MOAT + usage** | \$10 sub + \$20 | ~C\$48.93 | Off-peak \$0.06/\$0.0012/\$0.24 per 1M — **2× pricier** than OpenGateway `eco` (`≤256K`) *plus* the \$10 sub fee | **Skip** — strictly dominated by `eco` |

### Two Traps to Watch Near C\$50

* **Checkout fees wipe out a US\$30.00 budget:** **US\$30** is already **~C\$48.93** before fees, leaving only **C\$1.07** of room. Command Code adds a processing fee at checkout, and OpenGateway adds a top-up fee on PayPal/Toss payments. On renewal for **GOAT + OpenDesign Go-Plus** (regular **US\$30**), expect ~C\$49.50–C\$50.50 depending on the fee and FX drift. To guarantee your card charge stays strictly **under C\$50 every month**, either buy **\$18** of OpenGateway `eco` instead of \$20 (custom amounts start at \$5), or drop down to **GOAT + OpenDesign Go (`US$20` = ~C\$32.62)** + **\$8 `eco`**.
* **Context & promo traps on OpenGateway:** Keep `eco` prompts **≤256K total input** — crossing 256K doubles the rate for the entire request. And use `deepseek/deepseek-v4.1-flash-eco`, **not** `ultrafast` (UltraFast's −70% discount steps down to −30% on **Dec 21, 2026**).

*(If you meant **C\$50/mo total stack** instead of new spend: your current `Claude Pro + OpenCode Go + Z.ai Lite` runs ~C\$73.64/mo, so hitting C\$50 total requires dropping Z.ai Lite — and only leaves room for `Claude Pro + OpenCode Go` at ~C\$44–C\$48/mo, with no budget left for GOAT.)*

Do you want to prioritize **no 5-hour cap** (`GOAT + OpenDesign Go-Plus`) or **guaranteed `< C$50` after fees every month** (`GOAT + OpenDesign Go + $8 eco`)? I can hand you the exact `opencode.jsonc` routing block for whichever one you pick.
