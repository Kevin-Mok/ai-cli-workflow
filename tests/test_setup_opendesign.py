"""OpenDesign Go-Plus setup script regressions."""
import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/setup-opendesign.sh"
FAKE_OPENCODE = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$HOME/opencode-calls.log"
case "$1" in
  service)
    ;;
  models)
    if [ "${2:-}" = "opendesign" ]; then
      echo "USAGE: opencode models [flags]"
    else
      echo "opendesign/deepseek-v4.1-flash-eco"
      echo "opendesign/deepseek-v4.1-flash"
    fi
    ;;
  --standalone)
    if [ "${2:-}" = "run" ]; then
      echo "GO-CHECK-218"
    else
      echo "opendesign/deepseek-v4.1-flash-eco"
      echo "opendesign/deepseek-v4.1-flash"
    fi
    ;;
  run)
    echo "GO-CHECK-218"
    ;;
esac
exit 0
"""


class SetupOpenDesignScriptTest(unittest.TestCase):
    KEY = "sk-amr-testkey"

    def make_home(self, config):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        (home / ".config/opencode").mkdir(parents=True)
        (home / ".config/opencode/opencode.json").write_text(
            json.dumps(config, indent=2) + "\n")
        (home / ".bashrc").write_text("# existing bashrc\n")
        (home / ".zshrc").write_text("# existing zshrc\n")
        (home / ".config/fish").mkdir(parents=True)
        (home / ".config/fish/config.fish").write_text(
            "# existing fish config\n")
        bin_dir = home / "bin"
        bin_dir.mkdir()
        fake = bin_dir / "opencode"
        fake.write_text(FAKE_OPENCODE)
        fake.chmod(0o755)
        env = dict(os.environ)
        env["HOME"] = str(home)
        env["PATH"] = "%s:%s" % (bin_dir, os.environ.get("PATH", ""))
        env.pop("OPENCODE_CONFIG", None)
        return home, env

    def run_script(self, home, env, key_input):
        proc = subprocess.run(
            ["bash", str(SCRIPT)], input=key_input, text=True,
            capture_output=True, env=env, timeout=30)
        return proc

    def base_config(self):
        return {
            "$schema": "https://opencode.ai/config.json",
            "model": "opencode-go/deepseek-v4.1-flash",
            "small_model": "opencode-go/deepseek-v4.1-flash",
            "agents": {"general": {"model": "opencode-go/deepseek-v4.1-flash"}},
            "provider": {"opencode-go": {"models": {
                "deepseek-v4.1-flash": {"limit": {"context": 128000}}},
            }},
        }

    def test_v1_setup_stores_key_securely_merges_provider_and_runs_checks(self):
        config = self.base_config()
        home, env = self.make_home(config)
        proc = self.run_script(home, env, self.KEY + "\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        combined = proc.stdout + proc.stderr
        self.assertIn(self.KEY[:6] + "..." + self.KEY[-4:], proc.stdout)
        self.assertNotIn(self.KEY, combined)
        env_file = home / ".config/opencode/.env.local"
        self.assertTrue(env_file.is_file())
        self.assertEqual(stat.S_IMODE(env_file.stat().st_mode), 0o600)
        env_text = env_file.read_text()
        self.assertIn(self.KEY, env_text)
        self.assertIn("OPENDESIGN_API_KEY", env_text)
        for rc in (home / ".bashrc", home / ".zshrc"):
            text = rc.read_text()
            lines = [line for line in text.splitlines()
                     if ".config/opencode/.env.local" in line]
            self.assertEqual(len(lines), 1)
            self.assertIn('[ -f "$HOME/.config/opencode/.env.local" ]', text)
        fish_text = (home / ".config/fish/config.fish").read_text()
        self.assertEqual(
            fish_text.count('.config/opencode/.env.local'), 2)
        self.assertIn('    source "$HOME/.config/opencode/.env.local"',
                      fish_text)

        cfg_path = home / ".config/opencode/opencode.json"
        merged_text = cfg_path.read_text()
        self.assertNotIn(self.KEY, merged_text)
        merged = json.loads(merged_text)
        self.assertEqual(merged["model"], config["model"])
        self.assertEqual(merged["small_model"], config["small_model"])
        self.assertEqual(merged["agents"], config["agents"])
        provider = merged["provider"]["opendesign"]
        self.assertEqual(provider["npm"],
                         "@opencode/ai/providers/openai-compatible")
        self.assertEqual(provider["options"]["baseURL"],
                         "https://amr-link.open-design.ai/v1")
        self.assertEqual(provider["options"]["apiKey"],
                         "{env:OPENDESIGN_API_KEY}")
        self.assertEqual(
            provider["models"]["deepseek-v4.1-flash-eco"]["name"],
            "DeepSeek V4.1 Flash Eco (Go-Plus)")
        self.assertEqual(
            provider["models"]["deepseek-v4.1-flash"]["name"],
            "DeepSeek V4.1 Flash (Go-Plus)")

        backups = list(cfg_path.parent.glob("opencode.json.bak.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text()), config)
        calls = (home / "opencode-calls.log").read_text().splitlines()
        self.assertIn("service restart", calls)
        self.assertIn("models", calls)
        self.assertNotIn("models opendesign", calls)
        self.assertLess(calls.index("service restart"), calls.index(
            "run -m opendesign/deepseek-v4.1-flash-eco "
            "Reply with only GO-CHECK-218. Do not use tools."))

    def test_v1_setup_is_idempotent_on_second_run(self):
        home, env = self.make_home(self.base_config())
        first = self.run_script(home, env, self.KEY + "\n")
        self.assertEqual(first.returncode, 0, first.stderr)
        cfg_path = home / ".config/opencode/opencode.json"
        env_path = home / ".config/opencode/.env.local"
        cfg_before = json.loads(cfg_path.read_text())
        env_before = env_path.read_text()
        key_lines_before = [line for line in env_before.splitlines()
                            if "OPENDESIGN_API_KEY" in line]
        self.assertEqual(len(key_lines_before), 1)

        second = self.run_script(home, env, self.KEY + "\n")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(cfg_path.read_text()), cfg_before)
        key_lines_after = [line for line in env_path.read_text().splitlines()
                           if "OPENDESIGN_API_KEY" in line]
        self.assertEqual(key_lines_after, key_lines_before)
        for rc in (home / ".bashrc", home / ".zshrc"):
            lines = [line for line in rc.read_text().splitlines()
                     if ".config/opencode/.env.local" in line]
            self.assertEqual(len(lines), 1)
        self.assertEqual(
            (home / ".config/fish/config.fish").read_text().count(
                ".config/opencode/.env.local"), 2)

    def test_v2_setup_uses_env_array_and_preserves_model(self):
        config = {
            "$schema": "https://opencode.ai/config.json",
            "model": "opencode-go/deepseek-v4.1-flash",
            "providers": {"opencode-go": {"models": {}}},
        }
        home, env = self.make_home(config)
        proc = self.run_script(home, env, self.KEY + "\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        cfg_path = home / ".config/opencode/opencode.json"
        raw = cfg_path.read_text()
        self.assertNotIn(self.KEY, raw)
        merged = json.loads(raw)
        self.assertEqual(merged["model"], config["model"])
        provider = merged["providers"]["opendesign"]
        self.assertEqual(provider["env"], ["OPENDESIGN_API_KEY"])
        self.assertEqual(provider["settings"]["baseURL"],
                         "https://amr-link.open-design.ai/v1")
        self.assertEqual(
            provider["models"]["deepseek-v4.1-flash-eco"]["name"],
            "DeepSeek V4.1 Flash Eco (Go-Plus)")

    def test_empty_key_is_rejected_without_writing_files(self):
        config = self.base_config()
        home, env = self.make_home(config)
        proc = self.run_script(home, env, "\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("cannot be empty", proc.stderr)
        self.assertFalse((home / ".config/opencode/.env.local").exists())
        cfg_path = home / ".config/opencode/opencode.json"
        self.assertEqual(json.loads(cfg_path.read_text()), config)
        self.assertEqual(list(cfg_path.parent.glob("opencode.json.bak.*")), [])
        self.assertEqual((home / ".bashrc").read_text(), "# existing bashrc\n")
        self.assertEqual((home / ".zshrc").read_text(), "# existing zshrc\n")
        self.assertEqual((home / ".config/fish/config.fish").read_text(),
                         "# existing fish config\n")

    def test_failed_smoke_test_keeps_default_model_and_returns_nonzero(self):
        config = self.base_config()
        home, env = self.make_home(config)
        fake = home / "bin/opencode"
        fake.write_text(FAKE_OPENCODE.replace(
            '    echo "GO-CHECK-218"\n', '    echo "WRONG"\n    exit 1\n'))
        proc = self.run_script(home, env, self.KEY + "\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("live smoke test failed", proc.stderr)
        merged = json.loads(
            (home / ".config/opencode/opencode.json").read_text())
        self.assertEqual(merged["model"], config["model"])
        self.assertEqual(merged["small_model"], config["small_model"])

    def test_stale_background_service_retries_smoke_with_standalone(self):
        config = self.base_config()
        home, env = self.make_home(config)
        fake = home / "bin/opencode"
        fake.write_text(FAKE_OPENCODE.replace(
            '  run)\n    echo "GO-CHECK-218"\n    ;;',
            '  run)\n    echo "Error: [code=missing_api_key] missing or '
            'invalid authorization header" >&2\n    exit 1\n    ;;'))
        proc = self.run_script(home, env, self.KEY + "\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("GO-CHECK-218", proc.stdout)
        self.assertIn("retrying with --standalone", proc.stderr)
        calls = (home / "opencode-calls.log").read_text().splitlines()
        self.assertIn(
            "--standalone run -m opendesign/deepseek-v4.1-flash-eco "
            "Reply with only GO-CHECK-218. Do not use tools.", calls)
        merged = json.loads(
            (home / ".config/opencode/opencode.json").read_text())
        self.assertEqual(merged["model"], config["model"])

    def test_script_syntax_and_no_literal_secret_placeholder(self):
        proc = subprocess.run(["bash", "-n", str(SCRIPT)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = SCRIPT.read_text()
        self.assertIn("read -rsp", text)
        self.assertIn("OPENDESIGN_API_KEY", text)
        self.assertIn("{env:OPENDESIGN_API_KEY}", text)
        self.assertIn("opencode service restart", text)
        self.assertIn("opencode models", text)
        self.assertIn("opencode --standalone run -m", text)
        self.assertIn(
            "Reply with only GO-CHECK-218. Do not use tools.", text)
        self.assertNotIn("sk-amr-", text.replace("sk-amr-...", ""))


if __name__ == "__main__":
    unittest.main()
