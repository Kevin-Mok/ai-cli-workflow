import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/executable_wifi-menu"
MOCK = """#!/usr/bin/env python3
import os
from pathlib import Path
import sys

name = Path(sys.argv[0]).name
args = sys.argv[1:]
state = Path(os.environ["TEST_DIR"])
with (state / "log").open("a") as log:
    print(name, *args, file=log)

if name == "nmtui-connect":
    sys.exit(int(os.environ.get("TEST_PICKER_EXIT", 0)))
if name == "ip":
    if args[0] == "-6":
        if "get" in args and (state / "wired").exists() and os.environ.get("TEST_WIRED_IPV6_ONLY") == "yes":
            print(f"{args[-1]} dev enp42s0")
            sys.exit(0)
        sys.exit(1 if "get" in args else 0)
    has_wifi_route = os.environ.get("TEST_WIFI_ROUTE", "yes") == "yes"
    if "show" in args:
        if has_wifi_route:
            print("default via 192.0.2.1 dev wlp41s0")
    elif (state / "wired").exists() and os.environ.get("TEST_WIRED_IPV6_ONLY") != "yes":
        print(f"{args[-1]} via 192.0.2.1 dev enp42s0")
    elif has_wifi_route and os.environ.get("TEST_WIFI_AFTER", "yes") == "yes":
        print(f"{args[-1]} via 192.0.2.1 dev wlp41s0")
    else:
        sys.exit(1)
    sys.exit(0)

if args == ["-g", "GENERAL.CONNECTION", "device", "show", "wlp41s0"]:
    print(os.environ.get("TEST_WIFI_NAME", "Phone hotspot"))
elif args == ["-g", "GENERAL.STATE", "device", "show", "enp42s0"]:
    print("100 (connected)" if (state / "wired").exists() else "30 (disconnected)")
elif args == ["-g", "WIRED-PROPERTIES.CARRIER", "device", "show", "enp42s0"]:
    print(os.environ.get("TEST_CARRIER", "on"))
elif args == ["--wait", "10", "device", "disconnect", "enp42s0"]:
    (state / "wired").unlink()
elif args == ["--wait", "10", "device", "disconnect", "wlp41s0"]:
    (state / "wifi_disconnected").touch()
elif args[:3] == ["device", "set", "enp42s0"]:
    (state / "autoconnect").write_text(args[-1])
elif args == ["--wait", "15", "connection", "up", "id",
             "netplan-enp42s0", "ifname", "enp42s0"]:
    (state / "wired").touch()
else:
    sys.exit("Unexpected call to nmcli: " + " ".join(args))
"""


class WifiMenuTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name)
        self.log = self.state / "log"
        self.wired = self.state / "wired"
        self.wired.touch()
        mock = self.state / "mock"
        mock.write_text(MOCK)
        mock.chmod(0o755)
        for name in ("nmcli", "ip", "nmtui-connect"):
            (self.state / name).symlink_to(mock)

    def run_menu(self, *args, reply="", **changes):
        return subprocess.run(
            ["bash", str(SCRIPT), "--plain", *args],
            input=reply,
            capture_output=True,
            text=True,
            timeout=10,
            env={
                **os.environ,
                "PATH": f"{self.state}:{os.environ['PATH']}",
                "TEST_DIR": str(self.state),
                **changes,
            },
        )

    def test_menu_switches_after_confirmation_and_ethernet_restores(self):
        result = self.run_menu(reply="y\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IPv4 route: wlp41s0", result.stdout)
        self.assertFalse(self.wired.exists())
        log = self.log.read_text()
        self.assertLess(log.index("nmtui-connect"), log.index("device disconnect"))

        result = self.run_menu("ethernet")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IPv4 route: enp42s0", result.stdout)
        self.assertEqual((self.state / "autoconnect").read_text(), "yes")
        self.assertTrue(self.wired.exists())
        self.assertTrue((self.state / "wifi_disconnected").exists())
        log = self.log.read_text()
        self.assertLess(log.index("connection up"), log.index("disconnect wlp41s0"))

    def test_refuses_wifi_with_no_default_route(self):
        result = self.run_menu(reply="y\n", TEST_WIFI_ROUTE="no")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Wi-Fi has no default route", result.stderr)
        self.assertTrue(self.wired.exists())
        self.assertNotIn("device disconnect", self.log.read_text())

    def test_cancel_leaves_ethernet_up(self):
        result = self.run_menu(reply="\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.wired.exists())
        self.assertNotIn("device disconnect", self.log.read_text())

    def test_route_disappearing_after_cutover_restores_ethernet(self):
        result = self.run_menu(reply="y\n", TEST_WIFI_AFTER="no")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ethernet restored", result.stderr)
        self.assertTrue(self.wired.exists())

    def test_restore_without_cable_enables_ethernet_autoconnect(self):
        self.wired.unlink()
        result = self.run_menu("ethernet", TEST_CARRIER="off")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Plug in the Ethernet cable", result.stdout)
        self.assertEqual((self.state / "autoconnect").read_text(), "yes")
        self.assertFalse(self.wired.exists())
        self.assertFalse((self.state / "wifi_disconnected").exists())

    def test_restore_keeps_wifi_if_only_wired_ipv6_returns(self):
        self.wired.unlink()
        result = self.run_menu("ethernet", TEST_WIRED_IPV6_ONLY="yes")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Kept Wi-Fi connected", result.stderr)
        self.assertFalse((self.state / "wifi_disconnected").exists())

    def test_status_only_reads_routes(self):
        result = self.run_menu("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IPv4 route: enp42s0", result.stdout)
        self.assertIn("IPv6 route: none", result.stdout)
        self.assertEqual(
            self.log.read_text().splitlines(),
            ["ip -4 route get 192.0.2.1", "ip -6 route get 2001:db8::1"],
        )


if __name__ == "__main__":
    unittest.main()
