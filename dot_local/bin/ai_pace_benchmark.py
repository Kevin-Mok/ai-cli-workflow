"""OpenCode Go model benchmarks and read-only OpenCode DB workload replay."""

import json
import os
import sqlite3
import textwrap
from datetime import datetime
from zoneinfo import ZoneInfo

GO_FLASH = "opencode-go/deepseek-v4.1-flash"
FREE_FLASH = "opencode/deepseek-v4.1-flash-free"
KIMI_MODEL = "opencode-go/kimi-k3.1-pro"
MINIMAX_M4 = "opencode-go/minimax-m4"
TORONTO = ZoneInfo("America/Toronto")

# USD per 1M tokens. cache_write is priced as uncached input unless a provider
# supplies a distinct write rate.
KIMI_RATES = {"input": 2.00, "cache_read": 0.20, "output": 10.00, "cache_write": 2.00}
MINIMAX_RATES = {"input": 0.80, "cache_read": 0.05, "output": 3.10, "cache_write": 0.80}
DEEPSEEK_FLASH_RATES = {
    "input": 0.15, "cache_read": 0.003, "output": 0.60, "cache_write": 0.15,
}
MODEL_RATES = {KIMI_MODEL: KIMI_RATES, MINIMAX_M4: MINIMAX_RATES}
USD_CAD_FX = 1.4425
HST_RATE = 0.13

KIMI_SESSIONS = [
    ("15-turn slice", 58000, 0.29),
    ("25-turn interactive", 84000, 0.53),
    ("50-turn marathon", 149000, 1.36),
]
# Same observed workload shapes as Kimi, scaled by the reviewed $25.09/$86.81
# MiniMax/Kimi replay ratio and rounded to usable estimates.
MINIMAX_SESSIONS = [
    ("15-turn slice", 58000, 0.08),
    ("25-turn interactive", 84000, 0.15),
    ("50-turn marathon", 149000, 0.39),
]

KIMI_PLANS = {
    "go": {
        "name": "Go", "monthly_usd": 10.00,
        "cad_monthly": round(10.00 * USD_CAD_FX * (1 + HST_RATE), 2),
        "monthly_pool_usd": 60.00, "weekly_pool_usd": 30.00,
        "five_hour_pool_usd": 12.00, "daily_ceiling_usd": 2.00,
        "monthly_requests": 588, "weekly_requests": 294, "five_hour_requests": 158,
        "upgrade_cad": None,
    },
    "go_plus": {
        "name": "Go Plus", "monthly_usd": 40.00,
        "cad_monthly": round(40.00 * USD_CAD_FX * (1 + HST_RATE), 2),
        "monthly_pool_usd": 120.00, "weekly_pool_usd": 60.00,
        "five_hour_pool_usd": 24.00, "daily_ceiling_usd": 4.00,
        "monthly_requests": 1180, "weekly_requests": 590, "five_hour_requests": 318,
        "upgrade_cad": None,
    },
}
MINIMAX_PLANS = {
    "go": {
        "name": "Go", "monthly_usd": 10.00,
        "cad_monthly": round(10.00 * USD_CAD_FX * (1 + HST_RATE), 2),
        "monthly_pool_usd": 15.00, "weekly_pool_usd": 7.50,
        "five_hour_pool_usd": 3.00, "daily_ceiling_usd": 0.50,
        "monthly_requests": 3950, "weekly_requests": 1975, "five_hour_requests": 790,
        "upgrade_cad": None,
    },
    "go_plus": {
        "name": "Go Plus", "monthly_usd": 40.00,
        "cad_monthly": round(40.00 * USD_CAD_FX * (1 + HST_RATE), 2),
        "monthly_pool_usd": 60.00, "weekly_pool_usd": 30.00,
        "five_hour_pool_usd": 12.00, "daily_ceiling_usd": 2.00,
        "monthly_requests": 15800, "weekly_requests": 7900, "five_hour_requests": 3160,
        "upgrade_cad": None,
    },
}
for plans in (KIMI_PLANS, MINIMAX_PLANS):
    plans["go_plus"]["upgrade_cad"] = round(
        plans["go_plus"]["cad_monthly"] - plans["go"]["cad_monthly"], 2)


def _empty_tokens():
    return {"input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "reasoning": 0}


def _add_tokens(dst, src):
    for key in dst:
        dst[key] += src.get(key, 0)


def _tokens_from_data(data):
    tokens = data.get("tokens") or {}
    cache = tokens.get("cache") or {}
    return {
        "input": int(tokens.get("input") or 0),
        "cache_read": int(cache.get("read") or 0),
        "cache_write": int(cache.get("write") or 0),
        "output": int(tokens.get("output") or 0),
        "reasoning": int(tokens.get("reasoning") or 0),
    }


def token_cost(tokens, rates):
    return (
        tokens.get("input", 0) * rates["input"]
        + tokens.get("cache_read", 0) * rates["cache_read"]
        + tokens.get("cache_write", 0) * rates.get("cache_write", rates["input"])
        + (tokens.get("output", 0) + tokens.get("reasoning", 0)) * rates["output"]
    ) / 1_000_000.0


def total_tokens(tokens):
    return sum(tokens.get(key, 0) for key in
               ("input", "cache_read", "cache_write", "output", "reasoning"))


def _model_id(data):
    model = data.get("model") or {}
    return "%s/%s" % (model.get("providerID", "?"), model.get("id", "?"))


def _raw_db_cost(data):
    tokens = data.get("tokens") or {}
    cost = data.get("cost")
    if cost is None and isinstance(tokens, dict):
        cost = tokens.get("cost")
    try:
        return float(cost or 0)
    except (TypeError, ValueError):
        return 0.0


def _new_spend():
    return {"tokens": _empty_tokens(), "steps": 0, "db_cost": 0.0}


def _finish_spend(spend, rates):
    spend["total_tokens"] = total_tokens(spend["tokens"])
    spend["cost_usd"] = token_cost(spend["tokens"], rates)
    return spend


def load_opencode_workload(now, db_path=None, toronto=None):
    """Read rate-adjusted model spend and replay tokens without writing the DB."""
    db_path = db_path or os.environ.get(
        "AI_PACE_OPENCODE_DB",
        os.path.join(os.path.expanduser("~"), ".local", "share", "opencode", "opencode.db"))
    toronto = toronto or TORONTO
    result = {
        "db_path": db_path,
        "available": False,
        "windows": {},
        "model_spend_24h": {},
        "kimi_spend": None,
        "error": None,
    }
    if not os.path.isfile(db_path):
        result["error"] = "opencode.db not found"
        return result

    db = None
    try:
        uri = "file:%s?mode=ro" % db_path
        db = sqlite3.connect(uri, uri=True, timeout=5)
        db.row_factory = sqlite3.Row
        since_3d = int((now - 3 * 86400) * 1000)
        since_24h = int((now - 86400) * 1000)
        acc = {
            "24h": {"tokens": _empty_tokens(), "steps": 0, "models": {}},
            "3d": {"tokens": _empty_tokens(), "steps": 0, "models": {}},
        }
        hybrid_3d = {"day": _empty_tokens(), "night": _empty_tokens()}
        rolling = {model: _new_spend() for model in MODEL_RATES}
        kimi_all_time = _new_spend()

        rows = db.execute(
            "SELECT time_created, data FROM session_message "
            "WHERE time_created > ? ORDER BY time_created", (since_3d,))
        for row in rows:
            try:
                data = json.loads(row["data"])
                if not isinstance(data, dict) or not isinstance(data.get("tokens"), dict):
                    continue
                tokens = _tokens_from_data(data)
                model = _model_id(data)
                created_ms = int(row["time_created"] or 0)
            except (TypeError, ValueError, json.JSONDecodeError):
                continue

            local = datetime.fromtimestamp(created_ms / 1000.0, toronto)
            overnight = local.hour >= 20 or local.hour < 8
            for label, floor in (("3d", since_3d), ("24h", since_24h)):
                if created_ms > floor:
                    bucket = acc[label]
                    _add_tokens(bucket["tokens"], tokens)
                    bucket["steps"] += 1
                    bucket["models"][model] = bucket["models"].get(model, 0) + 1
            _add_tokens(hybrid_3d["night" if overnight else "day"], tokens)
            if created_ms > since_24h and model in rolling:
                spend = rolling[model]
                _add_tokens(spend["tokens"], tokens)
                spend["steps"] += 1
                spend["db_cost"] += _raw_db_cost(data)

        for key in ("24h", "3d"):
            tokens = acc[key]["tokens"]
            acc[key]["total_tokens"] = total_tokens(tokens)
            acc[key]["kimi_cost_usd"] = token_cost(tokens, KIMI_RATES)
            acc[key]["minimax_cost_usd"] = token_cost(tokens, MINIMAX_RATES)
            acc[key]["deepseek_cost_usd"] = token_cost(tokens, DEEPSEEK_FLASH_RATES)

        day_tokens = total_tokens(hybrid_3d["day"])
        night_tokens = total_tokens(hybrid_3d["night"])
        total_3d = acc["3d"]["total_tokens"]
        hybrid_modeled = bool(total_3d and night_tokens == 0)
        if hybrid_modeled:
            # No overnight observations: model a 30% interactive MiniMax and
            # 70% overnight DeepSeek Flash split instead of 100% daytime.
            hybrid_cost = (
                0.30 * acc["3d"]["minimax_cost_usd"]
                + 0.70 * acc["3d"]["deepseek_cost_usd"]
            )
        else:
            hybrid_cost = (
                token_cost(hybrid_3d["day"], MINIMAX_RATES)
                + token_cost(hybrid_3d["night"], DEEPSEEK_FLASH_RATES)
            )
        acc["3d"].update({
            "hybrid_cost_usd": hybrid_cost,
            "hybrid_modeled": hybrid_modeled,
            "hybrid_day_tokens": day_tokens,
            "hybrid_night_tokens": night_tokens,
        })
        result["windows"] = acc
        result["model_spend_24h"] = {
            model: _finish_spend(spend, MODEL_RATES[model])
            for model, spend in rolling.items()
        }

        # Keep the established all-time Kimi field for existing JSON consumers.
        krows = db.execute(
            "SELECT data FROM session_message WHERE data LIKE '%kimi-k3.1-pro%'")
        for (raw,) in krows:
            try:
                data = json.loads(raw)
                if not isinstance(data, dict) or not isinstance(data.get("tokens"), dict):
                    continue
                if _model_id(data) != KIMI_MODEL:
                    continue
                tokens = _tokens_from_data(data)
            except (TypeError, ValueError, json.JSONDecodeError):
                continue
            _add_tokens(kimi_all_time["tokens"], tokens)
            kimi_all_time["steps"] += 1
            kimi_all_time["db_cost"] += _raw_db_cost(data)
        result["kimi_spend"] = _finish_spend(kimi_all_time, KIMI_RATES)
        result["available"] = True
    except Exception as exc:  # noqa: BLE001 - dashboard degrades to quota-only output
        result["error"] = str(exc)
    finally:
        if db is not None:
            db.close()
    return result


def _quota_remaining(quota):
    provider = next((item for item in quota.get("providers", [])
                     if item.get("provider") == "opencode-go"), None)
    windows = (provider or {}).get("windows", [])
    remaining = {}
    for key, ids in (("5h", ("rolling", "five_hour")),
                     ("7d", ("weekly", "seven_day")),
                     ("30d", ("monthly", "thirty_day"))):
        window = next((item for item in windows if item.get("id") in ids), None)
        remaining[key] = (
            float(window["percentRemaining"])
            if window and window.get("percentRemaining") is not None else None
        )
    return remaining, provider


def _parse_ts(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if parsed.tzinfo is None:
        from datetime import timezone
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.timestamp()


def _cycle_burn(now, provider, plans):
    window = next((item for item in (provider or {}).get("windows", [])
                   if item.get("id") in ("monthly", "thirty_day")), None)
    burn_pct = None
    if window and window.get("percentRemaining") is not None:
        reset_ts = _parse_ts(window.get("resetsAt"))
        if reset_ts:
            days_left = max((reset_ts - now) / 86400.0, 0.05)
            elapsed = 30.0 - days_left
            if elapsed > 0.05:
                burn_pct = (100.0 - float(window["percentRemaining"])) / elapsed
    burn_usd = {
        key: (burn_pct / 100.0 * spec["monthly_pool_usd"]
              if burn_pct is not None else None)
        for key, spec in plans.items()
    }
    return burn_pct, burn_usd


def _fill_plan_windows(plans, specs, sessions, remaining, blend_primary):
    for key, spec in specs.items():
        plan = plans[key]
        pools = {
            "5h": spec["five_hour_pool_usd"],
            "7d": spec["weekly_pool_usd"],
            "30d": spec["monthly_pool_usd"],
        }
        for window_name, pool in pools.items():
            pct = remaining.get(window_name)
            remaining_usd = pool * pct / 100.0 if pct is not None else None
            headroom_m = (
                remaining_usd / blend_primary
                if remaining_usd is not None and blend_primary else None
            )
            session_counts = {
                label: (int(remaining_usd // cost) if remaining_usd is not None else None)
                for label, _context, cost in sessions
            }
            remaining_requests = (
                int(spec["five_hour_requests"] * pct / 100.0)
                if window_name == "5h" and pct is not None else None
            )
            plan["windows"][window_name] = {
                "pool_usd": pool,
                "remaining_pct": pct,
                "remaining_usd": (round(remaining_usd, 2)
                                  if remaining_usd is not None else None),
                "token_headroom_m": (round(headroom_m, 3)
                                     if headroom_m is not None else None),
                "remaining_requests": remaining_requests,
                "sessions": session_counts,
            }


def _fill_plan_replay(plans, blend_primary, blend_hybrid,
                      cost_primary, cost_hybrid, primary_key):
    for plan in plans.values():
        monthly_pool = plan["monthly_pool_usd"]
        cad = plan["cad_monthly"]
        copies_primary = monthly_pool / cost_primary if cost_primary > 0 else None
        copies_hybrid = monthly_pool / cost_hybrid if cost_hybrid > 0 else None
        tokens_per_cad_primary = (
            monthly_pool / blend_primary / cad if blend_primary else None
        )
        tokens_per_cad_hybrid = (
            monthly_pool / blend_hybrid / cad if blend_hybrid else None
        )
        plan["replay"] = {
            "copies_per_month_100pct_%s" % primary_key: (
                round(copies_primary, 2) if copies_primary is not None else None),
            "copies_per_month_hybrid": (
                round(copies_hybrid, 2) if copies_hybrid is not None else None),
            "usable_m_tokens_per_cad_%s" % primary_key: (
                round(tokens_per_cad_primary, 2)
                if tokens_per_cad_primary is not None else None),
            "usable_m_tokens_per_cad_hybrid": (
                round(tokens_per_cad_hybrid, 2)
                if tokens_per_cad_hybrid is not None else None),
        }


def _new_plans(specs, sessions, remaining, blend_primary, blend_hybrid,
               cost_primary, cost_hybrid, primary_key):
    plans = {}
    for key, spec in specs.items():
        plans[key] = dict(spec)
        plans[key]["windows"] = {}
    _fill_plan_windows(plans, specs, sessions, remaining, blend_primary)
    _fill_plan_replay(
        plans, blend_primary, blend_hybrid, cost_primary, cost_hybrid, primary_key)
    return plans


def _spend_for(workload, model):
    if not workload.get("available"):
        return None
    return (workload.get("model_spend_24h") or {}).get(
        model, _finish_spend(_new_spend(), MODEL_RATES[model]))


def _guardrail(model, plans, remaining, spend, burn_pct, burn_usd, fallback):
    reasons = []
    five_hour = remaining.get("5h")
    if five_hour is not None and five_hour < 25:
        reasons.append("5h remaining %.0f%% < 25%%" % five_hour)
    rolling_usd = spend.get("cost_usd") if spend is not None else None
    if rolling_usd is not None:
        for key in ("go", "go_plus"):
            spec = plans[key]
            ceiling = spec["daily_ceiling_usd"]
            if rolling_usd > ceiling:
                reasons.append(
                    "%s rolling 24h spend $%.2f > $%.2f/day %s cap" % (
                        model, rolling_usd, ceiling, spec["name"]))

    if fallback == "minimax":
        switch_to = [FREE_FLASH, GO_FLASH]
        advice = (
            "Use ocf (%s) -> ocd (%s, $100/$200 cap)" % (FREE_FLASH, GO_FLASH)
            if reasons else "Hold oc (%s, low)" % MINIMAX_M4
        )
    else:
        switch_to = [FREE_FLASH, GO_FLASH, MINIMAX_M4]
        advice = (
            "Use ocf (%s) -> ocd (%s) -> oc (%s, low)" % (
                FREE_FLASH, GO_FLASH, MINIMAX_M4)
            if reasons else "Hold %s for bounded escalation" % KIMI_MODEL
        )
    return {
        "triggered": bool(reasons),
        "spend_available": spend is not None,
        "thresholds": {
            # Legacy informational field; no longer a guardrail trigger.
            "daily_burn_pct": 3.3,
            "rolling_24h_usd": {
                key: spec["daily_ceiling_usd"] for key, spec in plans.items()
            },
            "five_hour_remaining_pct": 25,
        },
        "rolling_24h_spend_usd": rolling_usd,
        "daily_burn_pct": round(burn_pct, 2) if burn_pct is not None else None,
        "daily_burn_usd_go": (round(burn_usd["go"], 2)
                              if burn_usd.get("go") is not None else None),
        "daily_burn_usd_go_plus": (round(burn_usd["go_plus"], 2)
                                   if burn_usd.get("go_plus") is not None else None),
        "five_hour_remaining_pct": five_hour,
        "reasons": reasons,
        "switch_to": switch_to,
        "advice": advice,
    }


def build_kimi_bench(now, local, quota, workload):
    """Build the MiniMax-primary benchmark; retain legacy Kimi payload fields."""
    del local  # Kept in the public signature for compatibility.
    remaining, provider = _quota_remaining(quota)
    windows = workload.get("windows") or {}
    window_3d = windows.get("3d") or {}
    total_3d = window_3d.get("total_tokens") or 0
    cost_kimi = window_3d.get("kimi_cost_usd") or 0.0
    cost_minimax = window_3d.get("minimax_cost_usd") or 0.0
    cost_deepseek = window_3d.get("deepseek_cost_usd") or 0.0
    cost_hybrid = window_3d.get("hybrid_cost_usd") or 0.0
    blend_kimi = cost_kimi / total_3d * 1_000_000.0 if total_3d else None
    blend_minimax = cost_minimax / total_3d * 1_000_000.0 if total_3d else None
    blend_hybrid = cost_hybrid / total_3d * 1_000_000.0 if total_3d else None

    kimi_plans = _new_plans(
        KIMI_PLANS, KIMI_SESSIONS, remaining, blend_kimi, blend_hybrid,
        cost_kimi, cost_hybrid, "kimi")
    minimax_plans = _new_plans(
        MINIMAX_PLANS, MINIMAX_SESSIONS, remaining, blend_minimax, blend_hybrid,
        cost_minimax, cost_hybrid, "minimax")
    kimi_burn_pct, kimi_burn_usd = _cycle_burn(now, provider, KIMI_PLANS)
    minimax_burn_pct, minimax_burn_usd = _cycle_burn(now, provider, MINIMAX_PLANS)
    model_spend = workload.get("model_spend_24h") or {} if workload.get("available") else {}
    kimi_guard = _guardrail(
        KIMI_MODEL, KIMI_PLANS, remaining, _spend_for(workload, KIMI_MODEL),
        kimi_burn_pct, kimi_burn_usd, "kimi")
    minimax_guard = _guardrail(
        MINIMAX_M4, MINIMAX_PLANS, remaining, _spend_for(workload, MINIMAX_M4),
        minimax_burn_pct, minimax_burn_usd, "minimax")

    return {
        "primary_model": MINIMAX_M4,
        "model": KIMI_MODEL,
        "rates_usd_per_million": KIMI_RATES,
        "deepseek_flash_rates_usd_per_million": DEEPSEEK_FLASH_RATES,
        "fx": {"usd_cad": USD_CAD_FX, "hst": HST_RATE},
        "quota_remaining_pct": remaining,
        "sessions": [
            {"label": label, "end_context_tokens": context, "cost_usd": cost}
            for label, context, cost in KIMI_SESSIONS
        ],
        "plans": kimi_plans,
        "minimax": {
            "model": MINIMAX_M4,
            "rates_usd_per_million": MINIMAX_RATES,
            "sessions": [
                {"label": label, "end_context_tokens": context, "cost_usd": cost}
                for label, context, cost in MINIMAX_SESSIONS
            ],
            "plans": minimax_plans,
        },
        "workload": workload,
        "replay": {
            "period_days": 3,
            "blended_rate_kimi_usd_per_m": (round(blend_kimi, 4) if blend_kimi else None),
            "blended_rate_minimax_usd_per_m": (
                round(blend_minimax, 4) if blend_minimax else None),
            "blended_rate_hybrid_usd_per_m": (
                round(blend_hybrid, 4) if blend_hybrid else None),
            "cost_3d_kimi_usd": round(cost_kimi, 4),
            "cost_3d_minimax_usd": round(cost_minimax, 4),
            "cost_3d_deepseek_usd": round(cost_deepseek, 4),
            "cost_3d_hybrid_usd": round(cost_hybrid, 4),
            "hybrid_modeled": bool(window_3d.get("hybrid_modeled")),
            "tokens_3d": total_3d,
        },
        "model_spend_24h": model_spend,
        "kimi_spend_so_far": workload.get("kimi_spend"),
        "guardrail": kimi_guard,
        "minimax_guardrail": minimax_guard,
    }


def render_kimi(state, detailed=False, plain=False, color=True, paint=None):
    benchmark = state.get("kimi_bench")
    if not benchmark:
        return []
    if paint is None:
        paint = lambda text, style=None: text  # noqa: E731

    dash = "-" if plain else "—"
    separator = " | " if plain else " · "
    arrow = "->" if plain else "→"

    def num(value, fmt="%s"):
        return dash if value is None else fmt % value

    remaining = benchmark["quota_remaining_pct"]
    kimi_plans = benchmark["plans"]
    minimax = benchmark["minimax"]
    minimax_plans = minimax["plans"]
    workload = benchmark.get("workload") or {}
    windows = workload.get("windows") or {}
    window_3d = windows.get("3d") or {}
    window_24h = windows.get("24h") or {}
    replay = benchmark["replay"]
    out = []

    title = "MiniMax M4 daily driver + Kimi K3.1 Pro: Go ($10) vs Go Plus ($40)"
    out.append(paint(("# " if plain else "📊 ") + title, "bold"))

    if detailed:
        for label, model, rates, plans in (
            ("MiniMax M4", MINIMAX_M4, MINIMAX_RATES, minimax_plans),
            ("Kimi K3.1 Pro", KIMI_MODEL, KIMI_RATES, kimi_plans),
        ):
            out.append("  %s rates (%s): $%.2f/1M uncached in%s$%.2f/1M cached in%s$%.2f/1M out" % (
                label, model, rates["input"], separator, rates["cache_read"],
                separator, rates["output"]))
            for key in ("go", "go_plus"):
                plan = plans[key]
                upgrade = (" (+C$%.2f/mo upgrade)" % plan["upgrade_cad"]) if plan.get("upgrade_cad") else ""
                approx = "~" if plain else "≈"
                out.append("    %s: US$%.0f/mo %s C$%.2f/mo at %.4f FX + 13%% HST%s" % (
                    plan["name"], plan["monthly_usd"], approx,
                    plan["cad_monthly"], benchmark["fx"]["usd_cad"], upgrade))
                out.append("      monthly $%.2f (~%d req)%sweekly 50%% $%.2f (~%d req)" % (
                    plan["monthly_pool_usd"], plan["monthly_requests"], separator,
                    plan["weekly_pool_usd"], plan["weekly_requests"]))
                out.append("      5h 20%% $%.2f (~%d req)%sdaily $%.2f/day" % (
                    plan["five_hour_pool_usd"], plan["five_hour_requests"], separator,
                    plan["daily_ceiling_usd"]))

    out.append("  Live OpenCode Go remaining: 5h %s%s7d %s%s30d %s" % (
        num(remaining.get("5h"), "%.0f%%"), separator,
        num(remaining.get("7d"), "%.0f%%"), separator,
        num(remaining.get("30d"), "%.0f%%")))

    if workload.get("available"):
        tokens_3d = window_3d.get("tokens") or {}
        out.append("  3d replay: %d steps / %.2fM tok = $%.2f MiniMax / $%.2f Kimi" % (
            window_3d.get("steps", 0), (window_3d.get("total_tokens") or 0) / 1e6,
            window_3d.get("minimax_cost_usd") or 0.0,
            window_3d.get("kimi_cost_usd") or 0.0))
        if detailed:
            out.append("    token mix: in %.2fM, cached %.2fM, out+reasoning %.2fM" % (
                (tokens_3d.get("input", 0) + tokens_3d.get("cache_write", 0)) / 1e6,
                tokens_3d.get("cache_read", 0) / 1e6,
                (tokens_3d.get("output", 0) + tokens_3d.get("reasoning", 0)) / 1e6))
        out.append("  24h observed: %d steps / %.2fM tok" % (
            window_24h.get("steps", 0), (window_24h.get("total_tokens") or 0) / 1e6))
        for label, model in (("MiniMax M4", MINIMAX_M4), ("Kimi K3.1 Pro", KIMI_MODEL)):
            spend = (benchmark.get("model_spend_24h") or {}).get(model) or {}
            out.append("  Rolling 24h %s: $%.2f rate-adjusted (%d steps%sraw DB $%.4f)" % (
                label, spend.get("cost_usd") or 0.0, spend.get("steps", 0),
                separator, spend.get("db_cost") or 0.0))
        if detailed:
            spend = benchmark.get("kimi_spend_so_far") or {}
            out.append("  All-time Kimi record: $%.2f rate-adjusted (%d steps, %.2fM tok%sraw DB $%.4f)" % (
                spend.get("cost_usd") or 0.0, spend.get("steps", 0),
                (spend.get("total_tokens") or 0) / 1e6, separator,
                spend.get("db_cost") or 0.0))
    else:
        out.append("  Workload: %s" % (workload.get("error") or "unavailable"))

    window_names = ("5h", "7d", "30d") if detailed else ("5h",)
    for label, plans in (("MiniMax", minimax_plans), ("Kimi", kimi_plans)):
        for key in ("go", "go_plus"):
            plan = plans[key]
            for window_name in window_names:
                window = plan["windows"][window_name]
                sessions = window["sessions"]
                capacity = "%s/%s/%s" % (
                    num(sessions.get("15-turn slice")),
                    num(sessions.get("25-turn interactive")),
                    num(sessions.get("50-turn marathon")))
                line = "  %s %s %s %s: $%s / %sM tok" % (
                    label, plan["name"], window_name,
                    num(window["remaining_pct"], "%.0f%%"),
                    num(window["remaining_usd"], "%.2f"),
                    num(window["token_headroom_m"], "%.1f"))
                if window_name == "5h":
                    line += " / ~%s steps" % num(window.get("remaining_requests"))
                out.append(line + " / %s sessions" % capacity)
    out.append("  Session order: 15-turn / 25-turn / 50-turn; steps are estimated requests.")

    if detailed:
        for label, sessions in (("MiniMax", minimax["sessions"]),
                                ("Kimi", benchmark["sessions"])):
            out.append("  %s session models (15-turn / 25-turn / 50-turn):" % label)
            for session in sessions:
                out.append("    %-22s ~%dk end ctx, $%.2f/session" % (
                    session["label"], session["end_context_tokens"] // 1000,
                    session["cost_usd"]))

    if replay.get("tokens_3d"):
        mode = ("modeled 30% MiniMax + 70% DeepSeek" if replay.get("hybrid_modeled")
                else "observed MiniMax day + DeepSeek overnight")
        out.append("  3d Replay/mo: %s" % mode)
        for key in ("go", "go_plus"):
            mini_replay = minimax_plans[key]["replay"]
            kimi_replay = kimi_plans[key]["replay"]
            out.append("    %s: %sx MiniMax / %sx Kimi / %sx Hybrid" % (
                minimax_plans[key]["name"],
                num(mini_replay["copies_per_month_100pct_minimax"], "%.2f"),
                num(kimi_replay["copies_per_month_100pct_kimi"], "%.2f"),
                num(mini_replay["copies_per_month_hybrid"], "%.2f")))
            out.append("      M tok/C$: %s MiniMax / %s Kimi / %s Hybrid" % (
                num(mini_replay["usable_m_tokens_per_cad_minimax"], "%.1f"),
                num(kimi_replay["usable_m_tokens_per_cad_kimi"], "%.1f"),
                num(mini_replay["usable_m_tokens_per_cad_hybrid"], "%.1f")))

    def render_guard(label, guard, primary=False):
        if not guard.get("spend_available", True):
            status = "rolling 24h spend unavailable"
            if guard["reasons"]:
                status += "; " + "; ".join(guard["reasons"])
                status += " %s %s" % (arrow, guard["advice"])
            else:
                status += "; 5h check only"
            prefix = "  PARTIAL" if plain else "  ⚠️"
            out.append(paint("%s %s guardrail: %s" % (prefix, label, status),
                             "yellow" if color and not plain else None))
            return
        if guard.get("triggered"):
            if detailed:
                advice = guard["advice"]
            elif primary:
                advice = "use ocf -> ocd"
            else:
                advice = "use ocf -> ocd -> oc"
            prefix = "  WARNING" if plain else "  ⚠️"
            out.append(paint("%s %s guardrail: %s %s %s" % (
                prefix, label, "; ".join(guard["reasons"]), arrow, advice),
                "red" if color and not plain else None))
        elif detailed or primary:
            prefix = "  OK" if plain else "  ✅"
            out.append("%s %s guardrail: %s" % (prefix, label, guard["advice"]))

    render_guard("MiniMax", benchmark["minimax_guardrail"], primary=True)
    if detailed:
        render_guard("Kimi", benchmark["guardrail"])
        for label, guard in (("MiniMax", benchmark["minimax_guardrail"]),
                             ("Kimi", benchmark["guardrail"])):
            thresholds = guard["thresholds"]["rolling_24h_usd"]
            out.append("  %s thresholds: rolling 24h <= $%.2f/day Go / $%.2f/day Go Plus; 5h remaining >= 25%%" % (
                label, thresholds["go"], thresholds["go_plus"]))
            if guard.get("daily_burn_pct") is not None:
                out.append("    informational cycle burn: %.2f%%/day ($%.2f/day Go, $%.2f/day Go Plus); not a throttle trigger" % (
                    guard["daily_burn_pct"], guard.get("daily_burn_usd_go") or 0.0,
                    guard.get("daily_burn_usd_go_plus") or 0.0))
            commands = ("ocf", "ocd") if label == "MiniMax" else ("ocf", "ocd", "oc")
            fallback = " -> ".join("%s (%s)" % (command, model)
                                   for command, model in zip(commands, guard["switch_to"]))
            out.append("    fallback order: %s" % fallback)
    wrapped = []
    for line in out:
        if len(line) <= 120:
            wrapped.append(line)
            continue
        indent = len(line) - len(line.lstrip())
        wrapped.extend(textwrap.wrap(
            line, width=120, initial_indent="", subsequent_indent=" " * (indent + 4),
            break_long_words=False, break_on_hyphens=False))
    return wrapped
