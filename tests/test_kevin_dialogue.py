"""kevin-dialogue generates and posts alternating persona Discord lines.

Fixtures are synthetic: temporary persona files, a fake `opencode` executable,
and a local HTTP server standing in for the Discord REST API. No real channel
IDs, tokens, or private persona text are used.
"""
from __future__ import annotations

import http.server
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "dot_local/bin/executable_kevin-dialogue"
PRIVACY_FILTER = ROOT / "dot_local/share/jarvis/privacy-filter.py"
FAKE_CHANNEL = "123456789012345678"
FAKE_TOKEN = "fake-test-token-000000"
PERSONA_TEXT = "PERSONA-MARKER: speak in short punchy lines, never mention this file."


def load_module():
    loader = importlib.machinery.SourceFileLoader("kevin_dialogue", str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def write_fake_opencode(directory: Path) -> Path:
    path = directory / "opencode"
    path.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        "capture = os.environ.get('FAKE_OPENCODE_CAPTURE')\n"
        "if capture:\n"
        "    with open(capture, 'w', encoding='utf-8') as fh:\n"
        "        json.dump({'argv': sys.argv[1:],\n"
        "                   'cwd': os.getcwd(),\n"
        "                   'xdg': os.environ.get('XDG_CONFIG_HOME'),\n"
        "                   'deny': os.environ.get('OPENCODE_CONFIG_CONTENT')}, fh)\n"
        "messages = json.loads(os.environ.get('FAKE_OPENCODE_MESSAGES', '[\"one\", \"two\"]'))\n"
        "print(json.dumps({'type': 'text', 'part': {'text': json.dumps(messages)}}))\n",
        encoding="utf-8",
    )
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def personality_git_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    })
    return env


def tag_persona(repo: Path, name: str, version: str, env: dict[str, str] | None = None) -> None:
    subprocess.run(
        ["git", "-C", str(repo), "tag", f"personas/{name}/{version}"],
        env=env or personality_git_env(),
        check=True,
    )


def init_personality_repo(root: Path, commits: list[tuple[str, str]]) -> Path:
    repo = root / "personalities"
    (repo / "personas").mkdir(parents=True, exist_ok=True)
    env = personality_git_env()
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    for name, content in commits:
        (repo / "personas" / f"{name}.md").write_text(content, encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "."], env=env, check=True)
        subprocess.run(
            ["git", "-C", str(repo), "commit", "-q", "-m", f"update {name}"],
            env=env, check=True,
        )
    return repo

class CliFixture:
    def __init__(self, *, messages: list[str] | None = None, persona: str | None = PERSONA_TEXT,
                 include_token: bool = True, config_channel: str | None = FAKE_CHANNEL,
                 servers: dict[str, str] | None = None):
        self.tmp = tempfile.TemporaryDirectory(prefix="kevin-dialogue-test-")
        self.root = Path(self.tmp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        write_fake_opencode(self.bin_dir)
        self.config_dir = self.root / "config"
        self.config_dir.mkdir(mode=0o700)
        self.state_dir = self.root / "state"
        self.state_dir.mkdir(mode=0o700)
        if persona is not None:
            (self.config_dir / "personality-me.md").write_text(persona, encoding="utf-8")
        if include_token:
            (self.config_dir / ".env").write_text(f"DISCORD_BOT_TOKEN={FAKE_TOKEN}\n", encoding="utf-8")
        if config_channel is not None or servers is not None:
            cfg = self.config_dir / "kevin-dialogue.json"
            contents: dict[str, object] = {}
            if config_channel is not None:
                contents["channel"] = config_channel
            if servers is not None:
                contents["servers"] = servers
            cfg.write_text(json.dumps(contents), encoding="utf-8")
            cfg.chmod(0o600)
        self.env = os.environ.copy()
        self.env.update({
            "PATH": f"{self.bin_dir}{os.pathsep}{os.environ.get('PATH', '')}",
            "JARVIS_CONFIG_DIR": str(self.config_dir),
            "JARVIS_PERSONALITIES_DIR": str(self.root / "personalities"),
            "JARVIS_STATE_DIR": str(self.state_dir),
            "JARVIS_PRIVACY_FILTER": str(PRIVACY_FILTER),
            "FAKE_OPENCODE_MESSAGES": json.dumps(messages or ["one", "two", "three", "four"]),
            "HOME": str(self.root / "home"),
        })
        (self.root / "home").mkdir()

    def run(self, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        merged = self.env.copy()
        if env:
            merged.update(env)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=merged,
            text=True,
            capture_output=True,
            timeout=30,
        )

    def cleanup(self) -> None:
        self.tmp.cleanup()


class FakeDiscord:
    def __init__(self, *, rate_limit_first: bool = False):
        self.rate_limit_first = rate_limit_first
        self.requests: list[dict] = []
        self.lock = threading.Lock()
        self.counter = 0
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                body = json.loads(raw.decode("utf-8"))
                with outer.lock:
                    outer.requests.append({
                        "path": self.path,
                        "authorization": self.headers.get("Authorization"),
                        "body": body,
                    })
                    first = len(outer.requests) == 1
                if first and outer.rate_limit_first:
                    payload = json.dumps({"message": "rate limited", "retry_after": 0.01}).encode()
                    self.send_response(429)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Retry-After", "0.01")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                    return
                with outer.lock:
                    outer.counter += 1
                    payload = json.dumps({"id": f"msg-{outer.counter}"}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def base_url(self) -> str:
        host, port = self.server.server_address[:2]
        return f"http://{host}:{port}"

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


class ParsingAndFormattingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_default_topic_is_random_gen_z_meme_without_immediate_repeats(self):
        self.assertGreaterEqual(len(self.mod.DEFAULT_TOPICS), 10)
        self.assertTrue(all(isinstance(topic, str) and topic.strip() for topic in self.mod.DEFAULT_TOPICS))
        with tempfile.TemporaryDirectory(prefix="kevin-dialogue-topic-") as tmp:
            state = Path(tmp) / "state" / "default-topic.json"
            with mock.patch.object(
                self.mod.random, "choice", side_effect=lambda options: options[0]
            ) as choice:
                first = self.mod.default_topic(state)
                second = self.mod.default_topic(state)
            self.assertEqual(first, self.mod.DEFAULT_TOPICS[0])
            self.assertEqual(second, self.mod.DEFAULT_TOPICS[1])
            self.assertEqual(choice.call_count, 2)
            self.assertEqual(stat.S_IMODE(state.stat().st_mode), 0o600)
            saved = json.loads(state.read_text(encoding="utf-8"))
            self.assertEqual(saved["last"], second)
            self.assertNotIn(first, saved["remaining"])
            self.assertNotIn(second, saved["remaining"])

    def test_default_topics_span_2010_to_2026_gen_z_memes(self):
        topics = set(self.mod.DEFAULT_TOPICS)
        self.assertGreaterEqual(len(self.mod.DEFAULT_TOPICS), 40)
        self.assertEqual(len(topics), len(self.mod.DEFAULT_TOPICS))
        for expected in (
            "Doge", "Grumpy Cat", "Harambe", "The Dress", "Tide Pods",
            "Ok boomer", "Among Us", "Bernie mittens", "Skibidi Toilet",
            "brat summer", "aura points", "6-7",
        ):
            self.assertIn(expected, topics)

    def test_build_prompt_includes_persona_topics_and_count(self):
        prompt = self.mod.build_prompt(
            PERSONA_TEXT, "SECOND-PERSONA-MARKER", ["pizza", "sleep"], 5
        )
        self.assertIn("PERSONA-MARKER", prompt)
        self.assertIn("SECOND-PERSONA-MARKER", prompt)
        self.assertIn("Kevin 1 voice/style notes", prompt)
        self.assertIn("Kevin 2 voice/style notes", prompt)
        self.assertIn("pizza", prompt)
        self.assertIn("sleep", prompt)
        self.assertIn("5", prompt)
        self.assertIn("Kevin 1", prompt)
        self.assertIn("Kevin 2", prompt)
        self.assertIn("JSON", prompt)

    def test_parse_opencode_jsonl_joins_text_events(self):
        stdout = "\n".join([
            "log noise",
            json.dumps({"type": "text", "part": {"text": '["a",'}}),
            "not json",
            json.dumps({"type": "text", "text": '"b"]'}),
        ])
        self.assertEqual(self.mod.parse_opencode_jsonl(stdout), '["a","b"]')

    def test_parse_message_list_accepts_array_object_object_items_and_fences(self):
        lines = self.mod.parse_message_list('```json\n["a", "b"]\n```', 2)
        self.assertEqual(lines, ["a", "b"])
        lines = self.mod.parse_message_list('{"messages": ["x", "y"]}', 2)
        self.assertEqual(lines, ["x", "y"])
        lines = self.mod.parse_message_list(
            json.dumps([{"speaker": "Kevin 1", "text": "hi"}, {"speaker": "Kevin 2", "text": "yo"}]),
            2,
        )
        self.assertEqual(lines, ["hi", "yo"])

    def test_parse_message_list_rejects_bad_shapes_and_counts(self):
        with self.assertRaises(ValueError):
            self.mod.parse_message_list('["only-one"]', 2)
        with self.assertRaises(ValueError):
            self.mod.parse_message_list('["ok", ""]', 2)
        with self.assertRaises(ValueError):
            self.mod.parse_message_list('not json', 2)
        with self.assertRaises(ValueError):
            self.mod.parse_message_list('["ok", 3]', 2)

    def test_format_dialogue_alternates_and_replaces_model_prefixes(self):
        lines = self.mod.format_dialogue([
            "Kevin 2: wrong first",
            "  Kevin 1: still wrong  ",
            "plain third",
        ])
        self.assertEqual(lines, [
            "## 🧢 Kevin 1:\n\nwrong first",
            "## 🧢 Kevin 2:\n\nstill wrong",
            "## 🧢 Kevin 1:\n\nplain third",
        ])

    def test_speaker_labels_use_persona_names_and_disambiguate_duplicates(self):
        self.assertEqual(self.mod.speaker_labels("jarvis", "me"), ("🎩 Jarvis", "🧢 Kevin"))
        self.assertEqual(self.mod.speaker_labels("me", "leo"), ("🧢 Kevin", "🐢 Leo"))
        self.assertEqual(self.mod.speaker_labels("jarvis", "jarvis"), ("🎩 Jarvis 1", "🎩 Jarvis 2"))
        self.assertEqual(self.mod.speaker_labels("me", "me"), ("🧢 Kevin 1", "🧢 Kevin 2"))

    def test_format_dialogue_uses_selected_labels_and_strips_them(self):
        lines = self.mod.format_dialogue(
            ["Leo: wrong first", "Jarvis: still wrong", "plain third"],
            "🎩 Jarvis",
            "🐢 Leo",
        )
        self.assertEqual(lines, [
            "## 🎩 Jarvis:\n\nwrong first",
            "## 🐢 Leo:\n\nstill wrong",
            "## 🎩 Jarvis:\n\nplain third",
        ])

    def test_format_dialogue_handles_long_dialogue_split(self):
        count = 20
        lines = self.mod.format_dialogue([f"line {i}" for i in range(count)])
        self.assertEqual(lines[0], "## 🧢 Kevin 1:\n\nline 0")
        self.assertEqual(lines[1], "## 🧢 Kevin 2:\n\nline 1")
        self.assertEqual(lines[18], "## 🧢 Kevin 1:\n\nline 18")
        self.assertEqual(lines[19], "## 🧢 Kevin 2:\n\nline 19")


class CliTests(unittest.TestCase):
    def setUp(self):
        self.fixture = CliFixture()

    def tearDown(self):
        self.fixture.cleanup()

    def test_help_exits_zero(self):
        res = self.fixture.run("--help")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Usage:", res.stdout)
        self.assertIn("--messages", res.stdout)
        self.assertIn("--topic", res.stdout)

    def test_usage_validation_exits_two(self):
        cases = [
            (("--dry-run", "--topic", ""), "empty"),
            (("--dry-run", "--messages", "0", "--topic", "x"), "--messages"),
            (("--dry-run", "--messages", "101", "--topic", "x"), "--messages"),
            (("--dry-run", "--delay", "-1", "--topic", "x"), "--delay"),
            (("--dry-run", "--timeout", "0", "--topic", "x"), "--timeout"),
            (("--dry-run", "--topic", "x", "--bogus"), "--bogus"),
        ]
        for args, needle in cases:
            with self.subTest(args=args):
                res = self.fixture.run(*args)
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn(needle, res.stderr.lower())

    def test_missing_persona_fails_actionably(self):
        fixture = CliFixture(persona=None)
        try:
            res = fixture.run("--dry-run", "--messages", "2", "--topic", "x")
            self.assertEqual(res.returncode, 1)
            self.assertIn("persona", res.stderr.lower())
        finally:
            fixture.cleanup()

    def test_persona_defaults_to_personalities_checkout(self):
        fixture = CliFixture(persona=None, messages=["first bit", "second bit"])
        try:
            repo = fixture.root / "personalities"
            (repo / "personas").mkdir(parents=True)
            (repo / "personas" / "me.md").write_text(PERSONA_TEXT, encoding="utf-8")
            capture = fixture.root / "capture.json"
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x",
                env={"FAKE_OPENCODE_CAPTURE": str(capture)},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads(capture.read_text(encoding="utf-8"))
            self.assertIn(PERSONA_TEXT, " ".join(data["argv"]))
        finally:
            fixture.cleanup()

    def test_dry_run_generates_without_token_or_channel(self):
        fixture = CliFixture(include_token=False, config_channel=None,
                             messages=["first bit", "second bit", "third bit"])
        try:
            capture = fixture.root / "capture.json"
            res = fixture.run(
                "--dry-run", "--messages", "3", "--topic", "pizza", "--topic", "sleep",
                env={"FAKE_OPENCODE_CAPTURE": str(capture)},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("🎭", res.stdout)
            self.assertIn("# Topic: pizza, sleep\n\n## 🧢 Kevin 1:\n\nfirst bit", res.stdout)
            self.assertIn("## 🧢 Kevin 2:\n\nsecond bit", res.stdout)
            self.assertIn("## 🧢 Kevin 1:\n\nthird bit", res.stdout)
            self.assertIn("Dry run", res.stdout)
            captured = json.loads(capture.read_text(encoding="utf-8"))
            self.assertIn("--standalone", captured["argv"])
            self.assertIn("--archived", captured["argv"])
            self.assertNotIn("--auto", captured["argv"])
            self.assertIn("PERSONA-MARKER", " ".join(captured["argv"]))
            self.assertIn("pizza", " ".join(captured["argv"]))
            self.assertIn("sleep", " ".join(captured["argv"]))
            self.assertIn("deny", captured["deny"])
            self.assertNotEqual(captured["cwd"], str(ROOT))
            self.assertNotEqual(captured["xdg"], str(Path.home() / ".config"))
        finally:
            fixture.cleanup()

    def test_default_message_count_is_ten(self):
        fixture = CliFixture(messages=[f"line {i}" for i in range(10)])
        try:
            res = fixture.run("--dry-run", "--topic", "x", "--json", "--quiet")
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(len(payload["messages"]), 10)
            self.assertEqual(payload["messages"][0], "# Topic: x\n\n## 🧢 Kevin 1:\n\nline 0")
            self.assertEqual(payload["messages"][-1], "## 🧢 Kevin 2:\n\nline 9")
        finally:
            fixture.cleanup()

    def test_opencode_config_content_injects_selected_provider(self):
        module = load_module()
        with tempfile.TemporaryDirectory(prefix="kevin-dialogue-config-") as tmp:
            config = Path(tmp) / "opencode.json"
            config.write_text(json.dumps({
                "provider": {"custom": {"npm": "x", "options": {"baseURL": "u"}}},
            }), encoding="utf-8")
            previous = os.environ.get("OPENCODE_CONFIG")
            os.environ["OPENCODE_CONFIG"] = str(config)
            try:
                content = json.loads(module.opencode_config_content("custom/model"))
                self.assertEqual(
                    content["permissions"],
                    [{"action": "*", "resource": "*", "effect": "deny"}],
                )
                self.assertEqual(content["provider"]["custom"]["options"], {"baseURL": "u"})
                missing = json.loads(module.opencode_config_content("absent/model"))
                self.assertNotIn("provider", missing)
                self.assertEqual(
                    missing["permissions"],
                    [{"action": "*", "resource": "*", "effect": "deny"}],
                )
            finally:
                if previous is None:
                    os.environ.pop("OPENCODE_CONFIG", None)
                else:
                    os.environ["OPENCODE_CONFIG"] = previous

    def test_default_model_is_go_plus_eco_flash(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet"
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["model"], "opendesign/deepseek-v4.1-flash-eco")
        finally:
            fixture.cleanup()

    def test_no_topic_defaults_to_different_random_gen_z_memes(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            capture = fixture.root / "capture.json"
            topics = []
            for _ in range(2):
                res = fixture.run(
                    "--dry-run", "--messages", "2", "--json", "--quiet",
                    env={"FAKE_OPENCODE_CAPTURE": str(capture)},
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                payload = json.loads(res.stdout)
                self.assertEqual(len(payload["topics"]), 1)
                self.assertIn(payload["topics"][0], load_module().DEFAULT_TOPICS)
                prompt = " ".join(json.loads(capture.read_text(encoding="utf-8"))["argv"])
                self.assertIn(payload["topics"][0], prompt)
                topics.append(payload["topics"][0])
            self.assertNotEqual(topics[0], topics[1])
            state = fixture.state_dir / "kevin-dialogue-default-topic.json"
            self.assertEqual(stat.S_IMODE(state.stat().st_mode), 0o600)
        finally:
            fixture.cleanup()

    def test_explicit_topic_overrides_random_default(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "pizza", "--json", "--quiet",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(json.loads(res.stdout)["topics"], ["pizza"])
        finally:
            fixture.cleanup()

    def test_dry_run_plain_is_ascii_and_json_is_machine_readable(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            plain = fixture.run("--dry-run", "--messages", "2", "--topic", "x", "--plain", "--quiet")
            self.assertEqual(plain.returncode, 0, plain.stderr)
            self.assertTrue(plain.stdout.isascii(), plain.stdout)
            self.assertIn("# Topic: x\n\n## Kevin 1:\n\nalpha", plain.stdout)
            self.assertIn("DRY RUN", plain.stdout)

            js = fixture.run("--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet")
            self.assertEqual(js.returncode, 0, js.stderr)
            payload = json.loads(js.stdout)
            self.assertTrue(payload["dry_run"])
            self.assertEqual(payload["messages"], [
                "# Topic: x\n\n## 🧢 Kevin 1:\n\nalpha",
                "## 🧢 Kevin 2:\n\nbeta",
            ])
            self.assertEqual(payload["posted"], 0)
            self.assertEqual(payload["message_ids"], [])
            self.assertIsNone(payload["channel_id"])
        finally:
            fixture.cleanup()

    def test_selects_two_personalities_and_historical_versions(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            repo = init_personality_repo(fixture.root, [
                ("jarvis", "JARVIS-V1-MARKER"),
                ("me", "ME-V1-MARKER"),
                ("leo", "LEO-V1-MARKER"),
            ])
            update_env = personality_git_env()
            for name in ("jarvis", "me", "leo"):
                tag_persona(repo, name, "v1.0.0", update_env)
            (repo / "personas" / "jarvis.md").write_text("JARVIS-V2-MARKER", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], env=update_env, check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-q", "-m", "update jarvis"],
                env=update_env, check=True,
            )
            capture = fixture.root / "capture.json"
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet",
                "--p1", "jarvis", "--v1", "v1.0.0",
                "--personality-2", "leo", "--version-2", "v1.0.0",
                env={"FAKE_OPENCODE_CAPTURE": str(capture)},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["personality_1"], "jarvis")
            self.assertEqual(payload["version_1"], "v1.0.0")
            self.assertEqual(payload["personality_2"], "leo")
            self.assertEqual(payload["version_2"], "v1.0.0")
            self.assertEqual(payload["messages"], [
                "# Topic: x\n\n## 🎩 Jarvis:\n\nalpha",
                "## 🐢 Leo:\n\nbeta",
            ])
            prompt = " ".join(json.loads(capture.read_text(encoding="utf-8"))["argv"])
            self.assertIn("Jarvis voice/style notes", prompt)
            self.assertIn("Leo voice/style notes", prompt)
            self.assertNotIn("Kevin 1", prompt)
            self.assertIn("JARVIS-V1-MARKER", prompt)
            self.assertIn("LEO-V1-MARKER", prompt)
            self.assertNotIn("JARVIS-V2-MARKER", prompt)
        finally:
            fixture.cleanup()

    def test_defaults_me_latest_but_personality_flag_uses_checkout_latest(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            repo = init_personality_repo(fixture.root, [
                ("jarvis", "JARVIS-V1-MARKER"),
                ("me", "ME-V1-MARKER"),
            ])
            for name in ("jarvis", "me"):
                tag_persona(repo, name, "v1.0.0")
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet",
                "--p2", "jarvis",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["personality_1"], "me")
            self.assertEqual(payload["version_1"], "v1.0.0")
            self.assertEqual(payload["personality_2"], "jarvis")
            self.assertEqual(payload["version_2"], "v1.0.0")
            self.assertEqual(payload["messages"], [
                "# Topic: x\n\n## 🧢 Kevin:\n\nalpha",
                "## 🎩 Jarvis:\n\nbeta",
            ])
        finally:
            fixture.cleanup()

    def test_default_uses_latest_tagged_version_not_untagged_edits(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            repo = init_personality_repo(fixture.root, [("me", "ME-V1-MARKER")])
            tag_persona(repo, "me", "v1.0.0")
            env = personality_git_env()
            (repo / "personas" / "me.md").write_text("ME-EDITED-MARKER", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], env=env, check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-q", "-m", "edit me"],
                env=env, check=True,
            )
            capture = fixture.root / "capture.json"
            res = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet",
                env={"FAKE_OPENCODE_CAPTURE": str(capture)},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["version_1"], "v1.0.0")
            prompt = " ".join(json.loads(capture.read_text(encoding="utf-8"))["argv"])
            self.assertIn("ME-V1-MARKER", prompt)
            self.assertNotIn("ME-EDITED-MARKER", prompt)

            tag_persona(repo, "me", "v1.1.0", env)
            (repo / "personas" / "me.md").write_text("ME-AFTER-TAG-MARKER", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], env=env, check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-q", "-m", "edit after tag"],
                env=env, check=True,
            )
            capture2 = fixture.root / "capture-2.json"
            latest = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet",
                env={"FAKE_OPENCODE_CAPTURE": str(capture2)},
            )
            self.assertEqual(latest.returncode, 0, latest.stderr)
            self.assertEqual(json.loads(latest.stdout)["version_1"], "v1.1.0")
            prompt2 = " ".join(json.loads(capture2.read_text(encoding="utf-8"))["argv"])
            self.assertIn("ME-EDITED-MARKER", prompt2)
            self.assertNotIn("ME-AFTER-TAG-MARKER", prompt2)

            old = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--json", "--quiet",
                "--v1", "v1.0.0",
            )
            self.assertEqual(old.returncode, 0, old.stderr)
            self.assertEqual(json.loads(old.stdout)["version_1"], "v1.0.0")
        finally:
            fixture.cleanup()

    def test_version_errors_are_actionable(self):
        fixture = CliFixture(messages=["alpha", "beta"])
        try:
            repo = init_personality_repo(fixture.root, [("me", "ME-V1-MARKER")])
            tag_persona(repo, "me", "v1.0.0")
            bad = fixture.run("--dry-run", "--messages", "2", "--topic", "x", "--v1", "latest")
            self.assertEqual(bad.returncode, 2)
            self.assertIn("version", bad.stderr.lower())
            missing = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--p1", "me", "--v1", "v9.0.0"
            )
            self.assertEqual(missing.returncode, 1)
            self.assertIn("not found", missing.stderr.lower())

            missing_persona = fixture.run(
                "--dry-run", "--messages", "2", "--topic", "x", "--p2", "leo"
            )
            self.assertEqual(missing_persona.returncode, 1)
            self.assertIn("persona", missing_persona.stderr.lower())
        finally:
            fixture.cleanup()


class PostingTests(unittest.TestCase):
    def test_posts_in_order_from_private_config_and_retries_429(self):
        fixture = CliFixture(messages=["alpha", "beta", "gamma"])
        discord = FakeDiscord(rate_limit_first=True)
        try:
            res = fixture.run(
                "--messages", "3", "--topic", "smoke", "--delay", "0", "--json", "--quiet",
                env={"KEVIN_DIALOGUE_API_BASE": discord.base_url},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["posted"], 3)
            self.assertEqual(payload["channel_id"], FAKE_CHANNEL)
            self.assertEqual(payload["message_ids"], ["msg-1", "msg-2", "msg-3"])
            self.assertEqual(payload["messages"], [
                "# Topic: smoke\n\n## 🧢 Kevin 1:\n\nalpha",
                "## 🧢 Kevin 2:\n\nbeta",
                "## 🧢 Kevin 1:\n\ngamma",
            ])
            self.assertEqual(len(discord.requests), 4)  # one 429 retry, then 3 successes
            for req in discord.requests:
                self.assertEqual(req["path"], f"/channels/{FAKE_CHANNEL}/messages")
                self.assertEqual(req["authorization"], f"Bot {FAKE_TOKEN}")
                self.assertEqual(req["body"]["allowed_mentions"], {"parse": []})
            self.assertEqual([r["body"]["content"] for r in discord.requests], [
                "# Topic: smoke\n\n## 🧢 Kevin 1:\n\nalpha",
                "# Topic: smoke\n\n## 🧢 Kevin 1:\n\nalpha",
                "## 🧢 Kevin 2:\n\nbeta",
                "## 🧢 Kevin 1:\n\ngamma",
            ])
        finally:
            discord.close()
            fixture.cleanup()

    def test_privacy_filter_blocks_before_any_post(self):
        fixture = CliFixture(messages=["DISCORD_BOT_TOKEN=leaked-value", "safe second"])
        discord = FakeDiscord()
        try:
            res = fixture.run(
                "--messages", "2", "--topic", "secret", "--delay", "0",
                env={"KEVIN_DIALOGUE_API_BASE": discord.base_url},
            )
            self.assertEqual(res.returncode, 4)
            self.assertIn("privacy", res.stderr.lower())
            self.assertEqual(discord.requests, [])
        finally:
            discord.close()
            fixture.cleanup()

    def test_missing_channel_configuration_fails(self):
        fixture = CliFixture(config_channel=None)
        try:
            res = fixture.run("--messages", "2", "--topic", "x", "--delay", "0")
            self.assertEqual(res.returncode, 1)
            self.assertIn("channel", res.stderr.lower())
        finally:
            fixture.cleanup()

    def test_server_selects_configured_channel_and_channel_overrides(self):
        jarvis_channel = "999000111222333444"
        fixture = CliFixture(
            messages=["alpha", "beta"],
            config_channel=FAKE_CHANNEL,
            servers={"jarvis": jarvis_channel, "hevin": FAKE_CHANNEL},
        )
        discord = FakeDiscord()
        try:
            env = {"KEVIN_DIALOGUE_API_BASE": discord.base_url}
            res = fixture.run(
                "--server", "jarvis", "--messages", "2", "--topic", "smoke",
                "--delay", "0", "--json", "--quiet", env=env,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["channel_id"], jarvis_channel)
            self.assertEqual(payload["server"], "jarvis")
            self.assertTrue(all(r["path"] == f"/channels/{jarvis_channel}/messages" for r in discord.requests))

            discord.requests.clear()
            res = fixture.run(
                "--server", "hevin", "--channel", jarvis_channel,
                "--messages", "2", "--topic", "smoke", "--delay", "0", "--json", "--quiet",
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["channel_id"], jarvis_channel)
            self.assertEqual(payload["server"], "hevin")
        finally:
            discord.close()
            fixture.cleanup()

    def test_unknown_or_unconfigured_server_fails_actionably(self):
        fixture = CliFixture(servers={"hevin": FAKE_CHANNEL})
        try:
            res = fixture.run(
                "--server", "jarvis", "--messages", "2", "--topic", "x", "--delay", "0"
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("jarvis", res.stderr.lower())
            self.assertIn("hevin", res.stderr.lower())

            res = fixture.run(
                "--server", "jarvis", "--dry-run", "--messages", "2", "--topic", "x", "--quiet"
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("jarvis", res.stderr.lower())
        finally:
            fixture.cleanup()

    def test_dry_run_with_server_reports_selection_without_token_channel(self):
        fixture = CliFixture(
            messages=["one", "two"],
            include_token=False,
            config_channel=None,
            servers={"jarvis": FAKE_CHANNEL},
        )
        try:
            res = fixture.run(
                "--server", "jarvis", "--dry-run", "--messages", "2", "--topic", "x", "--json"
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertTrue(payload["dry_run"])
            self.assertEqual(payload["server"], "jarvis")
            self.assertIsNone(payload["channel_id"])
        finally:
            fixture.cleanup()


if __name__ == "__main__":
    unittest.main()
