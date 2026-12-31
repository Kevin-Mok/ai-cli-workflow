"""Exercise ubuntu-upgrade preflight and postflight with fake commands."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

COMMAND = Path(__file__).resolve().parents[1] / "scripts/executable_ubuntu-upgrade"


class UbuntuUpgradeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.dest = self.tmp / "backup"
        self.dest.mkdir()
        self.os_release = self.tmp / "os-release"
        self.os_release.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="24.04"\n')
        self.mountinfo = self.tmp / "mountinfo"
        self.mountinfo.write_text("")
        self.apt_root = self.tmp / "apt"
        (self.apt_root / "sources.list.d").mkdir(parents=True)
        (self.apt_root / "sources.list.d/foo.list").write_text("deb http://example.test noble main\n")
        (self.apt_root / "sources.list.d/ubuntu.sources").write_text("Suites: noble\n")
        self.reboot = self.tmp / "reboot-required"
        self.login_rescue = self.tmp / "login-rescue"
        self.login_rescue.write_text("#!/bin/sh\n")
        self.login_rescue.chmod(0o755)
        self.backup_pc = self.tmp / "backup-pc"
        self.backup_pc.write_text("#!/bin/sh\n")
        self.backup_pc.chmod(0o755)
        self.fake("findmnt", "\n".join([
            "for last; do :; done",
            f'if [ "$last" = "{self.dest}" ]; then echo "/dev/sdz1 ext4 rw"; exit 0; fi',
            'if [ "$last" = "/home" ]; then echo "/dev/nvme0n1p3 ext4 rw"; exit 0; fi',
            'echo "/dev/nvme0n1p2 ext4 rw"',
        ]))
        self.fake("lsblk", """for last; do :; done
case "$last" in
  /dev/sdz1) echo sdz ;;
  *) echo nvme0n1 ;;
esac""")
        self.fake("apt", "exit 0")
        self.fake("do-release-upgrade", "echo \"New release '26.04.1 LTS' available.\"")
        self.fake("nvidia-smi", "exit 0")
        self.fake("systemctl", """if [ "$1" = is-active ]; then echo active; exit 0; fi
exit 0""")
        self.fake("pgrep", "exit 0")
        self.fake("snap", "exit 0")

    def fake(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)
        return path

    def env(self, **extra):
        result = dict(os.environ)
        result.update(
            HOME=str(self.home),
            PATH=f"{self.bin}:{os.environ['PATH']}",
            UBUNTU_UPGRADE_OS_RELEASE=str(self.os_release),
            UBUNTU_UPGRADE_APT_ROOT=str(self.apt_root),
            UBUNTU_UPGRADE_MOUNTINFO=str(self.mountinfo),
            UBUNTU_UPGRADE_REBOOT_REQUIRED=str(self.reboot),
            UBUNTU_UPGRADE_LOGIN_RESCUE=str(self.login_rescue),
            BACKUP_PC=str(self.backup_pc),
        )
        result.pop("CLI_PLAIN", None)
        result.update(extra)
        return result

    def invoke(self, *args, **extra):
        return subprocess.run([COMMAND, *args], env=self.env(**extra),
                              capture_output=True, text=True, timeout=30)

    def backup(self, *args, **env):
        return self.invoke("preflight", "--stage", "backup", "--destination",
                           str(self.dest), *args, **env)

    def test_help_and_usage_errors(self):
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0)
        for word in ("ubuntu-upgrade", "preflight", "postflight"):
            self.assertIn(word, result.stdout)
        result = self.invoke("--bad")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bad", result.stderr)
        result = self.invoke("preflight")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--stage", result.stderr)
        result = self.invoke("preflight", "--stage", "nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("nope", result.stderr)

    def test_preflight_backup_ready(self):
        result = self.backup("--json", "--plain", UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["command"], "preflight")
        self.assertEqual(payload["stage"], "backup")
        self.assertTrue(payload["ready"])
        self.assertEqual(payload["problems"], [])
        self.assertEqual(payload["release"], "24.04")
        self.assertEqual(payload["destination"], str(self.dest))
        self.assertTrue((result.stdout + result.stderr).isascii())

    def test_preflight_backup_accepts_global_flags_after_subcommand(self):
        result = self.invoke("preflight", "--stage", "backup", "--destination", str(self.dest),
                             "--json", "--quiet", UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stderr)
        self.assertTrue(json.loads(result.stdout)["ready"])

    def test_preflight_backup_reports_stale_fuse_mount(self):
        self.mountinfo.write_text(
            "36 25 0:32 / /mnt/pixel-9 rw,nosuid,nodev,relatime - fuse.jmtpfs jmtpfs rw,user_id=1000\n")
        result = self.backup("--json", UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 3)
        problems = json.loads(result.stdout)["problems"]
        self.assertTrue(any("/mnt/pixel-9" in problem and "fusermount3 -u /mnt/pixel-9" in problem
                            for problem in problems), problems)

    def test_preflight_backup_reports_tight_space(self):
        result = self.backup("--json", UBUNTU_UPGRADE_SPACE_BYTES="10:20")
        self.assertEqual(result.returncode, 3)
        self.assertFalse(json.loads(result.stdout)["ready"])
        self.assertIn("free 10 bytes", json.loads(result.stdout)["problems"][0])

    def test_preflight_backup_reports_wrong_release(self):
        self.os_release.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="26.04"\n')
        result = self.backup("--json", UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 3)
        problems = json.loads(result.stdout)["problems"]
        self.assertIn("source release is 26.04, expected 24.04", problems)
        self.assertEqual(json.loads(result.stdout)["release"], "26.04")

    def test_preflight_backup_requires_backup_pc(self):
        result = self.backup("--json", UBUNTU_UPGRADE_SPACE_BYTES="100:10",
                             BACKUP_PC=str(self.tmp / "missing"))
        self.assertEqual(result.returncode, 3)
        self.assertIn("backup-pc", "\n".join(json.loads(result.stdout)["problems"]))

    def test_preflight_upgrade_ready(self):
        bundle = self.dest / "12-31-26"
        bundle.mkdir()
        (bundle / "COMPLETE").write_text("ok\n")
        result = self.invoke("preflight", "--stage", "upgrade", "--destination", str(self.dest),
                             "--json", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ready"])
        self.assertEqual(payload["problems"], [])
        self.assertTrue((result.stdout + result.stderr).isascii())

    def test_preflight_upgrade_reports_blockers(self):
        bundle = self.dest / "12-31-26"
        bundle.mkdir()
        (bundle / "COMPLETE").write_text("ok\n")

        def check(*extra):
            return self.invoke("preflight", "--stage", "upgrade", "--destination",
                               str(self.dest), "--json", *extra)

        self.fake("apt", 'echo "libfoo/now 2 amd64 [upgradable from: 1.0]"; exit 0')
        result = check()
        self.assertEqual(result.returncode, 3)
        self.assertIn("upgradable", json.loads(result.stdout)["problems"][0])
        self.fake("apt", "exit 0")

        self.reboot.write_text("pending\n")
        result = check()
        self.assertEqual(result.returncode, 3)
        self.assertIn("reboot", "\n".join(json.loads(result.stdout)["problems"]))
        self.reboot.unlink()

        self.fake("do-release-upgrade", "echo no release here; exit 1")
        result = check()
        self.assertEqual(result.returncode, 3)
        self.assertIn("26.04", json.loads(result.stdout)["problems"][0])
        self.fake("do-release-upgrade", "echo \"New release '26.04.1 LTS' available.\"")

        (bundle / "COMPLETE").unlink()
        result = check()
        self.assertEqual(result.returncode, 3)
        self.assertIn("no completed bundle", json.loads(result.stdout)["problems"][0])

    def test_postflight_ready(self):
        self.os_release.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="26.04"\n')
        result = self.invoke("postflight", "--expect", "26.04", "--json", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["command"], "postflight")
        self.assertTrue(payload["ready"])
        self.assertEqual(sorted(payload["checks"]),
                         ["gdm3", "i3", "login_rescue", "nvidia", "release", "snap", "sources"])
        for name, item in payload["checks"].items():
            self.assertTrue(item["ok"], name)
            self.assertTrue(item["detail"])
            self.assertEqual(sorted(item), ["detail", "ok"])
        self.assertTrue((result.stdout + result.stderr).isascii())

    def test_postflight_reports_failures(self):
        self.fake("nvidia-smi", "exit 1")
        result = self.invoke("postflight", "--json", "--quiet")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertFalse(json.loads(result.stdout)["ready"])
        self.assertFalse(json.loads(result.stdout)["checks"]["nvidia"]["ok"])
        self.assertFalse(json.loads(result.stdout)["checks"]["release"]["ok"])

    def test_postflight_sources_check_lists_disabled(self):
        self.os_release.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="26.04"\n')
        (self.apt_root / "sources.list.d/foo.list").write_text(
            "deb http://example.test resolute main\n# disabled on upgrade to resolute\n")
        result = self.invoke("postflight", "--expect", "26.04", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        sources = json.loads(result.stdout)["checks"]["sources"]
        self.assertTrue(sources["ok"])
        self.assertIn("foo.list", sources["detail"])

    def test_postflight_survives_missing_command(self):
        self.os_release.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="26.04"\n')
        empty = self.tmp / "empty-bin"
        empty.mkdir()
        (empty / "python3").symlink_to(sys.executable)
        env = self.env()
        env["PATH"] = str(empty)
        result = subprocess.run([COMMAND, "postflight", "--expect", "26.04", "--json"],
                                env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 3)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(json.loads(result.stdout)["ready"])


if __name__ == "__main__":
    unittest.main()
