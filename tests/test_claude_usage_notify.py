import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import stat
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "dot_local", "bin", "executable_claude-usage-notify")


def load_module():
    loader = importlib.machinery.SourceFileLoader("claude_usage_notify", SCRIPT)
    spec = importlib.util.spec_from_loader("claude_usage_notify", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def payload(five_hour_remaining, week_remaining, five_reset="2026-12-17T21:20:00+00:00", stale=False):
    return {
        "providers": [
            {
                "provider": "claude",
                "state": {"status": "stale" if stale else "fresh", "stale": stale},
                "windows": [
                    {"id": "five_hour", "percentRemaining": five_hour_remaining, "resetsAt": five_reset},
                    {"id": "seven_day", "percentRemaining": week_remaining, "resetsAt": "2026-12-17T23:00:00+00:00"},
                ],
            }
        ]
    }



def pace_state():
    return {
        "roles": {"planning": {"command": "claude --model sonnet --effort low -p"}},
        "codex": {"model": "gpt-6-luna"},
        "opencode_go": {"interactive_model": "opencode-go/deepseek-v4.1-flash"},
        "lanes": [
            {
                "provider": "claude", "name": "claude", "available": True,
                "status": "ON PACE",
                "windows": [
                    {"id": "five_hour", "label": "5h", "remaining_pct": 100.0,
                     "burn_multiple": None, "status": "ON PACE"},
                    {"id": "seven_day", "label": "7d", "remaining_pct": 98.0,
                     "burn_multiple": 0.1, "status": "ON PACE"},
                ],
            },
            {
                "provider": "zai", "name": "z.ai", "available": True,
                "status": "SURPLUS",
                "windows": [
                    {"id": "five_hour", "label": "5h", "remaining_pct": 56.0,
                     "burn_multiple": 0.9, "status": "ON PACE"},
                    {"id": "weekly", "label": "7d", "remaining_pct": 38.0,
                     "burn_multiple": 0.7, "status": "SURPLUS"},
                ],
            },
            {
                "provider": "opencode-go", "name": "oc", "available": True,
                "status": "THROTTLE",
                "windows": [
                    {"id": "rolling", "label": "5h", "remaining_pct": 78.0,
                     "burn_multiple": 2.5, "status": "THROTTLE"},
                ],
            },
        ],
        "free_pool": {"status": "BUFFER"},
    }


class ClaudeUsageNotifyTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        self.tmp = tempfile.TemporaryDirectory()
        self.state = os.path.join(self.tmp.name, "state.json")
        self.fixture = os.path.join(self.tmp.name, "quota.json")
        self.pace = os.path.join(self.tmp.name, "ai-pace")
        with open(self.pace, "w", encoding="utf-8") as f:
            f.write(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "if '--json' not in sys.argv:\n"
                "    raise SystemExit(2)\n"
                f"print({json.dumps(json.dumps(pace_state()))})\n"
            )
        os.chmod(self.pace, os.stat(self.pace).st_mode | stat.S_IXUSR)
        self.pace_env = mock.patch.dict(os.environ, {"AI_PACE_BIN": self.pace})
        self.pace_env.start()

    def tearDown(self):
        self.pace_env.stop()
        self.tmp.cleanup()

    def run_cli(self, data):
        with open(self.fixture, "w", encoding="utf-8") as f:
            json.dump(data, f)
        argv = ["--dry-run", "--quota-json", self.fixture, "--state-file", self.state]
        return self.mod.main(argv)

    def test_initial_then_no_duplicate_then_threshold_then_reset(self):
        with open(self.state, "w", encoding="utf-8") as f:
            json.dump({}, f)
        self.assertEqual(self.run_cli(payload(57, 47)), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["claude"]["windows"]["five_hour"]["bucket"], 4)
        self.assertEqual(state["providers"]["claude"]["windows"]["seven_day"]["bucket"], 5)

        # Same reading: no new post, state unchanged.
        before = open(self.state, encoding="utf-8").read()
        self.assertEqual(self.run_cli(payload(57, 47)), 0)
        self.assertEqual(open(self.state, encoding="utf-8").read(), before)

        # 43% -> 50% used crosses the 50% boundary.
        self.assertEqual(self.run_cli(payload(50, 47)), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["claude"]["windows"]["five_hour"]["bucket"], 5)

        # New reset window starts at 0% used and is announced.
        self.assertEqual(self.run_cli(payload(100, 47, five_reset="2026-12-18T02:00:00+00:00")), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["claude"]["windows"]["five_hour"]["bucket"], 0)
        self.assertEqual(
            state["providers"]["claude"]["windows"]["five_hour"]["resetsAt"],
            "2026-12-18T02:00:00+00:00",
        )

    def test_stale_provider_is_skipped_without_state_write(self):
        self.assertFalse(os.path.exists(self.state))
        self.assertEqual(self.run_cli(payload(57, 47, stale=True)), 0)
        self.assertFalse(os.path.exists(self.state))

    def test_plan_update_treats_drop_inside_same_window_as_no_post(self):
        prev = {"windows": {"five_hour": {"bucket": 5, "resetsAt": "r", "used": 55}}}
        windows = {"five_hour": {"bucket": 4, "resetsAt": "r", "used": 43}}
        new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [])
        self.assertEqual(new_state["windows"]["five_hour"]["bucket"], 4)

    def test_plan_update_ignores_small_reset_time_drift(self):
        prev = {
            "windows": {
                "window:720h": {
                    "bucket": 2,
                    "resetsAt": "2027-01-11T16:14:51.000Z",
                    "used": 21,
                }
            }
        }
        windows = {
            "window:720h": {
                "bucket": 2,
                "resetsAt": "2027-01-11T16:14:52.000Z",
                "used": 21,
                "label": "720h window",
            }
        }
        new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [])
        self.assertEqual(
            new_state["windows"]["window:720h"]["resetsAt"],
            "2027-01-11T16:14:52.000Z",
        )

    def test_plan_update_ignores_resets_at_null_transitions(self):
        prev = {
            "windows": {
                "five_hour": {
                    "bucket": 0,
                    "resetsAt": "2026-12-19T04:00:00+00:00",
                    "used": 0,
                }
            }
        }
        windows = {
            "five_hour": {
                "bucket": 0,
                "resetsAt": None,
                "used": 0,
                "label": "session",
            }
        }
        new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [])
        self.assertIsNone(new_state["windows"]["five_hour"]["resetsAt"])

        windows["five_hour"]["resetsAt"] = "2026-12-19T23:10:00+00:00"
        new_state, changes = self.mod.plan_update(new_state, windows)
        self.assertEqual(changes, [])
        self.assertEqual(
            new_state["windows"]["five_hour"]["resetsAt"],
            "2026-12-19T23:10:00+00:00",
        )

    def test_plan_update_suppresses_reset_when_old_usage_is_zero(self):
        prev = {
            "windows": {
                "five_hour": {
                    "bucket": 0,
                    "resetsAt": "2026-12-19T04:00:00+00:00",
                    "used": 0,
                }
            }
        }
        windows = {
            "five_hour": {
                "bucket": 0,
                "resetsAt": "2026-12-19T23:10:00+00:00",
                "used": 0,
                "label": "session",
            }
        }
        _new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [])

        windows["five_hour"].update({"bucket": 2, "used": 20})
        _new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [("five_hour", windows["five_hour"], "hit 20% used")])

    def test_plan_update_keeps_real_reset_after_usage(self):
        prev = {
            "windows": {
                "five_hour": {
                    "bucket": 5,
                    "resetsAt": "2026-12-19T04:00:00+00:00",
                    "used": 55,
                }
            }
        }
        windows = {
            "five_hour": {
                "bucket": 0,
                "resetsAt": "2026-12-19T09:00:00+00:00",
                "used": 0,
                "label": "session",
            }
        }
        _new_state, changes = self.mod.plan_update(prev, windows)
        self.assertEqual(changes, [("five_hour", windows["five_hour"], "new window")])

    def test_compose_message_follows_discord_ux(self):
        windows = {
            "five_hour": {"used": 57, "resetsAt": "2026-12-17T21:20:00+00:00"},
            "seven_day": {"used": 47, "resetsAt": "2026-12-17T23:00:00+00:00"},
        }
        initial = [("five_hour", None, "initial"), ("seven_day", None, "initial")]
        expected = (
            "📊 **Claude usage** · baseline\n"
            "🟨 **Session** · 57% used · resets Dec 17 16:20 EST\n"
            "🟩 **Week** · 47% used · resets Dec 17 18:00 EST"
        )
        self.assertEqual(self.mod.compose_message(windows, initial), expected)
        self.assertEqual(self.mod.status_label([("five_hour", None, "hit 50% used")]), "update")
        self.assertEqual(self.mod.status_label([("five_hour", None, "new window")]), "reset")
        self.assertEqual(
            self.mod.status_label([("five_hour", None, "new window"), ("seven_day", None, "hit 60% used")]),
            "reset + update",
        )
        self.assertEqual(
            [self.mod.usage_icon(used) for used in (0, 49, 50, 74, 75, 89, 90, 100)],
            ["🟩", "🟩", "🟨", "🟨", "🟧", "🟧", "🟥", "🟥"],
        )

    def test_split_message_keeps_lines_and_closed_fences(self):
        lines = ["header", "```"] + [f"line {i:03d} " + "x" * 30 for i in range(80)] + ["```", "footer"]
        chunks = self.mod.split_message("\n".join(lines), limit=500)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 500 for chunk in chunks))
        self.assertTrue(all(chunk.count("```") % 2 == 0 for chunk in chunks))
        self.assertEqual(
            [line for chunk in chunks for line in chunk.splitlines() if not line.startswith("```")],
            [line for line in lines if not line.startswith("```")],
        )

    def test_all_fresh_providers_are_tracked_and_stale_provider_is_skipped(self):
        data = {
            "providers": [
                {
                    "provider": "zai",
                    "state": {"status": "fresh", "stale": False},
                    "windows": [
                        {"id": "five_hour", "label": "session", "percentRemaining": 100},
                        {"id": "weekly", "label": "week", "percentRemaining": 38,
                         "resetsAt": "2026-12-20T21:00:15.984Z"},
                    ],
                },
                {
                    "provider": "opencode-go",
                    "state": {"status": "fresh", "stale": False},
                    "windows": [
                        {"id": "rolling", "label": "rolling", "percentRemaining": 70,
                         "resetsAt": "2026-12-18T04:31:44.000Z"},
                        {"id": "weekly", "label": "weekly", "percentRemaining": 36,
                         "resetsAt": "2026-12-21T00:00:00.000Z"},
                        {"id": "monthly", "label": "monthly", "percentRemaining": 49,
                         "resetsAt": "2027-01-12T18:36:37.000Z"},
                    ],
                },
                {
                    "provider": "codex",
                    "state": {"status": "stale", "stale": True},
                    "windows": [
                        {"id": "window:720h", "label": "720h window", "percentRemaining": 79},
                    ],
                },
            ]
        }
        with open(self.state, "w", encoding="utf-8") as f:
            json.dump({}, f)
        self.assertEqual(self.run_cli(data), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["zai"]["windows"]["weekly"]["bucket"], 6)
        self.assertEqual(state["providers"]["opencode-go"]["windows"]["rolling"]["bucket"], 3)
        self.assertEqual(state["providers"]["opencode-go"]["windows"]["monthly"]["bucket"], 5)
        self.assertNotIn("codex", state["providers"])

        # Cross 10% on z.ai weekly while oc stays unchanged.
        data["providers"][0]["windows"][1]["percentRemaining"] = 30
        self.assertEqual(self.run_cli(data), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["zai"]["windows"]["weekly"]["bucket"], 7)

    def test_compose_message_generic_provider(self):
        windows = {
            "five_hour": {
                "used": 43,
                "label": "session",
                "resetsAt": "2026-12-19T23:03:34-05:00",
            },
            "weekly": {
                "used": 62,
                "label": "week",
                "resetsAt": "2026-12-20T16:00:15-05:00",
            },
        }
        expected = (
            "📊 **Z.ai usage** · update\n"
            "🟨 **Week · 62% used · hit 60% · resets Dec 20 16:00 EST**\n"
            "🟩 **Session** · 43% used · resets Dec 19 23:03 EST"
        )
        self.assertEqual(
            self.mod.compose_message(
                windows, [("weekly", None, "hit 60% used")], "zai"
            ),
            expected,
        )
        self.assertEqual(
            self.mod.status_label([("weekly", None, "hit 60% used")]), "update"
        )

    def test_dry_run_update_lists_changed_window_first_and_use_now(self):
        data = {
            "providers": [
                {
                    "provider": "zai",
                    "state": {"status": "fresh", "stale": False},
                    "windows": [
                        {"id": "five_hour", "label": "session", "percentRemaining": 57,
                         "resetsAt": "2026-12-20T04:03:34Z"},
                        {"id": "weekly", "label": "week", "percentRemaining": 38,
                         "resetsAt": "2026-12-20T21:00:15Z"},
                    ],
                }
            ]
        }
        with open(self.state, "w", encoding="utf-8") as f:
            json.dump({}, f)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.run_cli(data), 0)
        first = out.getvalue()
        self.assertIn("📊 **Z.ai usage** · baseline · push 1.4x", first)
        self.assertIn("🟩 **Session** · 43% used · resets Dec 19 23:03 EST", first)
        self.assertIn("🟨 **Week** · 62% used · resets Dec 20 16:00 EST", first)
        self.assertNotIn("Quota & routing", first)

        out = io.StringIO()
        data["providers"][0]["windows"][1]["percentRemaining"] = 28
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.run_cli(data), 0)
        second = out.getvalue()
        self.assertTrue(second.startswith(
            "📊 **Z.ai usage** · update · push 1.4x\n"
            "🟨 **Week · 72% used · hit 70% · 62% → 72% (+10%) · resets Dec 20 16:00 EST**\n"
            "🟩 **Session** · 43% used · resets Dec 19 23:03 EST"
        ), repr(second[:180]))
        self.assertTrue(second.strip().endswith(
            "\n\n👉 **Use now:** sonnet · claude (7d 98% left · push 10x)"
        ))
        self.assertNotIn("Quota & routing", second)
        self.assertNotIn("```", second)
        self.assertNotIn("> ", second)

    def test_use_now_prefers_expiring_lane_then_free_pool(self):
        state = pace_state()
        state["lanes"][1]["status"] = "USE NOW (EXPIRING)"
        self.assertEqual(
            self.mod.render_use_now(state),
            "👉 **Use now:** glm-5.4 · z.ai (7d 38% left · push 1.4x)",
        )
        state["free_pool"]["status"] = "FREE"
        self.assertEqual(
            self.mod.render_use_now(state),
            "👉 **Use now:** ds-1214-free · oc-free (24h open · push)",
        )

    def test_agy_uses_antigravity_label_and_helium_model(self):
        windows = {
            "gemini_weekly": {
                "used": 30,
                "label": "Gemini weekly",
                "resetsAt": "2026-12-27T22:06:48.000Z",
            },
        }
        message = self.mod.compose_message(
            windows, [("gemini_weekly", None, "initial")], "agy"
        )
        self.assertTrue(message.startswith("📊 **agy usage** · baseline\n"))
        state = pace_state()
        state["lanes"] = [
            {
                "provider": "agy",
                "name": "agy",
                "available": True,
                "status": "ON PACE",
                "windows": [
                    {
                        "id": "gemini_weekly",
                        "label": "Gemini 7d",
                        "remaining_pct": 70.0,
                        "burn_multiple": 0.2,
                        "status": "ON PACE",
                    }
                ],
            }
        ]
        self.assertEqual(
            self.mod.render_use_now(state),
            "👉 **Use now:** gemini-helium-low · agy (Gemini 7d 70% left · push 5.0x)",
        )

    def test_missing_ai_pace_still_posts_usage_rows(self):
        with open(self.pace, "w", encoding="utf-8") as f:
            f.write("#!/usr/bin/env python3\nraise SystemExit(5)\n")
        os.chmod(self.pace, os.stat(self.pace).st_mode | stat.S_IXUSR)
        data = payload(57, 47)
        with open(self.fixture, "w", encoding="utf-8") as f:
            json.dump(data, f)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(self.mod.main([
                "--dry-run", "--quota-json", self.fixture, "--state-file", self.state
            ]), 0)
        self.assertNotIn("Use now", out.getvalue())
        self.assertIn("ai-pace recommendation unavailable", err.getvalue())

    def test_legacy_claude_state_is_migrated(self):
        with open(self.state, "w", encoding="utf-8") as f:
            json.dump({"windows": {"five_hour": {"bucket": 5, "resetsAt": "r", "used": 55}}}, f)
        self.assertEqual(self.run_cli(payload(57, 47)), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        # Legacy bucket 5 -> new 4 is a drop, so no post; state is migrated.
        self.assertEqual(state["providers"]["claude"]["windows"]["five_hour"]["bucket"], 4)

    def test_post_discord_disables_mentions_and_splits(self):
        sent = []

        class Response:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(req, timeout):
            sent.append(json.loads(req.data.decode("utf-8")))
            return Response()

        with mock.patch.object(self.mod.urllib.request, "urlopen", fake_urlopen):
            self.mod.post_discord("chan", "tok", "x" * 2500)
        self.assertEqual(len(sent), 2)
        self.assertTrue(all(body["allowed_mentions"] == {"parse": []} for body in sent))

    def fake_discord(self, ids=None, edit_status=None):
        """Record Discord calls; POST returns the next fake id, PATCH edits."""
        calls = []
        queue = list(ids or ["fresh-1"])

        class Response:
            status = 200

            def __init__(self, payload):
                self.payload = payload

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps(self.payload).encode("utf-8")

        def fake_urlopen(req, timeout):
            body = json.loads(req.data.decode("utf-8"))
            calls.append({"method": req.get_method(), "url": req.full_url, "body": body})
            if req.get_method() == "PATCH":
                if edit_status is not None:
                    raise self.mod.urllib.error.HTTPError(
                        req.full_url, edit_status, "edit failed", None, None
                    )
                return Response({"id": req.full_url.rsplit("/", 1)[-1]})
            return Response({"id": queue.pop(0)})

        return calls, fake_urlopen

    def test_post_discord_edits_sticky_message(self):
        calls, fake_urlopen = self.fake_discord()
        with mock.patch.object(self.mod.urllib.request, "urlopen", fake_urlopen):
            ids = self.mod.post_discord("chan", "tok", "hello", message_id="sticky-1")
        self.assertEqual(ids, ["sticky-1"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["method"], "PATCH")
        self.assertTrue(calls[0]["url"].endswith("/channels/chan/messages/sticky-1"))
        self.assertEqual(calls[0]["body"], {"content": "hello", "allowed_mentions": {"parse": []}})

    def test_post_discord_reposts_when_sticky_message_is_gone(self):
        calls, fake_urlopen = self.fake_discord(ids=["replacement-1"], edit_status=404)
        with mock.patch.object(self.mod.urllib.request, "urlopen", fake_urlopen):
            ids = self.mod.post_discord("chan", "tok", "hello", message_id="sticky-1")
        self.assertEqual(ids, ["replacement-1"])
        self.assertEqual([call["method"] for call in calls], ["PATCH", "POST"])
        self.assertTrue(calls[1]["url"].endswith("/channels/chan/messages"))

    def test_multi_chunk_message_is_not_sticky(self):
        calls, fake_urlopen = self.fake_discord(ids=["one", "two"])
        with mock.patch.object(self.mod.urllib.request, "urlopen", fake_urlopen):
            ids = self.mod.post_discord("chan", "tok", "x" * 2500, message_id="sticky-1")
        self.assertEqual(ids, ["one", "two"])
        self.assertEqual([call["method"] for call in calls], ["POST", "POST"])

    def test_compose_message_header_includes_push_rate(self):
        windows = {"five_hour": {"used": 2, "resetsAt": "2026-12-22T06:25:00+00:00"}}
        message = self.mod.compose_message(
            windows, [("five_hour", None, "initial")], "codex", pace="push 10x"
        )
        self.assertEqual(
            message,
            "📊 **Codex usage** · baseline · push 10x\n"
            "🟩 **Session** · 2% used · resets Dec 22 01:25 EST",
        )

    def test_pace_text_comes_from_ai_pace_lane(self):
        state = pace_state()
        self.assertEqual(self.mod.provider_pace(state, "claude"), "push 10x")
        self.assertEqual(self.mod.provider_pace(state, "zai"), "push 1.4x")
        self.assertIsNone(self.mod.provider_pace(state, "codex"))
        self.assertIsNone(self.mod.provider_pace(None, "claude"))

    def test_live_push_edits_stored_message_on_second_run(self):
        config = os.path.join(self.tmp.name, "notify.json")
        with open(config, "w", encoding="utf-8") as f:
            json.dump({"channelId": "chan"}, f)
        calls, fake_urlopen = self.fake_discord(ids=["fresh-1"], edit_status=None)
        with mock.patch.object(self.mod, "CONFIG_FILE", config), \
                mock.patch.dict(os.environ, {"DISCORD_BOT_TOKEN": "tok"}), \
                mock.patch.object(self.mod.urllib.request, "urlopen", fake_urlopen):
            with open(self.fixture, "w", encoding="utf-8") as f:
                json.dump(payload(57, 47), f)
            self.assertEqual(self.mod.main([
                "--quota-json", self.fixture, "--state-file", self.state
            ]), 0)
            state = json.load(open(self.state, encoding="utf-8"))
            self.assertEqual(
                state["providers"]["claude"]["discord"],
                {"channel_id": "chan", "message_id": "fresh-1"},
            )
            self.assertEqual([call["method"] for call in calls], ["POST"])

            calls.clear()
            with open(self.fixture, "w", encoding="utf-8") as f:
                json.dump(payload(57, 28), f)
            self.assertEqual(self.mod.main([
                "--quota-json", self.fixture, "--state-file", self.state
            ]), 0)
        self.assertEqual([call["method"] for call in calls], ["PATCH"])
        self.assertTrue(calls[0]["url"].endswith("/messages/fresh-1"))
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["providers"]["claude"]["discord"]["message_id"], "fresh-1")


if __name__ == "__main__":
    unittest.main()
