import importlib.machinery, importlib.util, io, json, os, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).parents[1] / "dot_local/bin/executable_fm-plan-review"
loader = importlib.machinery.SourceFileLoader("fm_plan_review", str(SCRIPT))
m = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(m)

class Reply(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): pass

def run(args, finish="STOP"):
    sent = []
    def fake(req, timeout):
        sent.append(json.loads(req.data))
        return Reply(json.dumps({"candidates": [{"finishReason": finish,
            "content": {"parts": [{"text": "ok"}]}}]}).encode())
    with mock.patch.object(m, "load_keys"), mock.patch.object(m.urllib.request, "urlopen", fake), \
         mock.patch.dict(os.environ, {"GEMINI_API_KEY": "k"}), \
         mock.patch.object(sys, "argv", ["x", "--prompt", "p", *args]), redirect_stdout(io.StringIO()):
        m.main()
    return sent

class PlanReviewTest(unittest.TestCase):
    def file(self, data):
        f = tempfile.NamedTemporaryFile(delete=False); f.write(data); f.close()
        self.addCleanup(os.unlink, f.name); return f.name

    def test_output_cap_and_image(self):
        body = run(["--image", self.file(b"\x89PNG\r\n\x1a\nabc")])[0]
        self.assertEqual(body["generationConfig"]["maxOutputTokens"], 8192)
        self.assertEqual(body["contents"][0]["parts"][1]["inlineData"]["mimeType"], "image/png")

    def test_rejects_large_file_non_image_and_fable_image(self):
        for args in (["--file", self.file(b"a" * 200_001)],
                     ["--image", self.file(b"not an image")],
                     ["--mode", "fable", "--image", self.file(b"\xff\xd8\xffabc")]):
            with self.assertRaises(SystemExit): run(args)

    def test_truncated_reply_fails(self):
        with self.assertRaises(SystemExit): run([], finish="MAX_TOKENS")

if __name__ == "__main__":
    unittest.main()
