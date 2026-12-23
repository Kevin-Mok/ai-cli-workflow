"""Per-column heat scale regressions for ai-pace's wide table."""
import re
import runpy
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"
PAINTED = re.compile(r"\x1b\[([0-9;]*)m([^\x1b]+)\x1b\[0m")
PLAIN = re.compile(r"\x1b\[[0-9;]*m")


def scale_quota(now):
    def resets(hours):
        return datetime.fromtimestamp(now + hours * 3600, timezone.utc).isoformat()

    return {"providers": [
        {"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 84, "resetsAt": resets(5),
             "pace": {"burnMultiple": 2.9}},
            {"id": "seven_day", "percentRemaining": 62, "resetsAt": resets(72),
             "pace": {"burnMultiple": 1.2}}]},
        {"provider": "zai", "windows": [
            {"id": "weekly", "percentRemaining": 45, "resetsAt": resets(96),
             "pace": {"burnMultiple": 0.6}}]},
        {"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 71, "resetsAt": resets(4),
             "pace": {"burnMultiple": 3.4}},
            {"id": "monthly", "percentRemaining": 33, "resetsAt": resets(500),
             "pace": {"burnMultiple": 2.2}}]},
        {"provider": "codex", "windows": [
            {"id": "window:720h", "percentRemaining": 77, "resetsAt": resets(400),
             "pace": {"burnMultiple": 0.1}}]},
    ]}


class ScaleStyleHelperTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))

    def test_column_max_is_green_and_min_is_red(self):
        scale = self.mod["scale_style"]
        self.assertEqual(scale(0, 0, 10), self.mod["ANSI"]["red"])
        self.assertEqual(scale(10, 0, 10), self.mod["ANSI"]["green"])

    def test_gradient_is_continuous_and_never_skips_a_step(self):
        scale = self.mod["scale_style"]
        greens = [self.mod["style_rgb"](scale(float(v), 0, 10))[1]
                  for v in range(11)]
        self.assertEqual(greens, sorted(greens))
        self.assertEqual(len(set(greens)), 11)

    def test_degenerate_column_keeps_semantic_fallback(self):
        scale = self.mod["scale_style"]
        self.assertEqual(scale(5, 5, 5, "yellow"), "yellow")
        self.assertIsNone(scale(None, 0, 10))


class WideTableScaleTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 20, 21, 12, tzinfo=timezone.utc).timestamp()
        local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        self.state = self.mod["build"](self.now, local, scale_quota(self.now))
        self.rows = [r for r in self.mod["assemble_rows"](self.state)["all_rows"]
                     if not isinstance(r, tuple)]
        self.burn_pcts = [self.mod["cell_pct"](line) for r in self.rows
                          for line in r["rate"]
                          if self.mod["cell_pct"](line) is not None]
        self.lo, self.hi = min(self.burn_pcts), max(self.burn_pcts)
        self.text = self.mod["render_wide"](self.state, plain=False, color=True)

    def row_lines(self, name):
        wanted = name + " "
        found = []
        for line in self.text.split("\n"):
            plain = PLAIN.sub("", line).lstrip()
            if plain.startswith(wanted):
                found.append(line)
        self.assertTrue(found, "row %r missing from table" % name)
        return found

    def burn_style(self, line):
        cells = PAINTED.findall(line)
        self.assertGreaterEqual(len(cells), 3, repr(cells))
        style, text = cells[2]
        self.assertTrue(text.replace("%", "").strip(), repr(cells))
        return style

    def style_of(self, needle):
        for style, text in PAINTED.findall(self.text):
            if needle in text:
                return style
        self.fail("no painted cell containing %r" % needle)

    def test_burn_column_ranks_the_numbers_it_prints(self):
        scale = self.mod["scale_style"]
        # Claude 7d prints the column's highest rate, so it is greenest.
        claude = next(r for r in self.rows if r["lane"]["name"] == "claude")
        high = claude["rate"][1]
        self.assertEqual(self.style_of(high),
                         scale(self.mod["cell_pct"](high), self.lo, self.hi))
        self.assertEqual(self.style_of(high), self.mod["ANSI"]["green"])
        # oc's 30d line prints the column's lowest rate, so it is reddest.
        oc = next(r for r in self.rows if r["lane"]["name"] == "oc")
        low = oc["rate"][1]
        self.assertEqual(self.style_of(low),
                         scale(self.mod["cell_pct"](low), self.lo, self.hi))
        self.assertEqual(self.style_of(low), self.mod["ANSI"]["red"])

    def test_pace_color_tracks_headroom_not_raw_multiple(self):
        color = self.mod["pace_cell_color"]
        style_rgb = self.mod["style_rgb"]
        # Hold is yellow; `push 2.0x` reaches full green, so bigger lane
        # multiples cannot turn an ordinary push red.
        self.assertEqual(color("on pace 1.0x", 1.0), "yellow")
        self.assertEqual(color("push 1.0x", 0.85), self.mod["ANSI"]["yellow"])
        self.assertEqual(color("push 2.0x", 0.5), self.mod["ANSI"]["green"])
        p1 = style_rgb(color("push 1.0x", 0.85))
        p2 = style_rgb(color("push 2.0x", 0.5))
        self.assertGreater(p2[1], p1[1])
        self.assertGreater(p2[1], p2[0])
        # Beyond 2x the green keeps deepening instead of flatlining: a
        # 75x lane must read far greener than an ordinary 2x push.
        p75 = style_rgb(color("push 75x", 0.1))
        self.assertGreater(p75[1], p2[1])
        self.assertLess(p75[0], p2[0])
        self.assertEqual(color("2.5x fast", 2.5), "red")
        self.assertEqual(color("full headroom", 0.0),
                         self.mod["PACE_TOP_GREEN"])

    def test_wide_table_paints_push_green_and_on_pace_yellow(self):
        style_rgb = self.mod["style_rgb"]
        # A big push is deeper than the palette green; only hold is yellow.
        self.assertGreater(style_rgb(self.style_of("push 10"))[1],
                           style_rgb(self.mod["ANSI"]["green"])[1])
        self.assertEqual(self.style_of("on pace 1.2x"), self.mod["ANSI"]["yellow"])
        for style, text in PAINTED.findall(self.text):
            if "push" in text:
                self.assertNotEqual(style, self.mod["ANSI"]["red"], repr(text))

    def test_resets_column_soonest_is_red_and_latest_green(self):
        cell_duration_hours = self.mod["cell_duration_hours"]
        scale = self.mod["scale_style"]
        spans = [(line, cell_duration_hours(line)) for r in self.rows
                 for line in r["resets"]
                 if cell_duration_hours(line) is not None]
        lo = min(h for _, h in spans)
        hi = max(h for _, h in spans)
        soon_line = next(line for line, h in spans if h == lo)
        late_line = next(line for line, h in spans if h == hi)
        self.assertEqual(self.style_of(soon_line), scale(lo, lo, hi))
        self.assertEqual(self.style_of(soon_line), self.mod["ANSI"]["red"])
        self.assertEqual(self.style_of(late_line), scale(hi, lo, hi))
        self.assertEqual(self.style_of(late_line), self.mod["ANSI"]["green"])

    def test_table_alignment_is_unchanged_by_color(self):
        mono = self.mod["render_wide"](self.state, plain=False, color=False)
        colored = [PLAIN.sub("", line) for line in self.text.split("\n")]
        self.assertEqual(mono.split("\n"), colored)
        for line in colored:
            self.assertLessEqual(self.mod["dwidth"](line), 200, repr(line))

    def test_color_off_emits_no_ansi(self):
        mono = self.mod["render_wide"](self.state, plain=False, color=False)
        self.assertNotIn("\x1b[", mono)


if __name__ == "__main__":
    unittest.main()
