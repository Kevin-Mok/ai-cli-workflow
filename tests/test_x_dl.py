"""x-dl flag parsing, run against stub yt-dlp and mountpoint."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "executable_x-dl"
URL = "https://x.com/someone/status/123"
SUFFIX = "%(playlist_index&-{}|)s.%(ext)s"


class XDlTest(unittest.TestCase):
    def run_x_dl(self, *args, mounted=True):
        with tempfile.TemporaryDirectory() as tmp:
            stubs = {"yt-dlp": "printf '%s\\n' \"$@\"", "mountpoint": f"exit {0 if mounted else 1}",
                     "video-srt": "exit 0"}
            for name, body in stubs.items():
                stub = Path(tmp) / name
                stub.write_text(f"#!/bin/sh\n{body}\n")
                stub.chmod(0o755)
            env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}"}
            return subprocess.run(["bash", str(SCRIPT), *args], env=env, capture_output=True, text=True)

    def yt_args(self, *args, **kwargs):
        result = self.run_x_dl(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = result.stdout.splitlines()
        return argv[argv.index("-P") + 1], argv[argv.index("-o") + 1], argv[-1]

    def test_defaults(self):
        self.assertEqual(self.yt_args(URL),
                         ("/mnt/usb-8tb/twitter", "%(uploader_id)s-%(id)s.%(ext)s", URL))

    def test_immediately_generates_srt_after_move(self):
        result = self.run_x_dl(URL)
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = result.stdout.splitlines()
        self.assertEqual(argv[argv.index("--exec") + 1],
                         "after_move:video-srt {} || video-srt -d cpu {}")

    def test_name_and_dir_in_any_order(self):
        for args in (["-n", "clip", "-d", "/x", URL], [URL, "--name", "clip", "-o", "/x"]):
            self.assertEqual(self.yt_args(*args, mounted=False), ("/x", "clip" + SUFFIX, URL))

    def test_percent_in_name_is_literal(self):
        self.assertEqual(self.yt_args("-n", "100%", URL)[1], "100%%" + SUFFIX)

    def test_errors(self):
        for args in ([], [URL, "-n"], [URL, "-d", ""], ["-n", "a/b", URL],
                     ["-z", URL], [URL, "/x"], ["https://example.com"]):
            self.assertEqual(self.run_x_dl(*args).returncode, 1, args)
        self.assertIn("not mounted", self.run_x_dl(URL, mounted=False).stderr)

    def test_help(self):
        result = self.run_x_dl("-h")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: x-dl", result.stdout)


if __name__ == "__main__":
    unittest.main()
