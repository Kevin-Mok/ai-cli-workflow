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
                "print('\\x1b[1mPACE TABLE LINE 1\\x1b[0m')\n"
                "print('PACE TABLE LINE 2')\n"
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

        # Cross 10% on Z.ai weekly while OpenCode Go stays unchanged.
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
            "🟨 **Week · 62% used · resets Dec 20 16:00 EST**\n"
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

    def test_compose_message_appends_ai_pace_table(self):
        windows = {
            "five_hour": {"used": 43, "label": "session", "resetsAt": "2026-12-19T23:03:34-05:00"},
            "weekly": {"used": 62, "label": "week", "resetsAt": "2026-12-20T16:00:15-05:00"},
        }
        expected = (
            "📊 **Z.ai usage** · update\n"
            "🟨 **Week · 62% used · resets Dec 20 16:00 EST**\n"
            "🟩 **Session** · 43% used · resets Dec 19 23:03 EST\n"
            "```\n"
            "PACE TABLE LINE 1\n"
            "PACE TABLE LINE 2\n"
            "```"
        )
        self.assertEqual(
            self.mod.compose_message(
                windows,
                [("weekly", None, "hit 60% used")],
                "zai",
                pace_table="PACE TABLE LINE 1\nPACE TABLE LINE 2",
            ),
            expected,
        )

    def test_long_ai_pace_table_is_fenced_in_ten_line_chunks(self):
        windows = {
            "five_hour": {"used": 43, "label": "session", "resetsAt": "2026-12-19T23:03:34-05:00"},
        }
        table = "\n".join(f"line {i}" for i in range(1, 13))
        message = self.mod.compose_message(
            windows, [("five_hour", None, "hit 40% used")], "zai", pace_table=table
        )
        self.assertEqual(
            message.count("```"),
            4,
        )
        self.assertIn("```\nline 1\nline 2\nline 3\nline 4\nline 5\nline 6\nline 7\nline 8\nline 9\nline 10\n```", message)
        self.assertTrue(message.endswith("```\nline 11\nline 12\n```"))
        for block in message.split("```")[1::2]:
            self.assertLessEqual(len(block.strip("\n").splitlines()), 10)

    def test_dry_run_posts_highlight_then_ai_pace_table(self):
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
        with open(self.fixture, "w", encoding="utf-8") as f:
            json.dump(data, f)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.run_cli(data), 0)
        first = out.getvalue()
        self.assertIn("🟩 **Session** · 43% used · resets Dec 19 23:03 EST", first)
        self.assertIn("🟨 **Week** · 62% used · resets Dec 20 16:00 EST", first)
        self.assertIn("```\nPACE TABLE LINE 1\nPACE TABLE LINE 2\n```", first)

        out = io.StringIO()
        data["providers"][0]["windows"][1]["percentRemaining"] = 28
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.run_cli(data), 0)
        second = out.getvalue()
        self.assertTrue(second.startswith("📊 **Z.ai usage** · update\n🟨 **Week · 72% used"))
        self.assertIn("🟩 **Session** · 43% used", second)
        self.assertTrue(second.endswith("```\nPACE TABLE LINE 1\nPACE TABLE LINE 2\n```\n"))
        self.assertNotIn("\x1b[", second)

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


if __name__ == "__main__":
    unittest.main()
