"""Contract tests for scripts/executable_web-fps-apply."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/executable_web-fps-apply"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd=cwd)


class WebFpsApplyTest(unittest.TestCase):
    def site(self, body):
        directory = Path(tempfile.mkdtemp())
        (directory / "index.html").write_text(
            f"<!doctype html><html><body><h1>demo</h1>{body}</body></html>")
        return directory

    def test_tier_b_applies_and_is_idempotent(self):
        site = self.site("")
        first = run(str(site), "--json")
        self.assertEqual(first.returncode, 0, first.stderr)
        data = json.loads(first.stdout)
        self.assertEqual(data["tier"], "b")
        self.assertTrue((site / "web-fps-page.mjs").is_file())
        html = (site / "index.html").read_text()
        self.assertIn("<!-- web-fps:begin -->", html)
        self.assertIn("web-fps-page.mjs", html)
        self.assertNotIn("web-fps.mjs'", html)
        second = run(str(site), "--json")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(second.stdout)["status"], "already-applied")
        self.assertEqual((site / "index.html").read_text(), html)

    def test_detects_render_loop_as_tier_a(self):
        site = self.site('<canvas id="c"></canvas><script>requestAnimationFrame(()=>{})</script>')
        result = run(str(site), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["tier"], "a")
        self.assertTrue((site / "web-fps.mjs").is_file())
        self.assertTrue((site / "web-fps-site.mjs").is_file())
        self.assertIn("web-fps-site.mjs", (site / "index.html").read_text())

    def test_forced_tier_and_meter_only(self):
        site = self.site("")
        result = run(str(site), "--tier", "a", "--no-settings", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["tier"], "a")
        self.assertNotIn('<select id="web-fps-settings"', (site / "index.html").read_text())

    def test_meter_only_has_no_controller(self):
        site = self.site("")
        result = run(str(site), "--meter-only", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (site / "index.html").read_text()
        self.assertIn("meter-only", html)
        self.assertNotIn("createPagePerf", html)
        self.assertNotIn("web-fps-settings", html)
        self.assertIn(" FPS", html)

    def test_dry_run_writes_nothing(self):
        site = self.site("")
        before = (site / "index.html").read_text()
        result = run(str(site), "--dry-run", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["dry_run"])
        self.assertEqual((site / "index.html").read_text(), before)
        self.assertFalse((site / "web-fps-page.mjs").exists())

    def test_bad_inputs_exit_2(self):
        missing = run("/definitely/not/a/site")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("not a directory", missing.stderr)
        unknown = run(".", "--frobnicate")
        self.assertEqual(unknown.returncode, 2)
        self.assertIn("--frobnicate", unknown.stderr)
        no_assets = run(str(self.site("")), "--assets", "/definitely/not/assets")
        self.assertEqual(no_assets.returncode, 2)
        self.assertIn("assets not found", no_assets.stderr)

    def test_plain_output_has_no_glyphs(self):
        site = self.site("")
        result = run(str(site), "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, result.stdout.encode("ascii", "ignore").decode())
        self.assertNotIn("🎉", result.stdout)


if __name__ == "__main__":
    unittest.main()
