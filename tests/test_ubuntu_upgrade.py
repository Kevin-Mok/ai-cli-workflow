"""Exercise ubuntu-upgrade preflight, backup, inventory, sources and postflight."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

COMMAND = Path(__file__).resolve().parents[1] / "scripts/executable_ubuntu-upgrade"


class Fixture(unittest.TestCase):
    """Shared fake-command, fake-machine fixtures; no tests of its own."""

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


class UbuntuUpgradeTests(Fixture):
    """First-card behavior: preflight and postflight."""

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


class BackupInventorySourcesTests(Fixture):
    """Exercise backup, inventory, sources save and sources restore."""

    def fake_backup_pc(self, body, name="fake-backup-pc"):
        path = self.tmp / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)
        return path

    def backup_run(self, *args, **env):
        return self.invoke("backup", "--destination", str(self.dest), *args, **env)

    def test_help_names_new_commands(self):
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0)
        for word in ("backup", "inventory", "sources", "restore"):
            self.assertIn(word, result.stdout)

    def test_sources_without_subcommand_is_usage_error(self):
        result = self.invoke("sources")
        self.assertEqual(result.returncode, 2)
        self.assertIn("COMMAND", result.stderr)

    def test_backup_refuses_non_root(self):
        if os.geteuid() == 0:
            self.skipTest("running as root")
        result = self.backup_run("--json")
        self.assertEqual(result.returncode, 3)
        self.assertIn("sudo required: sudo ubuntu-upgrade backup", result.stderr)
        self.assertIsNone(json.loads(result.stdout)["bundle"])
        self.assertEqual(json.loads(result.stdout)["exit"], 3)

    def test_backup_runs_backup_pc_and_reports_bundle(self):
        argv_log = self.tmp / "argv.log"
        script = self.fake_backup_pc(
            'printf "%s\\n" "$*" > "$ARGV_LOG"\n'
            'echo "BACKUP COMPLETE: /tmp/bundle/12-31-26"')
        result = self.backup_run("--json", UBUNTU_UPGRADE_ASSUME_ROOT="1",
                                 BACKUP_PC=str(script), ARGV_LOG=str(argv_log),
                                 UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = argv_log.read_text().strip()
        self.assertEqual(
            argv, f"backup --live --source-root / --destination {self.dest}")
        payload = json.loads(result.stdout)
        self.assertEqual(payload, {"command": "backup",
                                   "bundle": "/tmp/bundle/12-31-26",
                                   "dry_run": False, "exit": 0})
        self.assertIn("BACKUP COMPLETE: /tmp/bundle/12-31-26", result.stderr)

    def test_backup_dry_run_forwards_flags_and_previews(self):
        argv_log = self.tmp / "argv.log"
        script = self.fake_backup_pc(
            'printf "%s\\n" "$*" > "$ARGV_LOG"\n'
            'echo "Dry run complete; no files or disks changed"')
        result = self.backup_run("--dry-run", "--resource-percent", "40", "--json",
                                 UBUNTU_UPGRADE_ASSUME_ROOT="1",
                                 BACKUP_PC=str(script), ARGV_LOG=str(argv_log),
                                 UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = argv_log.read_text().strip()
        self.assertTrue(argv.endswith("--destination " + str(self.dest)
                                       + " --dry-run --resource-percent 40"), argv)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["dry_run"])
        self.assertIsNone(payload["bundle"])
        self.assertEqual(payload["exit"], 0)

    def test_backup_requires_bundle_after_exit_zero(self):
        script = self.fake_backup_pc("exit 0")
        result = self.backup_run("--json", UBUNTU_UPGRADE_ASSUME_ROOT="1",
                                 BACKUP_PC=str(script),
                                 UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 3)
        self.assertIn("without a BACKUP COMPLETE line", result.stderr)
        self.assertIsNone(json.loads(result.stdout)["bundle"])

    def test_backup_forwards_child_failure(self):
        script = self.fake_backup_pc('echo "boom"; exit 1')
        result = self.backup_run("--json", UBUNTU_UPGRADE_ASSUME_ROOT="1",
                                 BACKUP_PC=str(script),
                                 UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["exit"], 1)

    def test_backup_refuses_when_preflight_fails(self):
        argv_log = self.tmp / "argv.log"
        script = self.fake_backup_pc(
            'echo "BACKUP COMPLETE: should-not-run"; touch "$ARGV_LOG"')
        result = self.backup_run("--json", UBUNTU_UPGRADE_ASSUME_ROOT="1",
                                 BACKUP_PC=str(self.tmp / "missing"),
                                 ARGV_LOG=str(argv_log),
                                 UBUNTU_UPGRADE_SPACE_BYTES="100:10")
        self.assertEqual(result.returncode, 3)
        self.assertFalse(argv_log.exists())
        self.assertEqual(json.loads(result.stdout)["exit"], 3)
        self.assertIn("backup-pc", result.stderr)

    def test_inventory_writes_files(self):
        self.fake("dpkg-query", "echo 'bash\\t5.2.21-2\\tinstall ok installed'")
        self.fake("apt-mark", "echo bash")
        self.fake("snap", "echo 'core 22 stable'")
        self.fake("uname", "echo 'Linux test 6.8.0-166'")
        self.fake("flatpak", "echo 'org.example.App 1.0'")
        self.fake("pipx", "echo 'hello 1.0'")
        output = self.tmp / "inventory"
        result = self.invoke("inventory", "--output", str(output), "--json", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["command"], "inventory")
        self.assertEqual(payload["output"], str(output))
        self.assertEqual(sorted(payload["files"]),
                         ["date.txt", "flatpak.txt", "manual.txt", "os-release.txt",
                          "packages.tsv", "pipx.txt", "snap.txt", "uname.txt"])
        self.assertIn("bash\t5.2.21-2", (output / "packages.tsv").read_text())
        self.assertEqual((output / "manual.txt").read_text().strip(), "bash")
        self.assertEqual((output / "flatpak.txt").read_text().strip(),
                         "org.example.App 1.0")
        self.assertEqual((output / "os-release.txt").read_text(),
                         self.os_release.read_text())
        self.assertRegex((output / "date.txt").read_text().strip(),
                         r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
        self.assertTrue((result.stdout + result.stderr).isascii())

    def test_inventory_optional_commands_write_empty_files(self):
        narrow = self.tmp / "narrow-bin"
        narrow.mkdir()
        (narrow / "python3").symlink_to(sys.executable)
        for name, body in (("dpkg-query", "echo 'bash 5.2 install ok installed'"),
                           ("apt-mark", "echo bash"), ("snap", "exit 0"),
                           ("uname", "echo 'Linux test 6.8.0-166'")):
            path = narrow / name
            path.write_text("#!/bin/sh\n" + body + "\n")
            path.chmod(0o755)
        output = self.tmp / "inventory"
        result = self.invoke("inventory", "--output", str(output), "--json",
                             PATH=str(narrow))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((output / "flatpak.txt").read_text(), "")
        self.assertEqual((output / "pipx.txt").read_text(), "")

    def test_inventory_reports_missing_required_command(self):
        narrow = self.tmp / "narrow-bin"
        narrow.mkdir()
        (narrow / "python3").symlink_to(sys.executable)
        result = self.invoke("inventory", "--output", str(self.tmp / "inventory"),
                             PATH=str(narrow))
        self.assertEqual(result.returncode, 3)
        self.assertIn("required command not found: dpkg-query", result.stderr)

    def sources_fixture(self, root):
        listed = root / "sources.list.d"
        listed.mkdir(parents=True, exist_ok=True)
        (root / "preferences.d").mkdir(parents=True, exist_ok=True)
        (root / "sources.list").write_text("deb http://archive.test noble main\n")
        (listed / "deadsnakes-ubuntu-ppa-noble.sources").write_text(
            "Types: deb\nURIs: http://ppa.test\nSuites: noble\nComponents: main\n")
        foo = listed / "foo.list"
        foo.write_text("deb http://x noble main # keep noble comment\n")
        foo.chmod(0o600)
        (listed / "nvidia.list").write_text("deb http://nvidia.test ubuntu2204 main\n")
        (listed / "ubuntu.sources").write_text("Types: deb\nSuites: noble\n")
        (listed / "skip.curtin.orig").write_text("x\n")
        (listed / "skip.save").write_text("x\n")
        (root / "preferences.d/pin").write_text("Package: *\nPin: release a=noble\n")
        os.symlink(foo, listed / "link.list")

    def save_snapshot(self, root, snapshot):
        result = self.invoke("sources", "save", "--output", str(snapshot), "--json",
                             UBUNTU_UPGRADE_APT_ROOT=str(root))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def refresh_ledger(self, snapshot):
        lines = []
        for path in sorted((snapshot / "apt").rglob("*")):
            if path.is_file():
                relative = path.relative_to(snapshot).as_posix()
                lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {relative}")
        (snapshot / "apt.sha256").write_text("".join(line + "\n" for line in lines))

    def test_sources_save_copies_regular_files_and_hashes(self):
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        payload = self.save_snapshot(root, snapshot)
        expected = ["apt/preferences.d/pin", "apt/sources.list",
                    "apt/sources.list.d/deadsnakes-ubuntu-ppa-noble.sources",
                    "apt/sources.list.d/foo.list", "apt/sources.list.d/nvidia.list"]
        self.assertEqual(sorted(payload["files"]), expected)
        for name in ("ubuntu.sources", "skip.curtin.orig", "skip.save", "link.list"):
            self.assertFalse((snapshot / "apt/sources.list.d" / name).exists(), name)
        ledger = (snapshot / "apt.sha256").read_text().splitlines()
        self.assertEqual(len(ledger), len(expected))
        for line in ledger:
            digest, relative = line.split("  ", 1)
            self.assertEqual(digest, hashlib.sha256(
                (snapshot / relative).read_bytes()).hexdigest())
        self.assertEqual((snapshot / "apt/sources.list.d/foo.list").stat().st_mode & 0o777,
                         0o600)

    def test_sources_restore_rewrites_and_restores(self):
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        self.save_snapshot(root, snapshot)
        shutil.copy2(root / "sources.list.d/ubuntu.sources",
                     snapshot / "apt/sources.list.d/ubuntu.sources")
        self.refresh_ledger(snapshot)
        destination = self.tmp / "dest-apt"
        listed = destination / "sources.list.d"
        listed.mkdir(parents=True)
        (listed / "deadsnakes-ubuntu-ppa-resolute.sources").write_text(
            "Suites: resolute\nX-Repo: obsolete\n")
        result = self.invoke("sources", "restore", "--snapshot", str(snapshot),
                             "--apt-root", str(destination), "--json", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["snapshot_sha256_ok"])
        self.assertFalse(payload["dry_run"])
        self.assertEqual(
            (listed / "foo.list").read_text(),
            "deb http://x resolute main # keep noble comment\n")
        self.assertEqual((listed / "foo.list").stat().st_mode & 0o777, 0o600)
        self.assertEqual(
            (listed / "deadsnakes-ubuntu-ppa-resolute.sources").read_text(),
            "Types: deb\nURIs: http://ppa.test\nSuites: resolute\nComponents: main\n")
        self.assertFalse((listed / "nvidia.list").exists())
        self.assertFalse((listed / "ubuntu.sources").exists())
        self.assertFalse((listed / "link.list").exists())
        self.assertEqual((destination / "preferences.d/pin").read_text(),
                         "Package: *\nPin: release a=noble\n")
        skipped = {item["name"]: item["pattern"] for item in payload["skipped"]}
        self.assertEqual(skipped, {"nvidia.list": "*nvidia*",
                                   "ubuntu.sources": "ubuntu.sources*"})
        self.assertEqual(payload["written"],
                         [str(listed / "deadsnakes-ubuntu-ppa-resolute.sources"),
                          str(listed / "foo.list"),
                          str(destination / "preferences.d/pin")])
        self.assertTrue((result.stdout + result.stderr).isascii())

    def test_sources_restore_checksum_mismatch_makes_no_writes(self):
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        self.save_snapshot(root, snapshot)
        (snapshot / "apt/sources.list.d/foo.list").write_text("tampered\n")
        destination = self.tmp / "dest-apt"
        result = self.invoke("sources", "restore", "--snapshot", str(snapshot),
                             "--apt-root", str(destination), "--json")
        self.assertEqual(result.returncode, 3)
        self.assertIn("checksum mismatch", result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["snapshot_sha256_ok"])
        self.assertEqual(payload["written"], [])
        self.assertFalse((destination / "sources.list.d/foo.list").exists())

    def test_sources_restore_dry_run_changes_nothing(self):
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        self.save_snapshot(root, snapshot)
        destination = self.tmp / "dest-apt"
        result = self.invoke("sources", "restore", "--snapshot", str(snapshot),
                             "--apt-root", str(destination), "--dry-run", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["dry_run"])
        self.assertEqual(payload["written"], [])
        self.assertIn("would write", result.stderr)
        self.assertIn("@@", result.stderr)
        self.assertIn("would skip nvidia.list (*nvidia*)", result.stderr)
        self.assertFalse((destination / "sources.list.d/foo.list").exists())

    def test_sources_restore_second_run_reports_unchanged(self):
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        self.save_snapshot(root, snapshot)
        destination = self.tmp / "dest-apt"
        arguments = ("sources", "restore", "--snapshot", str(snapshot),
                     "--apt-root", str(destination), "--json")
        first = self.invoke(*arguments)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.invoke(*arguments)
        self.assertEqual(second.returncode, 0, second.stderr)
        payload = json.loads(second.stdout)
        self.assertEqual(payload["written"], [])
        self.assertGreaterEqual(len(payload["unchanged"]), 3)
        self.assertEqual(sorted(payload["unchanged"]),
                         sorted(json.loads(first.stdout)["written"]))

    def test_sources_restore_requires_root_for_system_apt_root(self):
        if os.geteuid() == 0:
            self.skipTest("running as root")
        root = self.tmp / "apt-root"
        self.sources_fixture(root)
        snapshot = self.tmp / "snap"
        self.save_snapshot(root, snapshot)
        result = self.invoke("sources", "restore", "--snapshot", str(snapshot),
                             "--json", UBUNTU_UPGRADE_APT_ROOT="/etc/apt")
        self.assertEqual(result.returncode, 3)
        self.assertIn(
            f"sudo required: sudo ubuntu-upgrade sources restore --snapshot {snapshot}",
            result.stderr)
        self.assertEqual(json.loads(result.stdout)["written"], [])


if __name__ == "__main__":
    unittest.main()
