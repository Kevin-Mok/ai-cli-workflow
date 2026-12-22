"""ai-pace mobile/phone dashboard regressions."""
import contextlib
import io
import runpy
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"


def crowded_quota(now):
    def resets(days):
        return datetime.fromtimestamp(now + days * 86400, timezone.utc).isoformat()

    return {"providers": [
        {"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 88, "resetsAt": resets(0.04),
             "pace": {"burnMultiple": 3.2}},
            {"id": "seven_day", "percentRemaining": 90, "resetsAt": resets(3),
             "pace": {"burnMultiple": 0.9}}]},
        {"provider": "zai", "windows": [
            {"id": "five_hour", "percentRemaining": 100, "resetsAt": resets(0.2),
             "pace": {"burnMultiple": 0}},
            {"id": "weekly", "percentRemaining": 100, "resetsAt": resets(6),
             "pace": {"burnMultiple": 0.2}}]},
        {"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 73, "resetsAt": resets(0.9),
             "pace": {"burnMultiple": 1.0}},
            {"id": "weekly", "percentRemaining": 86, "resetsAt": resets(6),
             "pace": {"burnMultiple": 1.0}},
            {"id": "monthly", "percentRemaining": 25, "resetsAt": resets(22),
             "pace": {"burnMultiple": 3.0}}]},
        {"provider": "codex", "windows": [
            {"id": "window:720h", "percentRemaining": 78, "resetsAt": resets(21),
             "pace": {"burnMultiple": 0.75}}]},
        {"provider": "agy", "windows": [
            {"id": "gemini_weekly", "percentRemaining": 70, "resetsAt": resets(6),
             "pace": {"burnMultiple": 2.1}}]},
    ]}


class AiPaceMobileRenderTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 20, 21, 12, tzinfo=timezone.utc).timestamp()
        local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        state = self.mod["build"](self.now, local, crowded_quota(self.now))
        state["free_pool"] = {
            "status": "BUFFER", "track": "BUFFER", "remaining_steps": 0,
            "remaining_tokens": 0, "resets_in": "17h 2m", "steps_24h": 207,
            "tokens_24h": 12578186, "hits_24h": 0,
        }
        state["warnings"] = [{
            "text": "Z.ai weekly pace is high and the reset is far away",
            "sub": "switch to Claude for long planning sessions",
        }]
        self.state = state
        self.dwidth = self.mod["dwidth"]
        self.ansi = self.mod["ANSI_RE"]

    def lines(self, **kwargs):
        return self.mod["render_mobile"](self.state, **kwargs).split("\n")

    def assert_fits(self, text, width):
        for line in text.split("\n"):
            self.assertLessEqual(
                self.dwidth(self.ansi.sub("", line)), width, repr(line))

    def test_every_line_fits_a_phone_tty(self):
        for width in (44, 40, 32):
            text = self.mod["render_mobile"](self.state, width=width, plain=True)
            self.assert_fits(text, width)
            self.assertNotIn("\x1b[", text)

    def test_color_cards_stay_narrow_and_colored(self):
        text = self.mod["render_mobile"](self.state, width=44, color=True)
        self.assertIn("\x1b[", text)
        self.assert_fits(text, 44)

    def test_cards_name_every_lane_and_keep_model_and_quota(self):
        text = "\n".join(self.lines(width=44, plain=True))
        for fragment in ("Quota", "claude", "z.ai", "oc",
                         "codex", "agy", "od",
                         "oc-free", "5h 88%", "7d 90%", "30d 25%",
                         "24h 0%", "glm-5.4", "ds-1214", "gpt-6-luna",
                         "17h 2m", "back off"):
            self.assertIn(fragment, text)
        self.assertNotIn("Best for", text)

    def test_a_rule_separates_the_header_and_every_lane(self):
        rows = self.mod["assemble_rows"](self.state)["all_rows"]
        plain = self.lines(width=44, plain=True)
        self.assertEqual(plain.count("-" * 44), len(rows))
        for index, line in enumerate(plain):
            if "oc" in line or "z.ai" in line:
                self.assertEqual(plain[index - 1], "-" * 44, plain[index - 1])
        color = self.lines(width=44, color=True)
        self.assertEqual(sum(line.count("\u2500" * 44) for line in color), len(rows))

    def test_opendesign_card_shows_pct_pace_without_dollars(self):
        for width in (44, 32):
            plain = self.lines(width=width, plain=True)
            start = next(i for i, line in enumerate(plain)
                         if "od" in line)
            block = []
            for line in plain[start:start + 5]:
                block.append(line)
                if "reset " in line:
                    break
            text = "\n".join(block)
            self.assertIn("%/d", text)
            self.assertIn("reset ", text)
            self.assertNotIn("rolling 7d", text)
            self.assertNotIn("$", text)
            self.assertNotIn("manual check", text)

    def test_details_rules_stay_within_the_phone_width(self):
        text = self.mod["render_mobile"](self.state, width=40, plain=True,
                                         details=True)
        self.assert_fits(text, 40)

    def test_alerts_are_wrapped_not_truncated(self):
        text = "\n".join(self.lines(width=32, plain=True))
        self.assertIn("Critical", text)
        self.assertIn("Z.ai weekly pace is high", text)
        self.assertIn("switch to Claude", text)

    def test_wide_render_dispatches_by_width(self):
        wide = self.mod["render"](self.state, plain=True, width=140)
        self.assertIn("Best for", wide)
        card = self.mod["render"](self.state, plain=True, width=44)
        self.assertIn("Quota \u00b7", card)
        self.assertNotIn("Best for", card)
        self.assertIn("Best for", self.mod["render"](self.state, plain=True))
        self.assertIn("Quota \u00b7", self.mod["render"](
            self.state, plain=True, width=140, mobile=True))

    def widest(self, text):
        return max(self.dwidth(self.ansi.sub("", line))
                   for line in text.split("\n"))

    def test_plain_table_fits_a_narrow_zoom_before_cards(self):
        wide = self.mod["render"](self.state, plain=True, width=140)
        full = self.widest(wide)
        self.assertGreater(full, 60)
        compact = self.mod["render"](self.state, plain=True, width=full - 1)
        self.assertIn("Lane", compact)
        self.assertIn("Best for", compact)
        self.assertIn("tok/24h", compact)
        self.assertIn("5h burn", compact)
        self.assertIn("Day rate", compact)
        # Status keeps its words; only the column gaps tighten.
        self.assertIn("Status", compact)
        self.assertIn("Surplus", compact)
        self.assertLessEqual(self.widest(compact), full - 1)
        # Only under the compact table width do phone cards take over.
        self.assertIn("Quota \u00b7", self.mod["render"](
            self.state, plain=True, width=self.widest(compact) - 1))

    def test_color_table_fits_a_narrow_zoom_with_status_words(self):
        wide = self.mod["render"](self.state, plain=False, color=True, width=140)
        full = self.widest(wide)
        text = self.mod["render"](self.state, plain=False, color=True,
                                  width=full - 1)
        bare = self.ansi.sub("", text)
        self.assertIn("Lane", bare)
        self.assertIn("Best for", bare)
        self.assertIn("Surplus", bare)
        self.assertIn("On pace", bare)
        self.assertRegex(bare, r"\d{1,3}\.\d%/h")
        self.assertRegex(bare, r"\d{1,3}\.\d%/d")
        self.assertLessEqual(self.widest(text), full - 1)


class AiPaceMobileCliTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        # runpy hands back a copy of the module dict; functions look up the
        # originals, so CLI patches must target the real globals.
        self.globals = self.mod["render"].__globals__
        self.now = datetime(2026, 12, 20, 21, 12, tzinfo=timezone.utc).timestamp()
        local = datetime.fromtimestamp(self.now, self.globals["TORONTO"])
        self.state = self.globals["build"](
            self.now, local, crowded_quota(self.now))

    def run_main(self, argv, columns):
        out = io.StringIO()
        with unittest.mock.patch.object(self.globals["sys"], "argv", argv), \
                unittest.mock.patch.dict(self.globals, {
                    "refresh_quota": lambda *_a, **_k: self.state,
                    "write_state": lambda *_a, **_k: None,
                    "apply_context_file": lambda *_a, **_k: None,
                    "terminal_size": lambda: (columns, 24),
                }), contextlib.redirect_stdout(out):
            rc = self.globals["main"]()
        return rc, out.getvalue()

    def test_narrow_terminal_auto_selects_cards(self):
        rc, text = self.run_main(["ai-pace", "--plain", "--once"], 44)
        self.assertEqual(rc, 0)
        self.assertIn("Quota \u00b7", text)
        self.assertNotIn("Best for", text)

    def test_mobile_flag_overrides_a_wide_terminal(self):
        rc, text = self.run_main(["ai-pace", "--plain", "--once", "--mobile"], 160)
        self.assertEqual(rc, 0)
        self.assertIn("Quota \u00b7", text)
        self.assertNotIn("Best for", text)

    def test_wide_flag_keeps_the_table_on_a_narrow_terminal(self):
        rc, text = self.run_main(["ai-pace", "--plain", "--once", "--wide"], 44)
        self.assertEqual(rc, 0)
        self.assertIn("Best for", text)

    def test_mobile_and_wide_conflict_exits_2(self):
        with self.assertRaises(SystemExit) as ctx, \
                contextlib.redirect_stderr(io.StringIO()):
            self.run_main(["ai-pace", "--mobile", "--wide"], 44)
        self.assertEqual(ctx.exception.code, 2)

    def test_watch_uses_the_live_width_each_frame(self):
        frames = []

        def fake_watch(render_once, interval, **kwargs):
            frames.append(render_once())
            self.globals["terminal_size"] = lambda: (160, 24)
            frames.append(render_once())
            return 0

        with unittest.mock.patch.dict(self.globals, {
            "refresh_quota": lambda *_a, **_k: self.state,
            "write_state": lambda *_a, **_k: None,
            "apply_context_file": lambda *_a, **_k: None,
            "terminal_size": lambda: (44, 24),
            "watch_dashboard": fake_watch,
        }), unittest.mock.patch.object(
                self.globals["sys"], "argv",
                ["ai-pace", "--plain", "--watch", "1"]), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = self.globals["main"]()
        self.assertEqual(rc, 0)
        self.assertIn("Quota \u00b7", frames[0])
        self.assertNotIn("Best for", frames[0])
        self.assertIn("Best for", frames[1])


if __name__ == "__main__":
    unittest.main()
