import importlib.machinery, importlib.util, io, json, subprocess, tempfile, time, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

BIN = Path(__file__).parents[1] / "dot_local/bin"


def load(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(BIN / f"executable_{name}"))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(m)
    return m


def review(rev, score, verdict, scope=0):
    body = (f"<!-- fm-reviewer rev={rev} -->\n**Claude Sonnet medium · Revision {rev} · {score}/10 · s**\n\n"
            + "1. [NEEDS SCOPE] x\n" * scope + f"\nVERDICT: {verdict}")
    return {"body": body}


class GauntletTest(unittest.TestCase):
    def setUp(self):
        self.m = load("fm-resume-gauntlet")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.m.LIMITS = self.root / "limits.json"

    def write(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def test_cases_need_posting_and_tex(self):
        for name, files in (("a", ("posting.txt", "resume.tex")), ("b", ("posting.txt",)),
                            ("c", ("posting.txt", "resume.tex"))):
            for f in files:
                self.write(self.root / name / f, "x")
        self.assertEqual([p.name for p in self.m.cases(self.root)], ["a", "c"])
        self.assertEqual([p.name for p in self.m.cases(self.root, {"c"})], ["c"])

    def test_run_case_parses_e2e_output_and_saves_pr_data(self):
        case, logs, out = self.root / "cases/web", self.root / "logs", self.root / "pass"
        self.write(case / "posting.txt", "p")
        self.write(case / "resume.tex", "t")
        self.write(logs / "loop/resume.tex", "final")
        self.write(logs / "loop/build/resume.pdf", "%PDF")
        calls = []

        def fake(cmd, **kw):
            calls.append(cmd)
            if cmd[0] == "fm-resume-e2e":
                text = f"PASS x\nPR: https://github.com/o/r/pull/7 (draft, kept=1)\nlogs + artifacts: {logs}\n"
                return subprocess.CompletedProcess(cmd, 0, text, "")
            return subprocess.CompletedProcess(cmd, 0, json.dumps([review(1, 6, "CHANGES")]), "")

        with mock.patch.object(self.m.subprocess, "run", fake):
            info = self.m.run_case(case, self.root / "bank.md", out)
        self.assertEqual(info, {"case": "web", "e2e_rc": 0, "pr": "https://github.com/o/r/pull/7"})
        self.assertEqual(calls[0][:6], ["fm-resume-e2e", "--loop", "--keep", "--plain", "--name", "web"])
        self.assertEqual(calls[0][-2:], ["--bank", str(self.root / "bank.md")])
        self.assertEqual(calls[1], ["gh", "api", "repos/o/r/pulls/7/reviews"])
        self.assertEqual((out / "web/loop/resume.tex").read_text(), "final")
        self.assertFalse((out / "web/loop/build/resume.pdf").exists())

    def test_rescore_scorecard_triage_and_worksheet(self):
        out = self.root / "20261217-000000-p1"
        self.write(out / "meta.json", {"label": "p1", "started": "20261217-000000", "bank_sha256": "b" * 64,
                                        "loop_sha256": "l" * 64})
        self.write(out / "a/run.json", {"case": "a", "e2e_rc": 0, "pr": "https://github.com/o/r/pull/1"})
        self.write(out / "a/reviews.json", [review(2, 8, "ACCEPT"), review(1, 6, "CHANGES", scope=2)])
        self.write(out / "a/e2e.log", "ok\n")
        self.write(out / "a/triage.json", {
            "case": "a",
            "findings": [{"category": "needs-scope", "fixable_by": "rebenchmark", "repeated": True}],
            "invented": [{"phrase": "vs. expanded navigation", "bank_hits": 0}],
            "rebenchmark": [{"bank_id": "R079-B03", "number": "70%", "question": "viewport | size"}]})
        self.write(out / "b/run.json", {"case": "b", "e2e_rc": 1, "pr": None})
        self.write(out / "b/e2e.log", "fm-resume-loop: hedge gate failed: write numbers bare; found about\n")
        prev = self.root / "prev"
        self.write(prev / "scorecard.json", {"label": "p0", "started": "s0", "mean_first": 5, "mean_last": 6,
                                             "accepted": 0, "needs_scope": 4, "failed": []})
        with redirect_stdout(io.StringIO()):
            rc = self.m.main(["--rescore", str(out), "--compare", str(prev)])
        card = json.loads((out / "scorecard.json").read_text())
        self.assertEqual(rc, 1)
        self.assertEqual((card["mean_first"], card["mean_last"], card["accepted"], card["needs_scope"],
                          card["failed"]), (6.0, 8.0, 1, 2, ["b"]))
        md = (out / "scorecard.md").read_text()
        for needle in ("| a | 6 → 8 | ACCEPT | 2 |", "hedge gate failed", "- mean_last: 6 → 8.0",
                       "1 × needs-scope · rebenchmark · repeated", "invented? a: vs. expanded navigation",
                       "budget: unknown"):
            self.assertIn(needle, md)
        sheet = (self.root / "rebenchmark-worksheet.md").read_text()
        self.assertIn("| R079-B03 | 70% | 1 | viewport / size |", sheet)

    def test_budget_pace_switches_review_to_sonnet(self):
        self.assertEqual(self.m.budget(), {"known": False})
        now = time.time()
        self.write(self.m.LIMITS, {"five_hour": {"used_percentage": 50, "resets_at": now + 4 * 3600},
                                   "seven_day": {"used_percentage": 60, "resets_at": now + 9000}})
        b = self.m.budget()
        self.assertEqual((b["pace_limit"], b["review"], b["stop"]), (30, "sonnet", False))
        self.write(self.m.LIMITS, {"five_hour": {"used_percentage": 10, "resets_at": now + 4 * 3600},
                                   "seven_day": {"used_percentage": 97, "resets_at": now + 9000}})
        b = self.m.budget()
        self.assertEqual((b["review"], b["stop"]), ("opus", True))

    def test_triage_runs_1214_per_reviewed_case_and_skips_done(self):
        out = self.root / "pass"
        self.write(out / "a/reviews.json", [])
        self.write(out / "b/reviews.json", [])
        self.write(out / "b/triage.json", {"case": "b", "findings": [], "invented": [], "rebenchmark": []})
        self.write(out / "c/run.json", {})
        calls = []

        def fake(cmd, **kw):
            calls.append((cmd, kw["cwd"]))
            Path(kw["cwd"], "triage.json").write_text("not json")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with mock.patch.object(self.m.subprocess, "run", fake):
            self.m.run_triage(out, self.root / "cases", self.root / "bank.md")
        self.assertEqual([c[1] for c in calls], [out / "a"])
        cmd = calls[0][0]
        self.assertEqual(cmd[:5], ["opencode", "run", "--archived", "-m", "opencode-go/deepseek-v4.1-flash#low"])
        self.assertIn(str(self.root / "cases/a/resume.tex"), cmd[-1])
        self.assertIn(str(self.root / "bank.md"), cmd[-1])
        self.assertEqual(self.m.triage(out)[2], ["a"])


if __name__ == "__main__":
    unittest.main()
