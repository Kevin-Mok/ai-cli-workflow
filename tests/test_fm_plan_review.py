import importlib.machinery, importlib.util, io, os, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).parents[1] / "dot_local/bin/executable_fm-plan-review"
loader = importlib.machinery.SourceFileLoader("fm_plan_review", str(SCRIPT))
m = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(m)


def run(args, returncode=0):
    calls = []

    def fake(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, returncode, "ok\n", "warn\n" if returncode else "")

    with mock.patch.object(m.subprocess, "run", fake), \
         mock.patch.object(m.shutil, "which", return_value="/usr/bin/claude"), \
         mock.patch.object(sys, "argv", ["x", "--prompt", "p", *args]), \
         redirect_stdout(io.StringIO()) as out:
        m.main()
    return calls, out.getvalue()


class PlanReviewTest(unittest.TestCase):
    def file(self, data):
        f = tempfile.NamedTemporaryFile(delete=False); f.write(data); f.close()
        self.addCleanup(os.unlink, f.name); return f.name

    def test_flat_rate_claude_cli_defaults_and_text_file(self):
        path = self.file(b"EVIDENCE\n")
        calls, out = run(["--file", path])
        cmd = calls[0]
        self.assertEqual(cmd[:8], ["claude", "--model", "sonnet", "--effort", "medium", "--tools", "Read", "--print"])
        self.assertEqual(cmd[-2], "--")
        self.assertIn("EVIDENCE", cmd[-1])
        self.assertIn("READ-ONLY", cmd[-1])
        self.assertEqual(out, "ok\n")

    def test_image_uses_read_tool_and_add_dir(self):
        path = self.file(b"\x89PNG\r\n\x1a\nabc")
        calls, _ = run(["--image", path])
        cmd = calls[0]
        self.assertIn("--add-dir", cmd)
        self.assertIn(os.path.dirname(os.path.abspath(path)), cmd)
        self.assertIn(os.path.abspath(path), cmd[-1])

    def test_rejects_large_file_and_non_image(self):
        for args in (["--file", self.file(b"a" * 200_001)],
                     ["--image", self.file(b"not an image")]):
            with self.assertRaises(SystemExit):
                run(args)

    def test_claude_failure_exits(self):
        with self.assertRaises(SystemExit):
            run([], returncode=1)

    def test_no_api_client_code(self):
        text = SCRIPT.read_text()
        for needle in ("urllib", "GEMINI", "ANTHROPIC_FABLE", "api.anthropic", "googleapis"):
            self.assertNotIn(needle, text)


if __name__ == "__main__":
    unittest.main()
