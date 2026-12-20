"""Exercise the Kitty/fish terminal-open watchdog with disposable processes."""

import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest


REPO = Path(__file__).resolve().parents[1]
WATCHDOG = REPO / "scripts/executable_terminal-watchdog"


FAKE_KITTY = r"""
import ctypes
import os
import subprocess
import sys
import time

ctypes.CDLL(None).prctl(15, b"kitty", 0, 0, 0)
# argv: command...
child = subprocess.Popen(sys.argv[1:], env=os.environ.copy())
print(child.pid, flush=True)
while True:
    if child.poll() is not None:
        break
    time.sleep(0.05)
sys.exit(0)
"""


class TerminalWatchdogTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.runtime = self.tmp / "runtime"
        self.runtime.mkdir()
        self.fake_kitty = self.tmp / "fake-kitty.py"
        self.fake_kitty.write_text(FAKE_KITTY)
        self.processes = []

    def tearDown(self):
        for process in reversed(self.processes):
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=2)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()

    def wait_for_file(self, path, timeout=5):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if path.exists():
                return path.read_text().strip()
            time.sleep(0.02)
        self.fail(f"timed out waiting for {path}")

    def start_watchdog(self):
        process = subprocess.Popen(
            [
                sys.executable, str(WATCHDOG), "watch",
                "--timeout", "0.6", "--interval", "0.05", "--grace", "0.2",
            ],
            env=os.environ | {"XDG_RUNTIME_DIR": str(self.runtime)},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True,
        )
        self.processes.append(process)
        if not WATCHDOG.exists():
            self.fail("terminal watchdog script missing")
        # Give the watcher one baseline scan before opening the fake terminal.
        time.sleep(0.25)
        self.assertIsNone(process.poll(), process.stderr.read() if process.poll() is not None else "")
        return process

    def open_fake_terminal(self, command):
        env = os.environ | {
            "KITTY_WINDOW_ID": "1",
            "KITTY_PID": "1",
            "XDG_RUNTIME_DIR": str(self.runtime),
        }
        process = subprocess.Popen(
            [sys.executable, str(self.fake_kitty), *command],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, start_new_session=True,
        )
        self.processes.append(process)
        child_pid = int(process.stdout.readline().strip())
        return process, child_pid

    def process_alive(self, pid):
        try:
            return Path(f"/proc/{pid}/stat").read_text().split()[2] != "Z"
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            return False

    def wait_dead(self, pid, timeout=4):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not self.process_alive(pid):
                return
            time.sleep(0.05)
        self.fail(f"pid {pid} still alive")

    def test_hung_fish_and_slow_child_are_killed_after_deadline(self):
        watchdog = self.start_watchdog()
        child_file = self.tmp / "slow-child.pid"
        _, fish_pid = self.open_fake_terminal(
            [
                "fish", "--no-config", "-c",
                f"sh -c 'trap \"\" TERM; sleep 30' & echo $last_pid > {child_file}; wait",
            ]
        )
        slow_pid = int(self.wait_for_file(child_file))
        self.assertTrue(self.process_alive(fish_pid))
        self.assertTrue(self.process_alive(slow_pid))
        self.wait_dead(fish_pid)
        self.wait_dead(slow_pid)
        watchdog.terminate()
        stdout, stderr = watchdog.communicate(timeout=3)
        self.assertIn(str(fish_pid), stdout + stderr)

    def test_ready_terminal_is_not_killed(self):
        watchdog = self.start_watchdog()
        ready_dir = self.runtime / "terminal-watchdog" / "ready"
        child_file = self.tmp / "ready-child.pid"
        _, fish_pid = self.open_fake_terminal(
            [
                "fish", "--no-config", "-c",
                f"mkdir -p {ready_dir}; printf '%s\\n' $fish_pid > {ready_dir}/$fish_pid; "
                f"sleep 30 & echo $last_pid > {child_file}; wait",
            ]
        )
        slow_pid = int(self.wait_for_file(child_file))
        time.sleep(1.2)
        self.assertTrue(self.process_alive(fish_pid))
        self.assertTrue(self.process_alive(slow_pid))
        watchdog.terminate()
        watchdog.communicate(timeout=3)

    def test_existing_fish_at_service_start_is_ignored(self):
        env = os.environ | {
            "KITTY_WINDOW_ID": "1",
            "KITTY_PID": "1",
            "XDG_RUNTIME_DIR": str(self.runtime),
        }
        fake = subprocess.Popen(
            [sys.executable, str(self.fake_kitty), "fish", "--no-config", "-c", "sleep 30"],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, start_new_session=True,
        )
        self.processes.append(fake)
        fish_pid = int(fake.stdout.readline().strip())
        watchdog = self.start_watchdog()
        time.sleep(1.2)
        self.assertTrue(self.process_alive(fish_pid))
        watchdog.terminate()
        watchdog.communicate(timeout=3)


if __name__ == "__main__":
    unittest.main()
