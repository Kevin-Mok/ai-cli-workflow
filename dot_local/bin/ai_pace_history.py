"""Git-friendly, privacy-scrubbed ai-pace usage history JSON exporter.

Reads historical OpenCode session rows (read-only), adds the current live
quota snapshot to today's bucket, dedupes free-pool limit events, and writes a
deterministic JSON ledger. No prompts, file paths, repo names, session titles,
workspace IDs, or API keys are ever copied into the output.
"""

import json
import os
import re
import sqlite3
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import ai_pace_benchmark as benchmark

TORONTO = ZoneInfo("America/Toronto")
SCHEMA_VERSION = 1
FREE_MODEL_ID = "deepseek-v4.1-flash-free"
FREE_MODEL = "opencode/deepseek-v4.1-flash-free"
FREE_SUCCESS_FINISHES = ("stop", "tool-calls", "length")
MODEL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")
PRIVACY_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_-]{8,}"),
    re.compile(r"wrk_[A-Za-z0-9]"),
    re.compile(r"org_[A-Za-z0-9]{6,}"),
    re.compile(r"/home/"),
    re.compile(r"/tmp/"),
    re.compile(r"/Users/"),
    re.compile(r"[A-Za-z]:\\\\"),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{8,}"),
)

# USD per 1M tokens. Go DeepSeek uses reviewed allowance rates; other Go
# models use OpenCode catalog list rates. Non-Go lanes consume no Go allowance.
ZERO_RATES = {"input": 0.0, "cache_read": 0.0, "output": 0.0, "cache_write": 0.0}
GO_MODEL_RATES = {
    benchmark.GO_FLASH: benchmark.DEEPSEEK_FLASH_RATES,
    benchmark.KIMI_MODEL: benchmark.KIMI_RATES,
    benchmark.MINIMAX_M4: benchmark.MINIMAX_RATES,
    "opencode-go/glm-5.3": {"input": 0.56, "cache_read": 0.104,
                            "output": 1.76, "cache_write": 0.56},
    "opencode-go/glm-5.3-flash": {"input": 0.15, "cache_read": 0.03,
                                  "output": 0.50, "cache_write": 0.15},
    "opencode-go/gemini-4-argon": {"input": 4.0, "cache_read": 0.2,
                                   "output": 20.0, "cache_write": 4.0},
}
QUOTA_FIELDS = (
    "go_5h_pct", "go_7d_pct", "go_30d_pct", "claude_5h_pct",
    "claude_7d_pct", "zai_7d_pct", "codex_30d_pct",
)
QUOTA_WINDOWS = {
    "go_5h_pct": ("opencode-go", ("rolling", "five_hour")),
    "go_7d_pct": ("opencode-go", ("weekly", "seven_day")),
    "go_30d_pct": ("opencode-go", ("monthly", "thirty_day")),
    "claude_5h_pct": ("claude", ("five_hour",)),
    "claude_7d_pct": ("claude", ("seven_day",)),
    "zai_7d_pct": ("zai", ("weekly", "seven_day")),
    "codex_30d_pct": ("codex", ("weekly", "window:720h", "monthly",
                                "thirty_day", "seven_day")),
}


def _iso_ts(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat()


def _local_date(ts):
    return datetime.fromtimestamp(ts, TORONTO).strftime("%Y-%m-%d")


def _tokens(obj):
    tok = obj.get("tokens") if isinstance(obj.get("tokens"), dict) else {}
    cache = tok.get("cache") if isinstance(tok.get("cache"), dict) else {}
    return {
        "input": int(tok.get("input") or 0),
        "cache_read": int(cache.get("read") or 0),
        "cache_write": int(cache.get("write") or 0),
        "output": int(tok.get("output") or 0),
        "reasoning": int(tok.get("reasoning") or 0),
    }


def _is_free_limit_error(err):
    if not isinstance(err, dict):
        return False
    msg = str(err.get("message") or "").lower()
    resp = err.get("response") if isinstance(err.get("response"), dict) else {}
    body = str(resp.get("body") or "").lower()
    return "free usage limit" in msg or "freelimit" in body or "freeusagelimit" in body


def _model_key(obj):
    model = obj.get("model") if isinstance(obj.get("model"), dict) else {}
    provider = str(model.get("providerID") or "")
    mid = str(model.get("id") or "")
    key = "%s/%s" % (provider, mid)
    return key if MODEL_ID_RE.match(key) else None


def _est_cost(model, toks):
    rates = GO_MODEL_RATES.get(model, ZERO_RATES)
    return round(benchmark.token_cost(toks, rates), 6)


def _empty_quota_eod():
    return {field: None for field in QUOTA_FIELDS}


def quota_snapshot(quota):
    """Extract end-of-day quota percentages from a quota-axi payload."""
    snapshot = _empty_quota_eod()
    if not isinstance(quota, dict):
        return snapshot
    providers = {p.get("provider"): p for p in quota.get("providers", [])
                 if isinstance(p, dict)}
    for field, (provider, window_ids) in QUOTA_WINDOWS.items():
        prov = providers.get(provider) or {}
        windows = prov.get("windows") or []
        for wid in window_ids:
            win = next((w for w in windows if isinstance(w, dict)
                        and w.get("id") == wid), None)
            if win and isinstance(win.get("percentRemaining"), (int, float)):
                snapshot[field] = float(win["percentRemaining"])
                break
    return snapshot


def _cooldown_intervals(events, free_success_ts):
    intervals = []
    for event in events:
        try:
            start = datetime.fromisoformat(
                event["timestamp_utc"].replace("Z", "+00:00")).timestamp()
            retry_s = float(event["retry_after_ms"]) / 1000.0
        except (KeyError, TypeError, ValueError):
            continue
        end = start + retry_s
        for success_ts in free_success_ts:
            if start < success_ts < end:
                end = success_ts
                break
        if end > start:
            intervals.append((start, end))
    intervals.sort()
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _fallback_minutes_for_day(day, intervals):
    total = 0.0
    for start, end in intervals:
        day_start = datetime.strptime(day, "%Y-%m-%d").replace(
            tzinfo=TORONTO).timestamp()
        day_end = datetime.strptime(day, "%Y-%m-%d").replace(
            hour=23, minute=59, second=59, microsecond=999999,
            tzinfo=TORONTO).timestamp() + 1.0
        overlap = max(0.0, min(end, day_end) - max(start, day_start))
        total += overlap
    return round(total / 60.0, 2)


def _existing_events(existing):
    out = []
    if not isinstance(existing, dict):
        return out
    for event in existing.get("free_limit_events") or []:
        if not isinstance(event, dict):
            continue
        ts = event.get("timestamp_utc")
        retry = event.get("retry_after_ms")
        if not isinstance(ts, str) or not isinstance(retry, (int, float)):
            continue
        out.append({
            "timestamp_utc": ts,
            "retry_after_ms": int(retry),
            "free_steps_before_hit": int(event.get("free_steps_before_hit") or 0),
            "free_tokens_before_hit": int(event.get("free_tokens_before_hit") or 0),
        })
    return out


def _privacy_check(data):
    text = json.dumps(data, sort_keys=True)
    for pattern in PRIVACY_PATTERNS:
        if pattern.search(text):
            raise ValueError("usage history privacy check failed: %s" %
                             pattern.pattern)


def _without_timestamp(data):
    clone = json.loads(json.dumps(data))
    if isinstance(clone.get("meta"), dict):
        clone["meta"].pop("last_updated_utc", None)
    return clone


def load_go_flash_spend(now, db_path=None):
    """Read actual paid opencode-go DeepSeek Flash (1214) spend events."""
    db_path = db_path or os.environ.get(
        "AI_PACE_OPENCODE_DB",
        os.path.join(os.path.expanduser("~"), ".local", "share", "opencode",
                     "opencode.db"))
    result = {"available": False, "events": [], "error": None}
    if not db_path or not os.path.isfile(db_path):
        result["error"] = "opencode.db not found"
        return result
    since_ms = int((now - 32 * 86400) * 1000)
    db = None
    try:
        db = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5)
        rows = db.execute(
            "select time_created, data from session_message "
            "where time_created > ? and data like ? order by time_created",
            (since_ms, "%deepseek-v4.1-flash%"))
        for created_ms, raw in rows:
            try:
                obj = json.loads(raw)
                if not isinstance(obj, dict):
                    continue
                if _model_key(obj) != benchmark.GO_FLASH:
                    continue
                tok_obj = obj.get("tokens")
                if not isinstance(tok_obj, dict):
                    continue
                ts = int(created_ms or 0) / 1000.0
                cost = benchmark.token_cost(
                    _tokens(obj), benchmark.DEEPSEEK_FLASH_RATES)
            except (TypeError, ValueError):
                continue
            if cost > 0:
                result["events"].append((ts, cost))
        result["available"] = True
    except Exception as exc:  # noqa: BLE001 - dashboard degrades gracefully
        result["error"] = str(exc)
    finally:
        if db is not None:
            db.close()
    return result


def load_opendesign_spend(now, db_path=None):
    """Read local opendesign/* spend events from OpenCode SQLite logs."""
    db_path = db_path or os.environ.get(
        "AI_PACE_OPENCODE_DB",
        os.path.join(os.path.expanduser("~"), ".local", "share", "opencode",
                     "opencode.db"))
    result = {"available": False, "events": [], "spend_7d": 0.0,
              "spend_7d_usd": 0.0, "error": None}
    if not db_path or not os.path.isfile(db_path):
        result["error"] = "opencode.db not found"
        return result
    since_ms = int((now - 7 * 86400.0) * 1000)
    db = None
    try:
        db = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5)
        rows = db.execute(
            "select time_created, data from session_message "
            "where time_created > ? and data like ? order by time_created",
            (since_ms, "%opendesign%"))
        spend = 0.0
        for created_ms, raw in rows:
            try:
                obj = json.loads(raw)
                if not isinstance(obj, dict):
                    continue
                model = _model_key(obj)
                if not model or not model.startswith("opendesign/"):
                    continue
                tok_obj = obj.get("tokens")
                cost = 0.0
                try:
                    cost = float(obj.get("cost") or 0)
                except (TypeError, ValueError):
                    cost = 0.0
                if cost <= 0 and isinstance(tok_obj, dict):
                    cost = benchmark.token_cost(
                        _tokens(obj), benchmark.DEEPSEEK_FLASH_RATES)
                ts = int(created_ms or 0) / 1000.0
            except (TypeError, ValueError):
                continue
            if cost > 0:
                result["events"].append((ts, cost))
                spend += cost
        result["spend_7d"] = round(spend, 6)
        result["spend_7d_usd"] = result["spend_7d"]
        result["available"] = True
    except Exception as exc:  # noqa: BLE001 - dashboard degrades gracefully
        result["error"] = str(exc)
    finally:
        if db is not None:
            db.close()
    return result


def build_usage_history(now, db_path=None, quota=None, existing=None):
    """Build deterministic usage history data from SQLite + live quota state."""
    db_path = db_path or os.environ.get(
        "AI_PACE_OPENCODE_DB",
        os.path.join(os.path.expanduser("~"), ".local", "share", "opencode",
                     "opencode.db"))
    today = _local_date(now)
    models = defaultdict(lambda: defaultdict(lambda: {
        "steps": 0, "uncached_in": 0, "cached_in": 0,
        "out": 0, "est_allowance_usd": 0.0,
    }))
    free_pool = defaultdict(lambda: {
        "steps": 0, "tokens": 0, "exhaustion_hits": 0, "fallback_minutes": 0.0,
    })
    day_steps = defaultdict(int)
    day_tokens = defaultdict(int)
    free_success_ts = []
    scanned_events = []
    scanned_keys = set()

    if db_path and os.path.isfile(db_path):
        db = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5)
        try:
            rows = db.execute(
                "select time_created, data from session_message "
                "order by time_created")
            for created_ms, raw in rows:
                try:
                    obj = json.loads(raw)
                except (TypeError, ValueError):
                    continue
                if not isinstance(obj, dict):
                    continue
                try:
                    created_ms = int(created_ms or 0)
                except (TypeError, ValueError):
                    continue
                ts = created_ms / 1000.0
                day = _local_date(ts)
                model = _model_key(obj)
                tok_obj = obj.get("tokens")
                if model and isinstance(tok_obj, dict):
                    toks = _tokens(obj)
                    bucket = models[day][model]
                    bucket["steps"] += 1
                    bucket["uncached_in"] += toks["input"] + toks["cache_write"]
                    bucket["cached_in"] += toks["cache_read"]
                    bucket["out"] += toks["output"] + toks["reasoning"]
                    bucket["est_allowance_usd"] = round(
                        bucket["est_allowance_usd"] + _est_cost(model, toks), 6)
                    if model == FREE_MODEL and obj.get("finish") in FREE_SUCCESS_FINISHES:
                        tokens_total = sum(toks.values())
                        free_pool[day]["steps"] += 1
                        free_pool[day]["tokens"] += tokens_total
                        day_steps[day] += 1
                        day_tokens[day] += tokens_total
                        free_success_ts.append(ts)
                err = obj.get("error")
                if model and _is_free_limit_error(err):
                    retry = err.get("retryAfterMs")
                    if not isinstance(retry, (int, float)) or retry <= 0:
                        retry = 86400 * 1000
                    retry = int(retry)
                    stamp = _iso_ts(ts)
                    key = (stamp, retry)
                    if key in scanned_keys:
                        continue
                    scanned_keys.add(key)
                    scanned_events.append((day, {
                        "timestamp_utc": stamp,
                        "retry_after_ms": retry,
                        "free_steps_before_hit": day_steps[day],
                        "free_tokens_before_hit": day_tokens[day],
                    }))
        finally:
            db.close()

    # Merge existing events first so reruns are stable even if the DB is pruned.
    events = _existing_events(existing)
    seen = {(e["timestamp_utc"], e["retry_after_ms"]) for e in events}
    for _day, event in scanned_events:
        key = (event["timestamp_utc"], event["retry_after_ms"])
        if key not in seen:
            seen.add(key)
            events.append(event)
    events.sort(key=lambda e: (e["timestamp_utc"], e["retry_after_ms"]))

    # Ensure every event day exists and recompute exhaustion hits from merged events.
    for event in events:
        try:
            ts = datetime.fromisoformat(
                event["timestamp_utc"].replace("Z", "+00:00")).timestamp()
        except (TypeError, ValueError):
            continue
        day = _local_date(ts)
        free_pool[day]  # touch
    for day in list(free_pool):
        free_pool[day]["exhaustion_hits"] = 0
    for event in events:
        try:
            ts = datetime.fromisoformat(
                event["timestamp_utc"].replace("Z", "+00:00")).timestamp()
        except (TypeError, ValueError):
            continue
        free_pool[_local_date(ts)]["exhaustion_hits"] += 1

    intervals = _cooldown_intervals(events, free_success_ts)
    all_days = sorted(set(models) | set(free_pool) | set(
        (existing or {}).get("daily", {}) if isinstance(existing, dict) else ()))
    snapshot = quota_snapshot(quota)
    empty_quota = _empty_quota_eod()
    existing_daily = (existing or {}).get("daily", {}) if isinstance(existing, dict) else {}
    daily = {}
    for day in all_days:
        pool = free_pool.get(day) or {
            "steps": 0, "tokens": 0, "exhaustion_hits": 0, "fallback_minutes": 0.0}
        if day != today:
            pool = dict(pool)
            pool["fallback_minutes"] = _fallback_minutes_for_day(day, intervals)
        else:
            pool = dict(pool)
            pool["fallback_minutes"] = _fallback_minutes_for_day(day, intervals)
        quota_eod = dict(snapshot) if day == today else dict(empty_quota)
        if day != today:
            old = existing_daily.get(day) if isinstance(existing_daily, dict) else None
            old_q = old.get("quota_eod") if isinstance(old, dict) else None
            if isinstance(old_q, dict):
                for field in QUOTA_FIELDS:
                    if isinstance(old_q.get(field), (int, float)):
                        quota_eod[field] = float(old_q[field])
        daily[day] = {
            "by_model": {model: dict(vals) for model, vals in sorted(
                models.get(day, {}).items())},
            "free_pool": pool,
            "quota_eod": quota_eod,
        }

    data = {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "last_updated_utc": _iso_ts(now),
            "earliest_date": all_days[0] if all_days else None,
            "latest_date": all_days[-1] if all_days else None,
            "total_days_recorded": len(all_days),
            "currency_note": ("USD allowance estimates: uncached_in includes "
                              "input+cache_write, cached_in is cache_read, out "
                              "includes output+reasoning; free/non-Go models are $0."),
        },
        "daily": daily,
        "free_limit_events": events,
    }
    if existing is not None and _without_timestamp(existing) == _without_timestamp(data):
        if isinstance(existing.get("meta"), dict) and existing["meta"].get("last_updated_utc"):
            data["meta"]["last_updated_utc"] = existing["meta"]["last_updated_utc"]
    _privacy_check(data)
    return data


def _read_existing(path):
    try:
        with open(path) as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return None


def export_usage_history(path, now, db_path=None, quota=None, existing=None):
    """Write deterministic usage history JSON; skip rewrite when unchanged."""
    if existing is None:
        existing = _read_existing(path)
    data = build_usage_history(now, db_path=db_path, quota=quota, existing=existing)
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    try:
        with open(path) as fh:
            if fh.read() == text:
                print("ai-pace: usage-history unchanged at %s (%d days)" % (
                    path, data["meta"]["total_days_recorded"]))
                return 0
    except OSError:
        pass
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    tmp = "%s.tmp.%d" % (path, os.getpid())
    try:
        with open(tmp, "w") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("ai-pace: usage-history wrote %s (%d days)" % (
        path, data["meta"]["total_days_recorded"]))
    return 0


def load_quota_payload():
    """Fetch live quota-axi JSON; fall back to cached routing state if any."""
    try:
        proc = subprocess.run(["quota-axi", "--json"], capture_output=True,
                              text=True, timeout=60)
        if proc.returncode == 0 and proc.stdout.strip():
            data = json.loads(proc.stdout)
            if isinstance(data, dict) and isinstance(data.get("providers"), list):
                return data
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    state_dir = os.environ.get("AI_PACE_STATE") or os.path.join(
        os.path.expanduser("~"), ".cache", "ai-pace")
    try:
        with open(os.path.join(state_dir, "routing-state.json")) as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("providers"), list):
            return data
    except (OSError, ValueError):
        pass
    return None
