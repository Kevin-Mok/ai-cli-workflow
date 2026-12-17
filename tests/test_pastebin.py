"""Tests for the pastebin CLI upload script."""

import importlib.machinery
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dot_local/bin/executable_pastebin"


def load_module():
    loader = importlib.machinery.SourceFileLoader("pastebin_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class PastebinCliTest(unittest.TestCase):
    def test_infer_syntax_and_multipart_body(self):
        mod = load_module()
        self.assertEqual(mod.infer_syntax("notes.md"), "md")
        self.assertEqual(mod.infer_syntax("run.py"), "python")
        self.assertEqual(mod.infer_syntax("data.bin"), "text")
        body, boundary = mod.build_dpaste_body("# Title\nhello", "md", 30)
        self.assertIn(("name=\"content\"").encode(), body)
        self.assertIn(b"# Title\nhello", body)
        self.assertIn(b'name="syntax"\r\n\r\nmd\r\n', body)
        self.assertIn(b'name="expiry_days"\r\n\r\n30\r\n', body)
        self.assertTrue(body.startswith(("--" + boundary).encode()))
        self.assertTrue(body.endswith(("--" + boundary + "--\r\n").encode()))

    def test_upload_dpaste_returns_url(self):
        mod = load_module()
        with mock.patch.object(mod, "_post", return_value=(201, "https://dpaste.com/ABC123\n")):
            self.assertEqual(mod.upload_dpaste("hi", "text", 30), "https://dpaste.com/ABC123.txt")

    def test_upload_falls_back_to_cnet(self):
        mod = load_module()
        with mock.patch.object(mod, "upload_dpaste", side_effect=RuntimeError("down")), \
                mock.patch.object(mod, "_post", return_value=(200, "https://paste.c-net.org/Test")):
            url, service = mod.upload("hi", "text", 30)
        self.assertEqual((url, service), ("https://paste.c-net.org/Test", "paste.c-net.org"))

    def test_missing_file_error_respects_plain(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "/nonexistent/file.md", "--plain"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stderr.isascii())
        self.assertIn("Cannot read input", result.stderr)
        decorated = subprocess.run(
            [sys.executable, str(SCRIPT), "/nonexistent/file.md"],
            capture_output=True, text=True,
            env={k: v for k, v in os.environ.items() if k != "CLI_PLAIN"},
        )
        self.assertEqual(decorated.returncode, 1)
        self.assertTrue(decorated.stderr.startswith("❌ "))

    def test_main_uploads_file_and_plain_prints_url_only(self):
        mod = load_module()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "note.md")
            path.write_text("# Hello\n")
            with mock.patch.object(mod, "upload", return_value=("https://dpaste.com/X", "dpaste.com")):
                stdout = io.StringIO()
                with mock.patch.object(sys, "stdout", stdout):
                    self.assertEqual(mod.main([str(path), "--plain"]), 0)
                self.assertEqual(stdout.getvalue().strip(), "https://dpaste.com/X")
                self.assertTrue(mod.infer_syntax(str(path)) == "md")


if __name__ == "__main__":
    unittest.main()
