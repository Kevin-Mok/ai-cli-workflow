"""Regression tests for scripts/executable_ai-setup-post."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "executable_ai-setup-post"

FIXTURE = {
    "opendesign": {
        "model": "opendesign/deepseek-v4.1-flash-eco",
        "concurrency": 20,
        "eco_pool_7d_usd": 74.0,
        "spend_7d_usd": 2.5,
    },
    "free_pool": {"remaining_tokens": 12_600_000},
    "zen_free": {"limits": {"context": 200000, "output": 32000}},
    "kimi_bench": {"plans": {"go_plus": {"windows": {"7d": {"token_headroom_m": 92.9}}}}},
    "lanes": [
        {"provider": "claude", "status": "USE NOW (EXPIRING)",
         "windows": [{"label": "7d", "remaining_pct": 78.0, "resets_in": "in 2d 7h",
                      "sustain_pct_day": 33.7, "burn_multiple": 0.4792, "days_left": 2.3}]},
        {"provider": "opendesign", "status": "SURPLUS",
         "windows": [{"label": "7d", "remaining_pct": 96.0, "resets_in": "in 5d 9h",
                      "sustain_pct_day": 13.7, "burn_multiple": 0.042, "days_left": 5.4}]},
        {"provider": "opencode-go", "status": "THROTTLE",
         "windows": [{"label": "30d", "remaining_pct": 18.0, "resets_in": "in 21d 3h",
                      "sustain_pct_day": 0.85, "burn_multiple": 2.57, "days_left": 21.1}]},
    ],
}


def load_module():
    spec = importlib.util.spec_from_loader(
        "ai_setup_post", importlib.machinery.SourceFileLoader("ai_setup_post", str(SCRIPT))
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_push_multiple_is_inverse_of_burn(self):
        info = self.mod.summary(FIXTURE, "go_plus")
        opus = next(lane for lane in info["lanes"] if lane["provider"] == "claude")
        self.assertAlmostEqual(opus["multiple"], 1 / 0.4792, places=1)

    def test_throttled_lanes_detected(self):
        info = self.mod.summary(FIXTURE, "go_plus")
        self.assertEqual(info["throttled"], ["ds-1214 (paid)"])

    def test_summary_reads_pool_and_headroom(self):
        info = self.mod.summary(FIXTURE, "go_plus")
        self.assertEqual(info["pool_7d"], 74.0)
        self.assertEqual(info["headroom_m"], 92.9)
        self.assertEqual(info["ctx"], 200000)


class RenderTests(unittest.TestCase):
    def test_render_contains_headings_and_plain_has_no_emoji(self):
        mod = load_module()
        info = mod.summary(FIXTURE, "go_plus")
        post = mod.render(info, emoji=True)
        self.assertIn("## \u26a1 AI setup update", post)
        self.assertIn("Push **2.1x**", post)
        plain = mod.render(info, emoji=False)
        self.assertNotIn("\u26a1", plain)
        self.assertIn("Live quota audit", plain)


class CliTests(unittest.TestCase):
    def run_script(self, *args: str):
        return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True)

    def test_help_exits_zero(self):
        proc = self.run_script("--help")
        self.assertEqual(proc.returncode, 0)
        # The installed name is what users type; the stored file name must not
        # leak into usage or examples.
        self.assertTrue(proc.stdout.startswith("usage: ai-setup-post"))
        self.assertNotIn("executable_ai-setup-post", proc.stdout)

    def test_missing_file_exits_two(self):
        proc = self.run_script("--from-file", "/nonexistent/nope.json")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("cannot read", proc.stderr)
        self.assertIn("/nonexistent/nope.json", proc.stderr)

    def test_malformed_file_exits_two(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write("{not json")
        proc = self.run_script("--from-file", fh.name)
        self.assertEqual(proc.returncode, 2)
        self.assertIn(fh.name, proc.stderr)

    def test_plain_output_is_glyph_free(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(FIXTURE, fh)
        proc = self.run_script("--from-file", fh.name, "--plain")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.isascii(), proc.stdout)

    def test_json_output_parses(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(FIXTURE, fh)
        proc = self.run_script("--from-file", fh.name, "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("lanes", json.loads(proc.stdout))

    def test_from_file_renders_post(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(FIXTURE, fh)
        proc = self.run_script("--from-file", fh.name)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("1214-eco capacity", proc.stdout)


if __name__ == "__main__":
    unittest.main()
