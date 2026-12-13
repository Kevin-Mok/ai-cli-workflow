"""Exercise i3 login placement on an isolated X display with xterm fixtures."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest


CONFIG = Path(__file__).resolve().parents[1] / "dot_config/i3/config.tmpl"


@unittest.skipUnless(
    all(shutil.which(tool) for tool in ("xvfb-run", "xauth", "i3", "i3-msg", "xterm")),
    "requires xvfb-run, xauth, i3, i3-msg, and xterm",
)
class LoginWorkspacesTest(unittest.TestCase):
    def test_startup_preserves_labels_and_routes_windows(self):
        source = CONFIG.read_text()
        labels = dict(re.findall(r'^set \$ws(\d+) "([^"]+)"$', source, re.M))
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            socket = directory / "i3.sock"
            config = directory / "config"
            config.write_text(
                f"ipc-socket {socket}\n"
                + "bindsym Mod1+2 workspace $ws2\n"
                + "bindsym Mod1+1 workspace $ws1\n"
                + "\n".join(
                    line for line in source.splitlines()
                    if line.startswith(("set $ws", "set $browser ", "assign "))
                    or (line.startswith("exec ") and any(
                        token in line for token in ("$browser", "vesktop", "i3-msg workspace")
                    ))
                )
                + "\n"
            )
            for command, wm_class in (("google-chrome", "Google-chrome"), ("vesktop", "vesktop")):
                shim = directory / command
                shim.write_text(f'#!/bin/sh\nexec xterm -class {wm_class} -name "$0.fixture"\n')
                shim.chmod(0o700)
            env = {
                **os.environ,
                "PATH": f"{directory}:{os.environ['PATH']}",
                "I3SOCK": str(socket),
                "XDG_RUNTIME_DIR": root,
            }
            with subprocess.Popen(
                ["xvfb-run", "-a", "i3", "-c", str(config)],
                env=env, start_new_session=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            ) as session:
                try:
                    self.wait_until(socket.is_socket)
                    self.wait_until(lambda: {"Google-chrome", "vesktop"} <= self.windows(env).keys())
                    expected = {"Google-chrome": labels["3"], "vesktop": labels["6"]}
                    self.assertEqual(self.windows(env), expected)
                    for name, wm_class, workspace in (
                        ("other", "Other", "1"),
                        ("firefox", "firefox", "3"),
                        ("brave", "Brave-browser", "3"),
                        ("discord", "discord", "6"),
                        ("speechnotes.co__dictate", "google-chrome", "1"),
                    ):
                        self.ipc(env, "command", f"exec --no-startup-id xterm -name {name} -class {wm_class}")
                        self.wait_until(lambda: wm_class in self.windows(env))
                        expected[wm_class] = labels[workspace]
                    self.assertEqual(self.windows(env), expected)
                    self.assertSetEqual(
                        {ws["name"] for ws in self.ipc(env, "get_workspaces")},
                        {labels["1"], labels["3"], labels["6"]},
                    )
                    self.ipc(env, "command", f'workspace "{labels["2"]}"')
                    self.ipc(env, "command", "exec --no-startup-id xterm -class Manual")
                    self.wait_until(lambda: "Manual" in self.windows(env))
                    self.assertEqual(self.windows(env)["Manual"], labels["2"])
                finally:
                    if socket.is_socket():
                        subprocess.run(["i3-msg", "exit"], env=env, capture_output=True, timeout=3)
                    try:
                        session.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        session.terminate()

    @staticmethod
    def wait_until(predicate):
        deadline = time.monotonic() + 5
        while not predicate():
            if time.monotonic() >= deadline:
                raise AssertionError("timed out waiting for isolated i3")
            time.sleep(0.05)

    @staticmethod
    def ipc(env, kind, *args):
        return json.loads(subprocess.check_output(["i3-msg", "-t", kind, *args], env=env))

    def windows(self, env):
        def visit(node, workspace):
            if node["type"] == "workspace":
                workspace = node["name"]
            if node.get("window_properties", {}).get("class"):
                yield node["window_properties"]["class"], workspace
            for child in node["nodes"] + node["floating_nodes"]:
                yield from visit(child, workspace)

        return dict(visit(self.ipc(env, "get_tree"), None))
