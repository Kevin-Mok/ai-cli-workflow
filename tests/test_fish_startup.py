"""Exercise the real Fish login guard without starting a graphical server."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]


class FishStartupTests(unittest.TestCase):
    def test_startx_only_on_console_one_without_display(self):
        source = (REPO / "dot_config/fish/config.fish.tmpl").read_text()
        block = source.split("# login to X [[[ #", 1)[1].split(
            "# ]]] login to X #", 1
        )[0]
        block = "\n".join(
            line for line in block.splitlines()
            if not line.lstrip().startswith("{{")
            and not line.startswith("set -x GPG_TTY")
        )
        with tempfile.TemporaryDirectory() as directory:
            startx = Path(directory) / "startx"
            startx.write_text('#!/bin/sh\nprintf "startx:%s\\n" "$*"\n')
            startx.chmod(0o700)
            for login, display, vtnr, expected in (
                (True, ":1", None, "skipped\n"),
                (True, None, None, "skipped\n"),
                (True, None, "", "skipped\n"),
                (True, "", "1", "startx:-- -keeptty\n"),
                (True, None, "1", "startx:-- -keeptty\n"),
                (True, None, "2", "skipped\n"),
                (True, ":0", "1", "skipped\n"),
                (False, None, "1", "skipped\n"),
            ):
                with self.subTest(login=login, display=display, vtnr=vtnr):
                    env = os.environ.copy()
                    env.pop("DISPLAY", None)
                    env.pop("XDG_VTNR", None)
                    env["PATH"] = directory + os.pathsep + env["PATH"]
                    if display is not None:
                        env["DISPLAY"] = display
                    if vtnr is not None:
                        env["XDG_VTNR"] = vtnr
                    args = ["fish", "--no-config"]
                    if login:
                        args.append("--login")
                    result = subprocess.run(
                        args + ["-c", block + "\necho skipped"], env=env,
                        text=True, capture_output=True, timeout=10,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(result.stdout, expected)


class FishLastDirRestoreTests(unittest.TestCase):
    """Run the real last_dir restore block from config.fish.tmpl."""

    def block(self):
        source = (REPO / "dot_config/fish/config.fish.tmpl").read_text()
        return source.split("# last_dir restore [[[ #", 1)[1].split(
            "# ]]] last_dir restore #", 1
        )[0]

    def run_fish(self, tmp, cwd, env_extra, interactive=True, last_dir=None):
        block = self.block()
        env = {k: v for k, v in os.environ.items() if not k.startswith("KITTY_")}
        env["HOME"] = str(tmp / "home")
        env.update(env_extra)
        command = block + "\nprintf '%s' $PWD"
        if last_dir is not None:
            command = f"set -g last_dir {last_dir}\n" + command
        args = ["fish", "--no-config"]
        if interactive:
            args.append("-i")
        result = subprocess.run(
            args + ["-c", command], cwd=str(cwd), env=env,
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_restores_last_dir_for_inherited_kitty_cwd(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere",
                                {"KITTY_WINDOW_ID": "1"}, last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "last"))

    def test_restores_last_dir_in_home_without_kitty(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "home", {}, last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "last"))

    def test_tmux_cwd_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere",
                                {"KITTY_WINDOW_ID": "1", "TMUX": "/tmp/tmux"},
                                last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "elsewhere"))

    def test_tmux_binding_restores_last_dir_inside_tmux(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere",
                                {"KITTY_WINDOW_ID": "1", "TMUX": "/tmp/tmux",
                                 "FISH_RESTORE_LAST_DIR": "1"},
                                last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "last"))

    def test_tmux_bindings_export_the_restore_marker(self):
        conf = (REPO / "dot_tmux.conf").read_text()
        for binding in ("M-w new-window", "M-Enter split-window -h",
                        "v split-window -v"):
            with self.subTest(binding=binding):
                lines = [line for line in conf.splitlines()
                         if binding in line]
                self.assertTrue(lines, binding)
                for line in lines:
                    self.assertIn("FISH_RESTORE_LAST_DIR=1", line)

    def test_explicit_launch_outside_home_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere", {}, last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "elsewhere"))

    def test_non_interactive_shell_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            (tmp / "last").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere",
                                {"KITTY_WINDOW_ID": "1"},
                                interactive=False, last_dir=tmp / "last")
            self.assertEqual(got, str(tmp / "elsewhere"))

    def test_missing_last_dir_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            (tmp / "home").mkdir()
            (tmp / "elsewhere").mkdir()
            got = self.run_fish(tmp, tmp / "elsewhere",
                                {"KITTY_WINDOW_ID": "1"},
                                last_dir=tmp / "gone")
            self.assertEqual(got, str(tmp / "elsewhere"))


if __name__ == "__main__":
    unittest.main()
