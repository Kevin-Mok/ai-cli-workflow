import importlib.machinery
import importlib.util
import json
import os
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

    def tearDown(self):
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
        self.assertEqual(state["windows"]["five_hour"]["bucket"], 4)
        self.assertEqual(state["windows"]["seven_day"]["bucket"], 5)

        # Same reading: no new post, state unchanged.
        before = open(self.state, encoding="utf-8").read()
        self.assertEqual(self.run_cli(payload(57, 47)), 0)
        self.assertEqual(open(self.state, encoding="utf-8").read(), before)

        # 43% -> 50% used crosses the 50% boundary.
        self.assertEqual(self.run_cli(payload(50, 47)), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["windows"]["five_hour"]["bucket"], 5)

        # New reset window starts at 0% used and is announced.
        self.assertEqual(self.run_cli(payload(100, 47, five_reset="2026-12-18T02:00:00+00:00")), 0)
        state = json.load(open(self.state, encoding="utf-8"))
        self.assertEqual(state["windows"]["five_hour"]["bucket"], 0)
        self.assertEqual(state["windows"]["five_hour"]["resetsAt"], "2026-12-18T02:00:00+00:00")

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
