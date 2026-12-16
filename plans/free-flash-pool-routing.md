# Free Flash pool routing: free first, paid Go on exhaustion, auto-continue

Executor: OpenCode DeepSeek V4.1 Flash 1214 (`low`). All design choices are
made here. Paste the code as written. Run the gate after each slice. Stop and
report after 3 failed attempts at one gate. Do not redesign.

## Purpose and observable outcome

Use the free `opencode/deepseek-v4.1-flash-free` pool whenever it is open.
Use paid `opencode-go/deepseek-v4.1-flash` only while the free pool is
exhausted. Observable results:

1. Running `opencode` (any fish launch) first runs `ai-pace --route-opencode`.
   That points the live config `model`, `small_model`, `agents.general.model`
   and `agents.explore.model` at free Flash, or at paid Go while the free pool
   is exhausted. When a value changes, it hot-reloads the background service
   (`POST /api/location/reload`). Running sessions keep running.
2. The 5-min `ai-pace-sync.timer` does the same route, so config and
   subagents follow the pool within 5 minutes even with no new launch.
3. When free Flash hits its limit inside a running top-level session, the
   OpenCode plugin `free-flash-failover.js` switches that session to paid Go
   Flash, sends a "continue" prompt, then runs `ai-pace --route-opencode`.
4. `ai-pace` shows an `OpenCode Free` row first in the Quota table:
   `Use first` while open, `Exhausted` with reset countdown when empty, with
   24h free tokens and limit hits. The Go row's Best-for shows
   `Paid fallback` while free is open. Context and details show
   the pool state.
5. Paid Go exhaustion never disables free. Output never shows workspace IDs
   (`org_...`), tokens or message bodies.

## Context, files, scope

Verified facts (2026-12-15, OpenCode v2.5.1):

- Free-limit signal lives only in `~/.local/share/opencode/opencode.db` table
  `session_message` (columns include `type`, `time_created`, `data` JSON).
  On a hit OpenCode writes an `assistant` row (`finish: "error"`, `model.id:
  "deepseek-v4.1-flash-free"`) and an `idle` row (`outcome: "failed"`). Both
  carry `error = {type: "provider.quota", message: "Free usage limit
  reached. ... org_<id> ...", response.body: "...FreeLimitGoActiveError...",
  retryAfterMs}`. Live `retryAfterMs` is about 69 min (rolling window).
- `compaction` and `user` rows quote the same text without an `error` key.
  The current `limit 10` scan can miss the real error behind them.
- Successful free turns are `finish` in `stop`, `tool-calls` (most common) or
  `length`. Current code only matches the substring `"finish":"stop"`.
- `OPENCODE_DB` is read at import, so tests that patch env after import read
  the live DB. This causes 2 of the 4 baseline failures.
- The TUI attaches to a background service (`opencode service status`). The
  service reads config at start. `POST /api/location/reload` rebuilds it and
  keeps running sessions. Pending permission prompts are cancelled.
- `GET /api/config` shows `small_model` mapped to agent `title`; the file
  format with `agents.general/explore.model` works.
- Session API: `GET /api/session/{id}` gives `Session.Info` with `parentID`
  and `model`. `GET /api/session/{id}/message` gives `{data: [...], cursor}`;
  items have `type`, `time.created`, `outcome`, `error`.
  `POST /api/session/{id}/model` body `{"model": {"providerID", "id",
  "variant"}}`. `POST /api/session/{id}/prompt` body `{"text": "..."}`.
  The `session.idle` event carries only `data.sessionID`.
- Server plugins are loose `.js` files in `~/.config/opencode/plugins/`
  (pattern: `dot_config/opencode/plugins/fm-done-speak.js`).
- The systemd timer PATH lacks `~/.opencode/bin`, so code must fall back to
  `~/.opencode/bin/opencode`.

Files (only these):

| Slice | Files |
|---|---|
| 1 | `dot_local/bin/executable_ai-pace`, `tests/test_ai_pace_lanes.py` |
| 2 | same two |
| 3 | same two |
| 4 | `dot_config/fish/functions/opencode.fish` (new), `dot_config/opencode/plugins/free-flash-failover.js` (new), `tests/test_free_flash_failover.py` (new) |
| 5 | `README.md`, `docs/smoke-tests.md`, `dot_local/bin/executable_fm-model-router` (comment), `plans/free-flash-daily-driver-guard.md`, this plan, `.harness/free-flash-daily-driver-guard/progress.md` |

Protected dirty state: `scripts/privacy_gate*`, `scripts/executable_audit-public-history`,
`tests/test_pre_commit_privacy_gate.py`, statusline, prompts, postmortems,
the deletion of `dot_config/opencode/opencode.json`, and the untracked
`dot_config/opencode/private_opencode.json`. Do not touch, stage, revert or
reformat them.

Non-goals: no official free-quota API (none exists); no mid-session switch for
subagent child sessions (the parent continues and new subagents use the
routed config); no commit or push until Kevin says so.

## Decisions (settled; do not revisit)

- Catalog guard cache (6h) covers only the zero-cost check. Quota is re-read
  from the DB on every call. After the retry window `source` is `"cache"`,
  not `"live"`.
- Route writes the live config only. The repo source
  `dot_config/opencode/private_opencode.json` keeps the free default.
  `refresh-config` may reset live to free; the next route fixes it.
- `auto_sync_if_due` no longer touches the 4 route knobs (no hysteresis, no
  repo-source writes for them). It still handles the two effort knobs.
- Reload only when a route value changed (about twice a day).
- Plugin acts only on top-level sessions whose model is free Flash. It acts at
  most once per failed `idle` id and once per session per 10 min.
- `ai-pace --route-opencode` always exits 0. A route error never blocks launch.

## Slice runner

From `/home/kevin/linux-config`, one fresh process per slice:

```bash
opencode run -m opencode/deepseek-v4.1-flash-free --variant low "Repo /home/kevin/linux-config. Read plans/free-flash-pool-routing.md and do ONLY Slice N exactly as written: paste the code, run its gate, report the gate output. Edit only the files that slice lists. Do not stage, commit, revert or reformat anything else. Never print OpenCode DB message bodies."
```

If free Flash is exhausted, use `-m opencode-go/deepseek-v4.1-flash`.

## Checklist

- [x] Baseline: `python3 -m unittest tests.test_ai_pace_lanes` = 40 tests, 4 failures.
- [x] Slice 1: DB detector fix + free pool usage + tests.
- [x] Slice 2: free pool lane in state, render, details, context + tests.
- [x] Slice 3: `route_opencode`, `--route-opencode`, timer route, auto-sync skip + tests.
- [x] Slice 4: fish `opencode` wrapper, failover plugin, plugin tests.
- [x] Slice 5: docs, plans, progress, `refresh-config`, live checks.

---

## Slice 1: detector (files: `dot_local/bin/executable_ai-pace`, `tests/test_ai_pace_lanes.py`)

### 1a. Tests first (RED)

In `tests/test_ai_pace_lanes.py`, class `AiPaceMiniMaxBenchmarkTest`:

Replace `setUp` with:

```python
    def setUp(self):
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, timezone.utc)
        # Never read the live OpenCode DB: default to a missing temp path.
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ, {"AI_PACE_OPENCODE_DB": str(Path(db_tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)
```

Replace the `free_success` helper with:

```python
    def free_success(self, created_ms, finish="stop", tokens=0):
        return json.dumps({
            "time": {"created": created_ms},
            "model": {"id": "deepseek-v4.1-flash-free", "providerID": "opencode"},
            "finish": finish,
            "tokens": {"input": tokens, "output": 0, "reasoning": 0,
                       "cache": {"read": 0, "write": 0}},
        })

    def quoted_text_row(self, created_ms):
        return json.dumps({
            "time": {"created": created_ms}, "reason": "auto",
            "summary": "Earlier: Free usage limit reached. FreeLimitGoActiveError",
        })

    def guard_with_db(self, mod, rows, now=None):
        db_path = self.make_free_db(rows)
        with tempfile.TemporaryDirectory() as tmp:
            return mod["free_flash_guard"](
                now or self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
```

In `test_free_quota_exhaustion_falls_back_to_paid_go_until_retry`, replace the
last two lines (`self.assertTrue(after["enabled"])` and
`self.assertEqual(after["source"], "live")`) with:

```python
            self.assertTrue(after["enabled"])
            # Catalog comes from the 6h cache; quota is re-read fresh every call.
            self.assertEqual(after["source"], "cache")
            self.assertFalse(after["quota"]["exhausted"])
            self.assertIn("retry window elapsed", after["quota"]["reason"])
```

Add these tests after `test_free_quota_clears_after_later_successful_free_message`:

```python
    def test_free_quota_ignores_quoted_text_rows(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        rows = [(now_ms - 600_000, self.free_limit_error(now_ms - 600_000, 3600_000))]
        rows += [(now_ms - 500_000 + i, self.quoted_text_row(now_ms - 500_000 + i))
                 for i in range(15)]
        status = self.guard_with_db(mod, rows)
        self.assertFalse(status["enabled"])
        self.assertEqual(status["source"], "quota")

    def test_free_quota_cleared_by_tool_calls_finish(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        status = self.guard_with_db(mod, [
            (now_ms - 7200_000, self.free_limit_error(now_ms - 7200_000, 86400_000)),
            (now_ms - 60_000, self.free_success(now_ms - 60_000, finish="tool-calls")),
        ])
        self.assertTrue(status["enabled"])
        self.assertIn("later successful", status["quota"]["reason"])

    def test_paid_go_quota_error_does_not_disable_free(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        go_error = json.dumps({
            "model": {"id": "deepseek-v4.1-flash", "providerID": "opencode-go"},
            "finish": "error",
            "error": {"type": "provider.quota",
                      "message": "Go usage limit reached for this window",
                      "status": 429,
                      "response": {"body": json.dumps({"error": {"type": "GoUsageLimitError"}})},
                      "retryAfterMs": 3600_000},
        })
        status = self.guard_with_db(mod, [(now_ms - 60_000, go_error)])
        self.assertTrue(status["enabled"])

    def test_free_quota_reason_hides_workspace_id(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        row = json.loads(self.free_limit_error(now_ms - 1000, 3600_000))
        row["error"]["message"] += " Details: https://opencode.ai/console/org_TESTWORKSPACE123/go"
        status = self.guard_with_db(mod, [(now_ms - 1000, json.dumps(row))])
        self.assertFalse(status["enabled"])
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        outputs = [json.dumps(status), mod["context_block"](state),
                   mod["render"](state, plain=True, details=True)]
        for text in outputs:
            self.assertNotIn("org_TESTWORKSPACE123", text)

    def test_free_pool_usage_counts_last_24h(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        db_path = self.make_free_db([
            (now_ms - 25 * 3600_000, self.free_success(now_ms - 25 * 3600_000, tokens=9999)),
            (now_ms - 7200_000, self.free_success(now_ms - 7200_000, tokens=500)),
            (now_ms - 3600_000, self.free_success(now_ms - 3600_000, "tool-calls", 1000)),
            (now_ms - 1800_000, self.free_limit_error(now_ms - 1800_000, 3600_000)),
        ])
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertTrue(quota["exhausted"])
        self.assertEqual(quota["steps_24h"], 2)
        self.assertEqual(quota["tokens_24h"], 1500)
        self.assertEqual(quota["hits_24h"], 1)
        self.assertIn("last_hit_iso", quota)
```

Gate 1a: `python3 -m unittest tests.test_ai_pace_lanes 2>&1 | tail -15`.
Expected RED: `test_free_quota_ignores_quoted_text_rows`,
`test_free_quota_cleared_by_tool_calls_finish`,
`test_free_quota_clears_after_later_successful_free_message` and
`test_free_pool_usage_counts_last_24h` fail. The two old leakage tests now pass.

### 1b. Implementation (GREEN)

In `dot_local/bin/executable_ai-pace`, after the line
`FREE_FLASH_CACHE = os.path.join(STATE_DIR, "free-flash.json")` add:

```python
ROUTE_KNOBS = ("model", "small_model", "general_model", "explore_model")
FREE_SUCCESS_FINISHES = ("stop", "tool-calls", "length")
```

Replace the whole `def detect_free_quota(now, db_path=None):` function
(from `def detect_free_quota` through its final `return {"exhausted": True, ...}`)
with:

```python
def _opencode_db_path(db_path=None):
    # Read env at call time so tests and callers can redirect after import.
    return db_path or os.environ.get("AI_PACE_OPENCODE_DB") or OPENCODE_DB


def _is_free_limit_error(err):
    if not isinstance(err, dict):
        return False
    msg = str(err.get("message") or "").lower()
    resp = err.get("response") if isinstance(err.get("response"), dict) else {}
    body = str(resp.get("body") or "").lower()
    return "free usage limit" in msg or "freelimit" in body or "freeusagelimit" in body


def _row_tokens(obj):
    tok = obj.get("tokens") if isinstance(obj.get("tokens"), dict) else {}
    cache = tok.get("cache") if isinstance(tok.get("cache"), dict) else {}
    vals = (tok.get("input"), tok.get("output"), tok.get("reasoning"),
            cache.get("read"), cache.get("write"))
    return int(sum(v for v in vals if isinstance(v, (int, float))))


def detect_free_quota(now, db_path=None):
    """Detect free Flash pool exhaustion and 24h usage from OpenCode session rows.

    OpenCode stores provider.quota errors (assistant + idle rows) with the
    server retryAfterMs. Compaction/user rows quote the same text without an
    error object, so every match is parsed. A later successful free Flash step
    (finish stop/tool-calls/length) clears an earlier error. Free and paid Go
    quotas are independent. Reasons never include message bodies (they hold
    the workspace ID).
    """
    db_path = _opencode_db_path(db_path)
    usage = {"steps_24h": 0, "tokens_24h": 0, "hits_24h": 0}
    if not db_path or not os.path.isfile(db_path):
        return dict(usage, exhausted=False, checked=False,
                    reason="OpenCode session DB unavailable; assuming free quota available")
    import sqlite3
    since_ms = int((now - 86400) * 1000)
    latest_error = None  # (created_ms, retry_ms)
    last_success_ms = None
    try:
        db = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5)
        try:
            for created_ms, data in db.execute(
                    "select time_created, data from session_message "
                    "where lower(data) like '%free usage limit%' "
                    "or data like '%FreeLimit%' or data like '%FreeUsageLimit%' "
                    "order by time_created desc"):
                try:
                    obj = json.loads(data)
                except (TypeError, ValueError):
                    continue
                err = obj.get("error") if isinstance(obj, dict) else None
                if not _is_free_limit_error(err):
                    continue
                if latest_error is None:
                    retry_ms = err.get("retryAfterMs")
                    if not isinstance(retry_ms, (int, float)) or retry_ms <= 0:
                        retry_ms = 86400 * 1000
                    latest_error = (created_ms, retry_ms)
                if created_ms < since_ms:
                    break
                if isinstance(obj.get("model"), dict):  # count assistant rows, not idle twins
                    usage["hits_24h"] += 1
            scan_from = min(since_ms, latest_error[0]) if latest_error else since_ms
            for created_ms, data in db.execute(
                    "select time_created, data from session_message "
                    "where time_created > ? and data like ? order by time_created",
                    (scan_from, "%" + FREE_FLASH_MODEL_ID + "%")):
                try:
                    obj = json.loads(data)
                except (TypeError, ValueError):
                    continue
                model = obj.get("model") if isinstance(obj, dict) else None
                if not isinstance(model, dict) or model.get("id") != FREE_FLASH_MODEL_ID:
                    continue
                if obj.get("finish") not in FREE_SUCCESS_FINISHES:
                    continue
                last_success_ms = created_ms
                if created_ms > since_ms:
                    usage["steps_24h"] += 1
                    usage["tokens_24h"] += _row_tokens(obj)
        finally:
            db.close()
    except sqlite3.Error as exc:
        return dict(usage, exhausted=False, checked=False,
                    reason="OpenCode session DB unreadable (%s); assuming free quota available"
                    % exc.__class__.__name__)
    if latest_error is None:
        return dict(usage, exhausted=False, checked=True,
                    reason="no free Flash quota errors found")
    created_ms, retry_ms = latest_error
    usage["last_hit_iso"] = _iso_ts(created_ms / 1000.0)
    if last_success_ms is not None and last_success_ms > created_ms:
        return dict(usage, exhausted=False, checked=True,
                    reason="later successful free Flash message cleared earlier quota error")
    until = (created_ms + retry_ms) / 1000.0
    if now >= until:
        return dict(usage, exhausted=False, checked=True,
                    reason="free Flash quota retry window elapsed at %s" % _iso_ts(until))
    return dict(usage, exhausted=True, checked=True, until=until,
                until_iso=_iso_ts(until), retry_after_s=retry_ms / 1000.0,
                source="opencode-session-db",
                reason="free Flash quota exhausted until %s" % _iso_ts(until))
```

Gate 1b:

```bash
python3 -m unittest tests.test_ai_pace_lanes 2>&1 | tail -5   # expect OK
python3 -c "import ast;ast.parse(open('dot_local/bin/executable_ai-pace').read())"
```

---

## Slice 2: free pool lane (files: same two)

### 2a. Tests (RED)

Add to `AiPaceMiniMaxBenchmarkTest`:

```python
    def quota_table(self, mod, state):
        text = mod["render"](state, plain=True).split("# Quota & routing", 1)[1]
        return [line for line in text.split("\n\n", 1)[0].splitlines() if line.strip()]

    def test_free_pool_lane_renders_first_and_go_is_fallback(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        self.assertEqual(state["free_pool"]["status"], "FREE")
        rows = self.quota_table(mod, state)
        self.assertIn("OpenCode Free", rows[2])
        self.assertIn("Use first", rows[2])
        self.assertIn("Paid fallback", "\n".join(rows))
        self.assertIn("Free pool: open", mod["context_block"](state))

    def test_free_pool_lane_shows_exhausted_with_reset(self):
        mod = runpy.run_path(str(SCRIPT))
        status = {"enabled": False, "source": "quota",
                  "reason": "free Flash quota exhausted until 2026-12-14T18:00:00+00:00",
                  "quota": {"exhausted": True, "until": self.now + 3600,
                            "until_iso": "2026-12-14T18:00:00+00:00",
                            "steps_24h": 3, "tokens_24h": 45000, "hits_24h": 1}}
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        pool = state["free_pool"]
        self.assertEqual(pool["status"], "EXHAUSTED")
        self.assertEqual(pool["resets_in"], "1h 0m")
        table = "\n".join(self.quota_table(mod, state))
        self.assertIn("Exhausted", table)
        self.assertIn("1h 0m", table)
        self.assertIn("45k tok/24h", table)
        self.assertNotIn("fallback", table)
        self.assertIn("Free pool: empty", mod["context_block"](state))
        self.assertIn("OpenCode Free pool", mod["render"](state, plain=True, details=True))
        rendered = mod["render"](state, plain=True)
        self.assertIn("Free Flash pool empty, resets in 1h 0m", rendered)
        self.assertEqual([l for l in rendered.splitlines() if len(l) > 120], [])
```

Gate 2a: both new tests fail with `KeyError: 'free_pool'`.

### 2b. Implementation (GREEN)

1. Extend the status maps (they are near the top: `STATUS_TEXT`,
   `STATUS_GLYPH`, `STATUS_COLOR`). Add these keys to each dict literal:
   - `STATUS_TEXT`: `"FREE": "Use first", "EXHAUSTED": "Exhausted", "DISABLED": "Disabled"`
   - `STATUS_GLYPH`: `"FREE": "\U0001f193", "EXHAUSTED": "⛔", "DISABLED": "❔"`
   - `STATUS_COLOR`: `"FREE": "green", "EXHAUSTED": "red", "DISABLED": "yellow"`

2. Add this function right after `free_flash_limits_summary`:

```python
def _fmt_tokens_short(value):
    value = int(value or 0)
    if value >= 1000000:
        return "%.1fM" % (value / 1000000.0)
    if value >= 1000:
        return "%dk" % (value // 1000)
    return str(value)


def free_pool_summary(free_flash, now):
    """Free Flash pool state for the dashboard; independent of paid Go quota."""
    quota = free_flash.get("quota") or {}
    if quota.get("exhausted"):
        status = "EXHAUSTED"
    elif free_flash.get("enabled", True):
        status = "FREE"
    else:
        status = "DISABLED"
    until = quota.get("until")
    return {
        "status": status, "model": FREE_FLASH,
        "until_iso": quota.get("until_iso"),
        "resets_in": human_duration(until - now) if until else None,
        "steps_24h": quota.get("steps_24h", 0),
        "tokens_24h": quota.get("tokens_24h", 0),
        "hits_24h": quota.get("hits_24h", 0),
        "last_hit_iso": quota.get("last_hit_iso"),
        "reason": free_flash.get("reason"),
    }


def free_pool_line(pool):
    if pool["status"] == "FREE":
        head = "open"
    elif pool["status"] == "EXHAUSTED":
        head = "empty, resets in %s" % (pool["resets_in"] or "?")
    else:
        head = "disabled"
    return "%s (%s tok/24h, %d limit hits/24h)" % (
        head, _fmt_tokens_short(pool["tokens_24h"]), pool["hits_24h"])
```

3. In `build`, in the returned dict, after `"free_flash": free_flash,` add:

```python
        "free_pool": free_pool_summary(free_flash, now),
```

4. In `render`, in the `rows.append({` block of the lane loop, replace the line
   `"lane": lane, "best": BEST_FOR.get(lane["provider"], "\u2014"),` with:

```python
            "lane": lane, "best": ("Paid fallback" if lane["provider"] == "opencode-go"
                                   and state.get("free_pool", {}).get("status") == "FREE"
                                   else BEST_FOR.get(lane["provider"], "\u2014")),
```

   (Keep Use-now as the bare model: the table must stay within 120 columns.)

5. In `render`, directly before the line `usable = sorted([r for r in rows if not r["throttle"]],` add:

```python
    pool = state.get("free_pool")
    free_row = None
    if pool:
        is_free = pool["status"] == "FREE"
        free_row = {
            "lane": {"name": "OpenCode Free", "provider": "opencode-free"},
            "best": "$0 daily driver",
            "use": FREE_FLASH.split("/", 1)[1] if is_free else "—",
            "left": "open" if is_free else ("empty" if pool["status"] == "EXHAUSTED" else "off"),
            "left_min": 100 if is_free else 0,
            "resets": pool["resets_in"] or "—",
            "pace": "%s tok/24h" % _fmt_tokens_short(pool["tokens_24h"]),
            "pace_burn": None, "status": pool["status"], "throttle": False,
        }
```

   Then replace the line
   `all_rows = usable + ([None] + throttled if throttled else [])` with:

```python
    all_rows = ([free_row] if free_row else []) + usable + ([None] + throttled if throttled else [])
```

6. In `render`, inside `if details:`, directly after the line
   `out.append(paint("Details", "bold"))` add:

```python
        if pool:
            out.append("  OpenCode Free pool: %s%s" % (
                free_pool_line(pool),
                ("; last hit " + pool["last_hit_iso"]) if pool.get("last_hit_iso") else ""))
```

7. In `context_block`, directly after the line that starts with
   `"- Free quota first, then OpenCode Go quota:` add:

```python
        "- Free pool: %s; paid Go Flash is fallback only." % free_pool_line(
            state.get("free_pool") or free_pool_summary(state.get("free_flash", {}), state["generated_ts"])),
```

   (It sits inside the `lines = [...]` list; keep the trailing comma.)

8. In `render`, replace these two lines:

```python
    else:
        notices.append("Free Flash 1214 unavailable: %s" % ff.get("reason", "unavailable"))
```

   with (the long reason overflowed 120 columns):

```python
    elif state.get("free_pool", {}).get("status") == "EXHAUSTED":
        notices.append("Free Flash pool empty, resets in %s; using paid Go Flash" % (
            state["free_pool"]["resets_in"] or "?"))
    else:
        notices.append("Free Flash 1214 unavailable: %s" % ff.get("reason", "unavailable"))
```

Gate 2b: `python3 -m unittest tests.test_ai_pace_lanes 2>&1 | tail -5` -> OK.
Then `ai-pace --plain | sed -n '1,25p'` and confirm the `OpenCode Free` row
is first.

---

## Slice 3: routing (files: same two)

### 3a. Tests (RED)

Add a new class at the end of `tests/test_ai_pace_lanes.py`, before
`class FirstmateDaytimePoolTest` or after it (either works):

```python
class AiPaceRouteOpencodeTest(unittest.TestCase):
    FREE = "opencode/deepseek-v4.1-flash-free"
    GO = "opencode-go/deepseek-v4.1-flash"

    def setUp(self):
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.live = self.home / ".config/opencode/opencode.json"
        self.live.parent.mkdir(parents=True)
        self.live.write_text(json.dumps({
            "model": self.FREE, "small_model": self.FREE,
            "agents": {"general": {"model": self.FREE}, "explore": {"model": self.FREE}},
        }))
        patcher = unittest.mock.patch.dict(os.environ, {
            "HOME": str(self.home),
            "AI_PACE_OPENCODE_DB": str(self.home / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.mod = runpy.run_path(str(SCRIPT))

    def models(self):
        cfg = json.loads(self.live.read_text())
        return [cfg["model"], cfg["small_model"], cfg["agents"]["general"]["model"],
                cfg["agents"]["explore"]["model"]]

    def test_route_writes_live_only_and_reloads_on_change(self):
        proc = unittest.mock.Mock(returncode=0, stdout="", stderr="")
        exhausted = {"enabled": False, "reason": "free Flash quota exhausted until X"}
        with unittest.mock.patch.object(self.mod["subprocess"], "run", return_value=proc) as run, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            first = self.mod["route_opencode"](self.now, free_flash=exhausted)
            again = self.mod["route_opencode"](self.now, free_flash=exhausted)
            self.assertEqual(self.models(), [self.GO] * 4)
            back = self.mod["route_opencode"](self.now, free_flash={"enabled": True, "reason": "ok"})
        self.assertEqual(self.models(), [self.FREE] * 4)
        self.assertEqual((first["changed"], first["reloaded"]), (True, True))
        self.assertEqual((again["changed"], again["reloaded"]), (False, False))
        self.assertEqual((back["changed"], back["model"]), (True, self.FREE))
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args[0][0][-3:], ["api", "POST", "/api/location/reload"])
        self.assertIn("OpenCode -> %s" % self.GO, err.getvalue())

    def test_route_flag_exits_zero_even_on_error(self):
        def boom(*args, **kwargs):
            raise RuntimeError("probe exploded")
        with unittest.mock.patch.dict(self.mod["main"].__globals__, {"route_opencode": boom}), \
                unittest.mock.patch.object(self.mod["sys"], "argv", ["ai-pace", "--route-opencode"]), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertIn("route failed", err.getvalue())

    def test_auto_sync_leaves_route_knobs_to_router(self):
        state = self.mod["build"](self.now, datetime.fromtimestamp(self.now, timezone.utc),
                                  quota_with_cursor(),
                                  free_flash={"enabled": False, "reason": "exhausted"})
        for step in range(4):
            self.mod["auto_sync_if_due"](state, self.now + step * 1000)
        self.assertEqual(self.models(), [self.FREE] * 4)
```

Gate 3a: the 3 new tests fail (`KeyError: 'route_opencode'`, argparse
error exit 2, and auto-sync writing GO).

### 3b. Implementation (GREEN)

1. After `OPENCODE_SRC = ...` near the top add:

```python
OPENCODE_BIN = shutil.which("opencode") or os.path.join(HOME, ".opencode", "bin", "opencode")
```

2. Replace the body start of `desired_opencode_knobs` so it reuses the route:

```python
def route_knobs(free_flash):
    model = FREE_FLASH if (free_flash or {}).get("enabled", True) else GO_FLASH
    return {knob: model for knob in ROUTE_KNOBS}


def desired_opencode_knobs(state):
    # Free Flash while its pool is open; paid Go Flash is the automatic
    # fallback. MiniMax/Kimi stay manual.
    knobs = route_knobs(state.get("free_flash", {}))
    effort = "low"
    for lane in state["lanes"]:
        if lane["provider"] == "zai" and lane["status"] == "SURPLUS":
            effort = "high"
    knobs.update({"reasoningEffort": effort, "flashReasoningEffort": "low"})
    return knobs
```

3. Change the `apply_opencode_knobs` signature and its loop header:

```python
def apply_opencode_knobs(state, knobs, commit=False, reason="apply", batch=None, paths=None):
    applied = []
    for path in (paths or (OPENCODE_LIVE, OPENCODE_SRC)):
```

4. In `auto_sync_if_due`, at the top of the loop
   `for knob, value in desired.items():` insert as the first lines:

```python
        if knob in ROUTE_KNOBS:  # route_opencode owns these: immediate, live-only
            auto["pending"].pop(knob, None)
            continue
```

5. Add these functions directly after `auto_sync_if_due`:

```python
def reload_opencode_service():
    """Hot-reload the background OpenCode service; running sessions keep going."""
    try:
        proc = subprocess.run([OPENCODE_BIN, "api", "POST", "/api/location/reload"],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0


def route_opencode(now, free_flash=None, reload=True):
    """Point live OpenCode default + subagents at free Flash, or paid Go when free is out.

    Writes only the live config (the repo source keeps the free default) and
    reloads the service only when a value changed.
    """
    if free_flash is None:
        free_flash = free_flash_guard(now)
    knobs = route_knobs(free_flash)
    applied = apply_opencode_knobs({}, knobs, reason="route", paths=(OPENCODE_LIVE,))
    reloaded = bool(applied) and reload and reload_opencode_service()
    if applied:
        note = "" if reloaded or not reload else "; reload failed, run: opencode service restart"
        why = (free_flash.get("quota") or {}).get("reason") or free_flash.get("reason", "route")
        print("ai-pace: OpenCode -> %s (%s)%s" % (knobs["model"], why, note), file=sys.stderr)
    return {"model": knobs["model"], "changed": bool(applied), "reloaded": reloaded}
```

6. In `sync_if_due`, after the line `auto_sync_if_due(state, now)` add:

```python
        route_opencode(now, free_flash=state.get("free_flash"))
```

7. In `main`, add the flag after `ap.add_argument("--sync-if-due", action="store_true")`:

```python
    ap.add_argument("--route-opencode", action="store_true")
```

   and directly before `if args.sync_if_due and not args.at:` add:

```python
    if args.route_opencode:
        try:
            route_opencode(now)
        except Exception as exc:  # noqa: BLE001 - never block an OpenCode launch
            print("ai-pace: route failed: %s" % exc, file=sys.stderr)
        return 0
```

Gate 3b:

```bash
python3 -m unittest tests.test_ai_pace_lanes 2>&1 | tail -5   # OK
time python3 dot_local/bin/executable_ai-pace --route-opencode; echo rc=$?   # < 1s, rc=0
```

(The second command touches the live config. It is the intended behavior.)

---

## Slice 4: launch wrapper + mid-session failover (files: 3 new)

### 4a. Test (RED): `tests/test_free_flash_failover.py`

```python
"""Pure helpers of the free-flash-failover OpenCode server plugin."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/free-flash-failover.js"


def run_js(body: str):
    script = f"""
import plugin from "{PLUGIN.as_uri()}"
const t = plugin._test
{body}
console.log(JSON.stringify(result))
"""
    out = subprocess.run([NODE, "--no-warnings", "--input-type=module", "-e", script],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


FREE_ERR = {"type": "provider.quota", "message": "Free usage limit reached. org_X",
            "response": {"body": "{\"error\":{\"type\":\"FreeLimitGoActiveError\"}}"}}
GO_ERR = {"type": "provider.quota", "message": "Go usage limit reached",
          "response": {"body": "{\"error\":{\"type\":\"GoUsageLimitError\"}}"}}


def idle(id_, created, outcome, error=None):
    item = {"id": id_, "type": "idle", "time": {"created": created}, "outcome": outcome}
    if error:
        item["error"] = error
    return item


@unittest.skipIf(NODE is None, "node not installed")
class FreeFlashFailoverTest(unittest.TestCase):
    def pick(self, items):
        return run_js("const result = t.pickFreeLimitFailure(%s)?.id ?? null" % json.dumps(items))

    def test_newest_failed_free_limit_idle_is_picked(self):
        items = [idle("a", 1, "succeeded"), idle("b", 3, "failed", FREE_ERR),
                 {"id": "m", "type": "assistant", "time": {"created": 2}}]
        self.assertEqual(self.pick(items), "b")

    def test_later_success_wins(self):
        self.assertIsNone(self.pick([idle("b", 3, "failed", FREE_ERR), idle("c", 4, "succeeded")]))

    def test_go_quota_and_interrupt_are_ignored(self):
        self.assertIsNone(self.pick([idle("g", 5, "failed", GO_ERR)]))
        self.assertIsNone(self.pick([idle("i", 5, "interrupted", FREE_ERR)]))
        self.assertIsNone(self.pick([]))

    def test_plugin_shape(self):
        result = run_js("const result = {id: plugin.id, setup: typeof plugin.setup}")
        self.assertEqual(result, {"id": "free-flash-failover", "setup": "function"})


if __name__ == "__main__":
    unittest.main()
```

Gate 4a: `python3 -m unittest tests.test_free_flash_failover` fails (module
not found).

### 4b. Plugin: `dot_config/opencode/plugins/free-flash-failover.js`

```js
// OpenCode plugin: when free DeepSeek Flash hits its pool limit inside a
// top-level session, switch that session to paid OpenCode Go Flash, send a
// continue prompt, then run `ai-pace --route-opencode` so new sessions and
// subagents use Go until the free pool reopens. Never throws into the session.
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { join } from "node:path"

const HOME = process.env.HOME || ""
const LOCAL_OPENCODE = join(HOME, ".opencode/bin/opencode")
const OPENCODE = existsSync(LOCAL_OPENCODE) ? LOCAL_OPENCODE : "opencode"
const AI_PACE = join(HOME, ".local/bin/ai-pace")
const FREE_ID = "deepseek-v4.1-flash-free"
const GO_MODEL = { providerID: "opencode-go", id: "deepseek-v4.1-flash", variant: "low" }
const COOLDOWN_MS = 10 * 60 * 1000
const CONTINUE_TEXT =
  "Free DeepSeek Flash usage limit reached, so this session now uses paid OpenCode Go " +
  "DeepSeek Flash. Continue the previous task exactly where it stopped."

function isFreeLimitError(err) {
  if (!err || typeof err !== "object") return false
  const message = String(err.message ?? "").toLowerCase()
  const body = String(err.response?.body ?? "").toLowerCase()
  return message.includes("free usage limit") || body.includes("freelimit") || body.includes("freeusagelimit")
}

function pickFreeLimitFailure(items) {
  const idles = (Array.isArray(items) ? items : []).filter((m) => m?.type === "idle")
  if (!idles.length) return null
  const newest = idles.reduce((a, b) => ((b?.time?.created ?? 0) > (a?.time?.created ?? 0) ? b : a))
  return newest.outcome === "failed" && isFreeLimitError(newest.error) ? newest : null
}

function run(command, args, timeoutMs = 60000) {
  return new Promise((resolve) => {
    let stdout = ""
    try {
      const child = spawn(command, args, { stdio: ["ignore", "pipe", "ignore"] })
      const timer = setTimeout(() => child.kill("SIGTERM"), timeoutMs)
      child.stdout.on("data", (chunk) => { stdout += chunk })
      child.on("error", () => { clearTimeout(timer); resolve({ ok: false, stdout }) })
      child.on("close", (code) => { clearTimeout(timer); resolve({ ok: code === 0, stdout }) })
    } catch {
      resolve({ ok: false, stdout })
    }
  })
}

// Returns parsed JSON ({} for an empty body) on success, null on failure.
async function api(method, path, body) {
  const args = ["api", method, path]
  if (body !== undefined) args.push("-d", JSON.stringify(body))
  const res = await run(OPENCODE, args)
  if (!res.ok) return null
  try {
    return JSON.parse(res.stdout || "{}") ?? {}
  } catch {
    return {}
  }
}

const handled = new Set()
const lastContinue = new Map()

async function failover(sessionID, log) {
  const raw = await api("GET", `/api/session/${sessionID}`)
  const session = raw?.data ?? raw
  if (!session || session.parentID) return // subagent child: parent continues and re-dispatches
  const modelID = session.model?.id ?? session.model?.modelID
  if (modelID && modelID !== FREE_ID) return // already off free Flash
  const list = await api("GET", `/api/session/${sessionID}/message`)
  const failure = pickFreeLimitFailure(list?.data ?? list)
  if (!failure || handled.has(failure.id)) return
  handled.add(failure.id)
  if (Date.now() - (lastContinue.get(sessionID) ?? 0) < COOLDOWN_MS) return
  if (!(await api("POST", `/api/session/${sessionID}/model`, { model: GO_MODEL }))) {
    log("switch to paid Go Flash failed")
    return
  }
  lastContinue.set(sessionID, Date.now())
  if (!(await api("POST", `/api/session/${sessionID}/prompt`, { text: CONTINUE_TEXT }))) {
    log("continue prompt failed")
  }
  // Last: route may hot-reload the service, which rebuilds this plugin.
  if (existsSync(AI_PACE)) await run(AI_PACE, ["--route-opencode"], 90000)
}

export default {
  id: "free-flash-failover",
  _test: { isFreeLimitError, pickFreeLimitFailure },
  async setup(ctx) {
    if (!ctx.event?.subscribe) return
    const controller = new AbortController()
    const log = (message) => console.error("free-flash-failover:", message)
    void (async () => {
      for await (const event of ctx.event.subscribe({
        types: ["session.idle"],
        signal: controller.signal,
      })) {
        const sessionID = event?.data?.sessionID ?? event?.sessionID ?? event?.properties?.sessionID
        if (!sessionID) continue
        failover(sessionID, log).catch((error) => log(error?.message || error))
      }
    })().catch((error) => log(error?.message || error))
    return () => controller.abort()
  },
}
```

### 4c. Fish wrapper: `dot_config/fish/functions/opencode.fish`

```fish
function opencode --description 'Route free/paid DeepSeek Flash with ai-pace, then run OpenCode'
    # Free Flash while its pool is open; paid OpenCode Go Flash once it is exhausted.
    if command -q ai-pace
        ai-pace --route-opencode
    end
    command opencode $argv
end
```

Gate 4:

```bash
python3 -m unittest tests.test_free_flash_failover   # 4 tests OK
node --check dot_config/opencode/plugins/free-flash-failover.js
fish -n dot_config/fish/functions/opencode.fish
python3 -m unittest tests.test_check_fish_abbr tests.test_fish_alias tests.test_reserved_fish_shortcut
```

---

## Slice 5: docs, apply, live checks, handoff

1. `README.md`: in the block that starts
   `` - [`dot_config/opencode/private_opencode.json`] ``, replace the sentence
   `` `ai-pace` checks the free model's catalog cost and falls back to paid
   `opencode-go/deepseek-v4.1-flash` when it disappears or becomes paid; ``
   with:

   > `ai-pace` uses the free pool first. It falls back to paid
   > `opencode-go/deepseek-v4.1-flash` when the free model disappears, becomes
   > paid, or its pool is exhausted (OpenCode session `provider.quota` errors
   > with `retryAfterMs`). The fish `opencode` function and the 5-minute
   > `ai-pace-sync.timer` run `ai-pace --route-opencode`, which rewrites the
   > live model and subagent models and hot-reloads the OpenCode service. The
   > `free-flash-failover.js` plugin switches a running session to paid Go
   > and continues it when the free limit hits mid-task. Paid Go exhaustion
   > never disables free;

2. `docs/smoke-tests.md`: under the existing ai-pace / OpenCode entries (near
   the line containing `.free_flash.enabled == true`), add:

   ```markdown
   - Action: While free Flash is exhausted (a recent `Free usage limit reached` error in OpenCode), run `ai-pace --json | jq '.free_pool, .free_flash.source'` and `ai-pace --plain`.
     Expected: `.free_pool.status == "EXHAUSTED"` with `resets_in` and `until_iso`; `.free_flash.source == "quota"`; the Quota table starts with `OpenCode Free ... Exhausted`; editor and overflow are `opencode-go/deepseek-v4.1-flash`. No `org_` value appears anywhere.
   - Action: Run `opencode` from fish, then `jq '.model, .small_model, .agents.general.model, .agents.explore.model' ~/.config/opencode/opencode.json`.
     Expected: All four match the pool state (free while open, paid Go while exhausted). When the route changes, one `ai-pace: OpenCode -> ...` line prints and other open sessions keep running.
   - Action: In a top-level OpenCode session on free Flash, keep working until the free limit hits.
     Expected: The session switches to `opencode-go/deepseek-v4.1-flash` and continues the task without a manual `/models` change; new subagents use paid Go; after the retry window the next launch or timer run returns to free Flash.
   ```

3. `dot_local/bin/executable_fm-model-router` line ~33 comment: append
   `Free-pool exhaustion (OpenCode provider.quota) also routes to paid Go.`
   Comment only. No code change.

4. `plans/free-flash-daily-driver-guard.md`: add under `## Decisions`:
   `- Free pool accounting and launch/mid-session routing: see plans/free-flash-pool-routing.md.`

5. This plan: tick the checklist, fill `## Verification evidence`.

6. Apply and verify:

```bash
refresh-config
cmp ~/.local/bin/ai-pace dot_local/bin/executable_ai-pace && echo ai-pace-synced
ls ~/.config/opencode/plugins/free-flash-failover.js ~/.config/fish/functions/opencode.fish
opencode service restart   # one-time: load the new plugin
python3 -m unittest tests.test_ai_pace_lanes tests.test_free_flash_failover \
  tests.test_check_fish_abbr tests.test_fish_alias tests.test_reserved_fish_shortcut \
  tests.test_zai_quota tests.test_zai_plan_doctor tests.test_opencode_statusline_quota \
  tests.test_opencode_title_spinner
ai-pace --json | jq '{pool: .free_pool.status, resets: .free_pool.resets_in, editor: .roles.editor.model}'
ai-pace --route-opencode; jq -r '.model' ~/.config/opencode/opencode.json
AI_PACE_FREE_FLASH=off ai-pace --json | jq -r .roles.editor.model   # paid Go
ai-pace --json | grep -c 'org_' || true                             # 0
git diff --check -- dot_local/bin/executable_ai-pace tests/test_ai_pace_lanes.py \
  tests/test_free_flash_failover.py dot_config/fish/functions/opencode.fish \
  dot_config/opencode/plugins/free-flash-failover.js README.md docs/smoke-tests.md
```

   `opencode service restart` closes open TUI sessions. Run it only when none are mid-task.

7. Update `.harness/free-flash-daily-driver-guard/progress.md`: DC1-DC6
   verdicts with the evidence above. Do not commit. Kevin commits with `/cs`.

## Risks and rollback

- The signal is a heuristic (session error rows). OpenCode has no free-quota
  API. If OpenCode changes the error text, the router stays on free, and the
  plugin does nothing. Both fail safe.
- A reload cancels any permission prompt that is open at that moment. Route
  reloads only on a change (about 2 per day).
- `refresh-config` resets live config to the free default; the next route
  (launch or within 5 min) corrects it.
- The plugin uses the `opencode api` CLI against the background service.
  `--standalone` sessions are not covered.
- Rollback: `AI_PACE_FREE_FLASH=on|off` forces a route. Delete
  `~/.config/opencode/plugins/free-flash-failover.js` and
  `~/.config/fish/functions/opencode.fish` to disable the automation. Then
  revert the listed files and run `refresh-config`.

## Verification evidence

Pre-validated 2026-12-15 by Claude: every code block in Slices 1-4 was applied
to a scratch copy, exactly as written.

- RED gates: 1a = 3 failures + 1 error (as listed); 2a = 2 `KeyError: 'free_pool'`;
  3a = 2 errors + 1 failure.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes tests.test_free_flash_failover`
  gave 54 tests OK. `py_compile`, `node --check` and `fish -n` gave exit 0.
- Live DB, read-only `--at`: `free_pool.status == "EXHAUSTED"`, resets in 33m,
  26.8M tok/24h, 2 hits; editor = `opencode-go/deepseek-v4.1-flash`; no `org_`
  in JSON; no rendered line over 120 columns.
- Sandbox HOME `--route-opencode`: all 4 models were set to paid Go, rc=0 in
  0.29s, and the reload-failure note printed (no service in the sandbox).

Executor appended 2026-12-15 on the real repo:

- Slice 1: `python3 -m unittest tests.test_ai_pace_lanes`: 45 tests OK; AST parse OK.
- Slice 2: 47 tests OK; `python3 dot_local/bin/executable_ai-pace --plain` showed live
  pool EXHAUSTED with OpenCode Free first row.
- Slice 3: 50 tests OK; `python3 dot_local/bin/executable_ai-pace --route-opencode`
  rc=0 in 1.5s, live model routed to paid Go while free pool exhausted.
- Slice 4: `tests.test_free_flash_failover` 4 tests OK; `node --check` and `fish -n`
  exit 0; fish suites 28 tests OK.
- Slice 5: `refresh-config` was blocked by pre-existing protected local template
  change `.claude/CLAUDE.md`; targeted `chezmoi apply` installed `ai-pace`,
  `free-flash-failover.js`, and fish `opencode.fish` (all `cmp`-synced).
  `opencode service restart` was skipped because active TUI sessions (including
  this executor) were mid-task; reload/plugin loading remains for the next restart.
- Combined suites: 131 tests OK (ai-pace, free-flash-failover, fish abbr/alias/reserved,
  zai quota/plan doctor, opencode statusline quota, opencode title spinner).
  Live checks: `.free_pool.status == "EXHAUSTED"`, resets `19m`, editor paid Go;
  `ai-pace --route-opencode` rc=0 and live `.model` paid Go;
  `AI_PACE_FREE_FLASH=off` editor paid Go; `grep -c 'org_'` = 0;
  `git diff --check` on listed files OK.

Executor follow-up 2026-12-15 (quota failure miss, sync fresh-state lag, table pacing):

- Living postmortem: `docs/postmortem/2026-12-15-free-flash-failover-and-routing-lag.md`.
- RED then GREEN: plugin subscribed `session.execution.failed` + `session.idle`
  and logs setup/lookup/API failures; fresh-state `sync_if_due` routes from cached
  `free_flash` without refreshing; free table row shows `used/limit` under
  `Pace tok/24h`. Focused suites: 61 tests OK.
- Live deploy: targeted `chezmoi apply` for `ai-pace` and plugin; server loaded
  plugin at 03:29:50Z, `/api/plugin` active; live `ai-pace --plain` shows
  `26.8M/26.8M` and no rendered line >120 columns.
