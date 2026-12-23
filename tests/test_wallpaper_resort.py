"""Regression tests for scripts/executable_wallpaper-resort."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "executable_wallpaper-resort"
WAL = {"special": {"background": "#060B12", "foreground": "#D8DADF"}}


def run(*args, cwd=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        cwd=cwd,
    )


class WallpaperResortTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.wal = self.root / "colors.json"
        self.wal.write_text(json.dumps(WAL))
        self.kitty = self.root / "kitty.conf"
        self.kitty.write_text("# palette\ninclude colors-kitty.conf\nbackground_opacity 0.7\n")

    def tearDown(self):
        self.tmp.cleanup()

    def make_image(self, relative, grey, size=(64, 64)):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", size, (grey, grey, grey)).save(path)
        return path

    def make_split(self, relative, bright, dark, bright_rows, size=(64, 64)):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        image = Image.new("RGB", size, dark)
        image.paste(bright, (0, 0, size[0], bright_rows))
        image.save(path)
        return path

    def resort(self, *args):
        return run("--root", self.root, "--pywal-colors", self.wal,
                   "--kitty-conf", self.kitty, *args)

    def test_help_names_the_typed_command(self):
        result = run("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage: wallpaper-resort", result.stdout)

    def test_unknown_flag_exits_2_and_names_it(self):
        result = self.resort("--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bogus", result.stderr)

    def test_missing_palette_exits_2_and_names_path(self):
        missing = self.root / "nope.json"
        result = run("--root", self.root, "--pywal-colors", missing, "--kitty-conf", self.kitty)
        self.assertEqual(result.returncode, 2)
        self.assertIn(str(missing), result.stderr)

    def test_missing_root_exits_2(self):
        result = run("--root", self.root / "absent", "--pywal-colors", self.wal,
                     "--kitty-conf", self.kitty)
        self.assertEqual(result.returncode, 2)
        self.assertIn("absent", result.stderr)

    def test_threshold_follows_kitty_opacity_and_pywal_colours(self):
        self.make_image("dim/editing/black.png", 0)
        self.make_image("bright/editing/white.png", 255)
        result = self.resort("--json", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertAlmostEqual(data["opacity"], 0.7)
        self.assertEqual(data["counts"], {"dark": 1, "light": 1})
        # halves of pywal fg/bg rounded by opacity: (0.0038+0.7049)/2 >= 0.7*L
        self.assertAlmostEqual(data["threshold_dominant"], 0.5, delta=0.02)
        self.assertEqual(data["wal_background"], "#060b12")
        classes = {row["original"]: row["class"] for row in data["images"]}
        self.assertEqual(classes["dim/editing/black.png"], "dark")
        self.assertEqual(classes["bright/editing/white.png"], "light")

    def test_light_cut_rises_when_transparency_makes_images_less_bright(self):
        # A solid mid-grey is light against the palette at full opacity but dark at 0.5.
        self.make_image("grey.png", 190)
        opaque = self.resort("--json", "--quiet", "--opacity", "1")
        translucent = self.resort("--json", "--quiet", "--opacity", "0.5")
        self.assertEqual(opaque.returncode, 0, opaque.stderr)
        self.assertEqual(translucent.returncode, 0, translucent.stderr)
        self.assertEqual(json.loads(opaque.stdout)["counts"], {"light": 1})
        self.assertEqual(json.loads(translucent.stdout)["counts"], {"dark": 1})
        self.assertGreater(json.loads(translucent.stdout)["threshold_dominant"],
                           json.loads(opaque.stdout)["threshold_dominant"])

    def test_plain_output_has_no_glyphs_and_json_parses(self):
        self.make_image("dim/editing/black.png", 0)
        self.make_image("bright/non-editing/white.png", 255)
        plain = self.resort("--plain", "--quiet")
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertTrue(plain.stdout.isascii(), plain.stdout)
        structured = self.resort("--json", "--quiet", "--plain")
        self.assertEqual(structured.returncode, 0, structured.stderr)
        self.assertIn("images", json.loads(structured.stdout))

    def test_bright_yellow_band_is_light_but_black_poster_with_white_logo_is_dark(self):
        yellow = self.make_split("dim/editing/yellow.png", (255, 245, 200), (0, 0, 0), 40)
        logo = self.make_split("dim/editing/logo.png", (255, 255, 255), (0, 0, 0), 6)
        result = self.resort("--json", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        classes = {row["original"]: row["class"] for row in json.loads(result.stdout)["images"]}
        self.assertEqual(classes[yellow.relative_to(self.root).as_posix()], "light")
        self.assertEqual(classes[logo.relative_to(self.root).as_posix()], "dark")

    def test_saturated_colour_uses_brightest_channel(self):
        blue = self.root / "dim/editing/blue.png"
        blue.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (64, 64), (0, 0, 255)).save(blue)
        navy = self.root / "dim/editing/navy.png"
        Image.new("RGB", (64, 64), (0, 0, 40)).save(navy)
        result = self.resort("--json", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        classes = {row["original"]: row["class"] for row in json.loads(result.stdout)["images"]}
        self.assertEqual(classes["dim/editing/blue.png"], "light")
        self.assertEqual(classes["dim/editing/navy.png"], "dark")

    def test_dry_run_moves_nothing_then_apply_and_undo_round_trip(self):
        black = self.make_image("dim/editing/a.png", 0)
        white = self.make_image("bright/editing/b.png", 255)
        plan = self.resort("--apply", "--dry-run")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertTrue(black.is_file() and white.is_file())
        self.assertFalse((self.root / "dark").exists())

        applied = self.resort("--apply", "--clean", "--json", "--quiet")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        data = json.loads(applied.stdout)
        ledger = Path(data["ledger"])
        self.assertTrue((ledger / "manifest.json").is_file())
        self.assertTrue((ledger / "moves.tsv").is_file())
        self.assertTrue((self.root / "dark/a.png").is_file())
        self.assertTrue((self.root / "light/b.png").is_file())
        self.assertFalse((self.root / "dim").exists())
        self.assertFalse((self.root / "bright").exists())

        preview = run("--undo", ledger, "--dry-run")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("2 images", preview.stdout)
        restored = run("--undo", ledger)
        self.assertEqual(restored.returncode, 0, restored.stderr)
        self.assertTrue(black.is_file() and white.is_file())
        self.assertFalse((self.root / "dark/a.png").exists())

    def test_collision_is_refused_before_any_move(self):
        (self.root / "light").mkdir()
        (self.root / "light/clash.png").mkdir()
        self.make_image("bright/editing/clash.png", 255)
        result = self.resort("--apply", "--json", "--quiet")
        self.assertEqual(result.returncode, 3)
        self.assertIn("destination already exists", result.stderr)
        self.assertIn("light/clash.png", result.stderr)
        self.assertTrue((self.root / "bright/editing/clash.png").is_file())

    def test_second_apply_is_a_no_op(self):
        self.make_image("bright/editing/b.png", 255)
        first = self.resort("--apply", "--clean", "--json", "--quiet")
        self.assertEqual(first.returncode, 0, first.stderr)
        ledgers = sorted((self.root / ".wallpaper-sort").iterdir())
        self.assertEqual(len(ledgers), 1)
        second = self.resort("--apply", "--clean", "--json", "--quiet")
        self.assertEqual(second.returncode, 0, second.stderr)
        data = json.loads(second.stdout)
        self.assertIsNone(data["ledger"])
        self.assertEqual(sorted(p.name for p in (self.root / ".wallpaper-sort").iterdir()),
                         [ledgers[0].name])
        self.assertTrue((self.root / "light/b.png").is_file())

    def test_changed_file_blocks_undo(self):
        source = self.make_image("dim/editing/a.png", 0)
        applied = self.resort("--apply", "--json", "--quiet")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        ledger = Path(json.loads(applied.stdout)["ledger"])
        moved = self.root / "dark/a.png"
        Image.new("RGB", (8, 8), (255, 255, 255)).save(moved)
        result = run("--undo", ledger)
        self.assertEqual(result.returncode, 3)
        self.assertIn("file changed", result.stderr)
        self.assertFalse(source.exists())


if __name__ == "__main__":
    unittest.main()
