import base64, importlib.machinery, importlib.util, io, json, os, subprocess, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

BIN = Path(__file__).parents[1] / "dot_local/bin"
REPO_DIR = os.environ.get("JOB_SEARCH_REPO", "")
FIXTURES = Path(REPO_DIR or "/nonexistent") / "test/fixtures/pheedloop-49014"
HEAD = "c" * 40


def load(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(BIN / f"executable_{name}"))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(m)
    return m


class Fake:
    """Stands in for gh, the author model, LaTeX and the Claude reviewer."""

    def __init__(self, comments, reviews, verdict="CHANGES", pages=1, text="resume text"):
        self.comments, self.reviews, self.verdict, self.pages = list(comments), list(reviews), verdict, pages
        self.text = text
        self.posted, self.puts, self.put_paths, self.authored = [], [], [], 0
        self.models, self.attached = [], []

    def __call__(self, cmd, **kw):
        out = ""
        if cmd[0] == "gh":
            out = self.gh(cmd, kw.get("input"))
        elif cmd[0] == self.m_attach:
            out = self.attach(cmd)
        elif cmd[0] == "fm-model-router":
            self.authored += 1
            self.models.append("router")
            Path(kw["cwd"], "answers.md").write_text("1. Added a baseline qualifier.\n")
        elif cmd[0] == "opencode":
            self.authored += 1
            self.models.append(cmd[cmd.index("-m") + 1])
            tex = Path(kw["cwd"], "resume.tex")
            tex.write_text(tex.read_text() + f"% edit {self.authored}\n")
            Path(kw["cwd"], "answers.md").write_text("1. Added a baseline qualifier.\n")
        elif cmd[0] == "pdflatex":
            build = Path(kw["cwd"], "build")
            (build / "resume.pdf").write_bytes(b"%PDF")
        elif cmd[0] == "pdfinfo":
            out = f"Pages: {self.pages}\n"
        elif cmd[0] == "pdftoppm":
            Path(cmd[-1] + ".png").write_bytes(b"\x89PNG")
        elif cmd[0] == "pdftotext":
            Path(cmd[-1]).write_text(self.text)
        elif cmd[0] == "fm-plan-review":
            assert "--mode" not in cmd, cmd
            out = f"Score: 8/10 · fine\n\n1. Point.\n\nVERDICT: {self.verdict}\n"
        else:
            raise AssertionError(cmd)
        return subprocess.CompletedProcess(cmd, 0, out, "")

    m_attach = None  # set to the module's GH_ATTACH so the fake can tell it from plain gh

    def attach(self, cmd):
        """`gh pr comment --attach`: post the body with a user-attachments URL in place of the file name."""
        name = Path(cmd[cmd.index("--attach") + 1].split("#")[0]).name
        body = Path(cmd[cmd.index("--body-file") + 1]).read_text().replace(f"({name})", f"(https://github.com/user-attachments/assets/{name[:-4]})")
        self.attached.append((cmd, body))
        self.comments.append({"body": body})
        return f"https://github.com/o/r/pull/26#issuecomment-{len(self.comments)}\n"

    def gh(self, cmd, data):
        path = next(a for a in cmd if a.startswith("repos/"))
        body = json.loads(data) if data else None
        if body is None:
            if "/issues/comments/" in path:
                return json.dumps(self.comments[int(path.rsplit("/", 1)[1]) - 1])
            if path.endswith("/comments"):
                return "".join(json.dumps(c) + "\n" for c in self.comments)
            if path.endswith("/reviews"):
                return "".join(json.dumps(r) + "\n" for r in self.reviews)
            if path.endswith("/files"):
                return json.dumps({"filename": "review-cases/pheedloop-recruiter-loop.md"}) + "\n"
            if "/contents/" in path:
                return json.dumps({"sha": "old", "content": base64.b64encode(b"# loop\n").decode()})
            return json.dumps({"head": {"sha": HEAD, "ref": "fm/x"}})
        if "/contents/" in path:
            self.puts.append(body)
            self.put_paths.append(path)
            return json.dumps({"commit": {"sha": HEAD}})
        self.posted.append((path, body))
        (self.reviews if path.endswith("/reviews") else self.comments).append(body)
        return "{}"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.state = self.work / "state.json"

    def run_loop(self, fake, *args):
        with mock.patch.object(self.m.subprocess, "run", fake), redirect_stdout(io.StringIO()) as out, \
             redirect_stderr(io.StringIO()):
            rc = self.m.main(["--repo", "o/r", "--pr", "26", "--workdir", str(self.work),
                              "--state", str(self.state), *args])
        return rc, out.getvalue()


@unittest.skipUnless(REPO_DIR and FIXTURES.is_dir(), "set JOB_SEARCH_REPO to the private job-search checkout")
class PheedLoopReplayTest(Base):
    def setUp(self):
        super().setUp()
        self.m = load("fm-resume-loop")
        self.comments = json.loads((FIXTURES / "comments.json").read_text())
        self.reviews = json.loads((FIXTURES / "reviews.json").read_text())
        (self.work / "resume.tex").write_bytes((FIXTURES / "resume.tex").read_bytes())
        (self.work / "posting.txt").write_bytes((FIXTURES / "posting.txt").read_bytes())
        (self.work / "bank.md").write_text("R1\n")

    def fake(self, **kw):
        return Fake(self.comments, self.reviews, **kw)

    def test_history_markers_and_routing(self):
        marks = [self.m.marker(b) for b in self.comments + self.reviews]
        self.assertEqual(marks, [("author", 11), ("author", 12), ("reviewer", 11), ("reviewer", 12), ("reviewer", 13)])
        self.assertEqual(self.m.next_step(self.comments + self.reviews)[:2], ("author", 14))
        self.assertEqual(self.m.next_step(self.comments)[:2], ("reviewer", 12))

    def test_dry_run_writes_nothing(self):
        fake = self.fake()
        rc, out = self.run_loop(fake, "--dry-run")
        self.assertEqual((rc, fake.posted, fake.puts, fake.authored), (0, [], [], 0))
        self.assertIn("author revision 14", out)
        self.assertFalse(self.state.exists())

    def test_accept_stops_loop_and_pins_head(self):
        fake = self.fake(verdict="ACCEPT")
        self.assertEqual(self.run_loop(fake)[0], 0)
        self.assertEqual([p.rsplit("/", 1)[1] for p, _ in fake.posted], ["comments", "reviews"])
        self.assertTrue(fake.posted[0][1]["body"].startswith("<!-- fm-author rev=14 -->"))
        self.assertIn("1. Added a baseline qualifier.", fake.posted[0][1]["body"])
        review = fake.posted[1][1]
        self.assertEqual((review["commit_id"], review["event"]), (HEAD, "COMMENT"))
        self.assertTrue(review["body"].startswith("<!-- fm-reviewer rev=14 -->\n**Claude Sonnet medium · Revision 14 · 8/10 · fine**"))
        self.assertNotIn("resume text", json.dumps([b for _, b in fake.posted]))

    def test_author_model_uses_1214_without_router(self):
        fake = self.fake(verdict="ACCEPT")
        self.assertEqual(self.run_loop(fake, "--author-model", "opencode-go/deepseek-v4.1-flash#low")[0], 0)
        self.assertEqual(fake.models, ["opencode-go/deepseek-v4.1-flash#low"])

    def test_attach_previews_posts_user_attachments_image_per_revision(self):
        fake = self.fake(verdict="CHANGES")
        fake.m_attach = self.m.GH_ATTACH
        self.assertEqual(self.run_loop(fake, "--rounds", "2", "--attach-previews")[0], 3)
        self.assertEqual([p for p in fake.put_paths if "/previews/" in p], [])
        self.assertEqual(len(fake.attached), 2)
        for rev, (cmd, body) in zip((14, 15), fake.attached):
            self.assertEqual(cmd[:3], [self.m.GH_ATTACH, "pr", "comment"])
            self.assertIn(f"![Revision {rev} preview](https://github.com/user-attachments/assets/rev-{rev})", body)
            self.assertIn(f"<!-- fm-author rev={rev} -->", body)
            self.assertTrue((self.work / "previews" / f"rev-{rev}.png").is_file())

    def test_round_cap_holds_and_persists(self):
        fake = self.fake()
        self.assertEqual(self.run_loop(fake, "--rounds", "2")[0], 3)
        self.assertEqual((fake.authored, len(fake.posted)), (2, 4))
        self.assertEqual(self.run_loop(fake, "--rounds", "2")[0], 3)
        self.assertEqual(len(fake.posted), 4)

    def test_two_page_resume_posts_nothing_and_restores_source(self):
        fake = self.fake(pages=2)
        before = (self.work / "resume.tex").read_bytes()
        self.assertEqual(self.run_loop(fake)[0], 1)
        self.assertEqual((fake.posted, fake.puts), ([], []))
        self.assertEqual((self.work / "resume.tex").read_bytes(), before)

    def test_hedged_number_fails_build_and_restores_source(self):
        fake = self.fake(text="cut load time by about 85%")
        before = (self.work / "resume.tex").read_bytes()
        self.assertEqual(self.run_loop(fake)[0], 1)
        self.assertEqual((fake.posted, fake.puts), ([], []))
        self.assertEqual((self.work / "resume.tex").read_bytes(), before)

    def test_hedge_pattern_and_prompts(self):
        for hedged in ("about 85%", "~85%", "∼85%", "roughly 60%", "approx. 70%", "approximately 9",
                       "nearly 90%", "around 3 services", "questions about totals"):
            self.assertTrue(self.m.HEDGE.search(hedged), hedged)
        for clean in ("cut load time by 85%", "around the clock", "Aboutface", "roughly-cut"):
            self.assertIsNone(self.m.HEDGE.search(clean), clean)
        self.assertIn('never use the word "about"', self.m.AUTHOR_PROMPT)
        self.assertIn('Never suggest "about"', self.m.REVIEW_ASK)

    def test_review_body_has_screenshot_and_formatted_tex_diff(self):
        fake = self.fake()
        fake.m_attach = self.m.GH_ATTACH
        self.run_loop(fake, "--attach-previews", "--author-model", "m", "--rounds", "2")
        reviews = [b["body"] for p, b in fake.posted if p.endswith("/reviews")]
        self.assertTrue(reviews)
        for body in reviews:
            self.assertRegex(body, r"!\[Revision \d+ full page\]\(https://github.com/user-attachments/assets/rev-\d+\)")
            self.assertIn("<details><summary>resume.tex changes", body)
            self.assertIn("```diff\n", body)
        self.assertIn("+% edit 1", "\n".join(reviews))
        self.assertNotIn(self.m.EVIDENCE, (self.work / "review.md").read_text())

    def test_replayed_delivery_runs_once(self):
        fake = self.fake()
        self.run_loop(fake, "--rounds", "1", "--delivery", "d1")
        rc, out = self.run_loop(fake, "--rounds", "9", "--delivery", "d1")
        self.assertEqual((rc, len(fake.posted)), (0, 2))
        self.assertIn("already handled", out)

    def test_unmarked_pr_needs_start(self):
        fake = Fake([], [], verdict="ACCEPT")
        self.assertEqual((self.run_loop(fake)[0], fake.posted), (0, []))
        self.assertEqual(self.run_loop(fake, "--start")[0], 0)
        self.assertEqual(fake.authored, 0)
        self.assertEqual(len(fake.posted), 2)


class WebhookTest(unittest.TestCase):
    def test_feedback_runs_driver_not_firstmate(self):
        m = load("fm-pr-comment-webhook")
        payload = {"action": "created", "issue": {"number": 26, "pull_request": {}},
                   "comment": {"body": "tighten bullet 2", "user": {"login": "k"}}}
        args = mock.Mock(repo="o/r")
        with mock.patch.object(m.subprocess, "run") as run, redirect_stdout(io.StringIO()):
            run.return_value = subprocess.CompletedProcess([], 0, "", "")
            m.note(args, "issue_comment", "d1", payload)
        self.assertEqual(run.call_args.args[0], ["fm-resume-loop", "--repo", "o/r", "--pr", "26",
                                                 "--delivery", "d1", "--feedback", "tighten bullet 2"])


if __name__ == "__main__":
    unittest.main()
