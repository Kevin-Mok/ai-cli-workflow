"""agy (`agy`) quota lane regressions for ai-pace."""
import contextlib
import io
import json
import os
import runpy
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"


def quota_with_agy(now):
    def resets(hours):
        return datetime.fromtimestamp(now + hours * 3600, timezone.utc).isoformat()

    return {"providers": [
        {"provider": "agy", "label": "agy", "source": "cli",
         "windows": [
             {"id": "gemini_5h", "label": "Gemini 5-hour",
              "kind": "session", "percentRemaining": 72,
              "resetsAt": resets(2), "pace": {"burnMultiple": 0.5}},
             {"id": "gemini_weekly", "label": "Gemini weekly",
              "kind": "weekly", "percentRemaining": 55,
              "resetsAt": resets(72), "pace": {"burnMultiple": 1.1}},
             {"id": "claude_gpt_5h", "label": "Claude/GPT 5-hour",
              "kind": "session", "percentRemaining": 90,
              "resetsAt": resets(3), "pace": {"burnMultiple": 0.2}},
             {"id": "claude_gpt_weekly", "label": "Claude/GPT weekly",
              "kind": "weekly", "percentRemaining": 80,
              "resetsAt": resets(96), "pace": {"burnMultiple": 0.3}},
             {"id": "gemini_argon_weekly", "label": "Gemini Argon weekly",
              "kind": "weekly", "percentRemaining": 40,
              "resetsAt": resets(120), "pace": {"burnMultiple": 0.8}},
         ]},
        {"provider": "opencode-go", "windows": [
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": resets(30 * 24), "pace": {"burnMultiple": 1.0}}]},
    ]}


def quota_with_agy_models(now):
    reset = datetime.fromtimestamp(now + 48 * 3600, timezone.utc).isoformat()
    return {"providers": [
        {"provider": "agy", "source": "cli-rpc", "windows": [
            {"id": "model:gemini-helium-high", "label": "Gemini Helium High",
             "kind": "model", "percentRemaining": 64, "resetsAt": reset},
        ]},
    ]}


def quota_without_agy():
    return {"providers": [
        {"provider": "agy", "label": "agy", "source": "unavailable",
         "windows": [], "notSetUp": True,
         "state": {"status": "unavailable",
                   "error": "agy/agy is not running"}},
        {"provider": "opencode-go", "windows": [
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": "2027-01-10T00:00:00+00:00",
             "pace": {"burnMultiple": 1.0}}]},
    ]}


class AiPaceAgyLaneTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 20, 18, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        self.tmp = tempfile.TemporaryDirectory(prefix="ai-pace-agy-test-")
        self.addCleanup(self.tmp.cleanup)
        self.env = unittest.mock.patch.dict(
            os.environ, {
                "AI_PACE_OPENCODE_DB": str(Path(self.tmp.name) / "missing.db"),
                "AI_PACE_FREE_FLASH": "off",
            })
        self.env.start()
        self.addCleanup(self.env.stop)

    def agy_lane(self, state):
        return next(l for l in state["lanes"] if l["provider"] == "agy")

    def test_agy_grouped_windows_appear_in_state_and_table(self):
        state = self.mod["build"](
            self.now, self.local, quota_with_agy(self.now),
            free_flash={"enabled": False, "reason": "test"})
        lane = self.agy_lane(state)
        self.assertTrue(lane["available"])
        windows = {w["id"]: w for w in lane["windows"]}
        self.assertEqual(set(windows), {
            "gemini_5h", "gemini_weekly", "claude_gpt_5h",
            "claude_gpt_weekly", "gemini_argon_weekly"})
        self.assertEqual(windows["gemini_5h"]["label"], "Gemini 5h")
        self.assertEqual(windows["gemini_weekly"]["label"], "Gemini 7d")
        self.assertEqual(windows["claude_gpt_5h"]["label"], "Claude/GPT 5h")
        self.assertEqual(windows["claude_gpt_weekly"]["label"], "Claude/GPT 7d")
        self.assertEqual(windows["gemini_argon_weekly"]["label"], "Argon 7d")
        self.assertEqual(windows["gemini_weekly"]["remaining_pct"], 55.0)
        self.assertEqual(self.mod["BEST_FOR"]["agy"], "Helium")
        self.assertEqual(self.mod["lane_use_now"](lane, state),
                         "gemini-helium-low")
        output = self.mod["render"](state, plain=True)
        self.assertIn("agy", output)
        self.assertIn("Helium", output)
        self.assertIn("low", output)
        self.assertNotIn("Helium worker", output)
        self.assertNotIn("helium thinking low", output)
        self.assertNotIn("gemini-helium-low", output)
        self.assertIn("Gemini 5h 72%", output)
        self.assertIn("Gemini 7d 55%", output)
        self.assertIn("Claude/GPT 5h 90%", output)
        self.assertIn("Argon 7d 40%", output)
        self.assertNotIn("THROTTLE agy", output)

    def test_early_projection_does_not_throttle_or_warn(self):
        quota = {"providers": [{"provider": "agy", "label": "agy",
            "source": "cli", "windows": [{
                "id": "gemini_weekly", "label": "Gemini weekly",
                "kind": "weekly", "percentRemaining": 96,
                "resetsAt": datetime.fromtimestamp(
                    self.now + 7 * 86400, timezone.utc).isoformat(),
                "pace": {"status": "ahead", "burnMultiple": 67.6},
            }], "quotaSemantics": {"status": "known",
                "effectiveAvailability": [{
                    "scope": "gemini", "status": "known",
                    "effectivePercentRemaining": 96,
                    "limitingWindowIds": ["gemini_weekly"],
                    "runway": {"status": "projected_exhaustion",
                               "limitingWindowId": "gemini_weekly",
                               "projectionConfidence": "early",
                               "usableRunwaySeconds": 3600},
                }]}}]}
        state = self.mod["build"](
            self.now, self.local, quota,
            free_flash={"enabled": False, "reason": "test"})
        lane = self.agy_lane(state)
        self.assertEqual(lane["status"], "ON PACE")
        self.assertFalse(lane["exhausted_before_reset"])
        self.assertAlmostEqual(lane["windows"][0]["burn_multiple"], 0.28, places=2)
        self.assertFalse(any(w.get("text", "").startswith("THROTTLE ")
                             for w in state["warnings"]))
        output = self.mod["render"](state, plain=True)
        self.assertNotIn("ease off", output)
        self.assertNotIn("THROTTLE agy", output)
        self.assertIn("push 3.6x", output)

    def test_early_weekly_burn_uses_daily_floor_for_pace(self):
        quota = {"providers": [{"provider": "agy", "label": "agy",
            "source": "cli", "windows": [{
                "id": "gemini_weekly", "label": "Gemini weekly",
                "kind": "weekly", "windowSeconds": 604800,
                "percentRemaining": 70,
                "resetsAt": datetime.fromtimestamp(
                    self.now + 7 * 86400 - 43 * 60,
                    timezone.utc).isoformat(),
                "pace": {"status": "ahead", "burnMultiple": 70.9142,
                         "projectionConfidence": "early"},
            }], "quotaSemantics": {"status": "known",
                "effectiveAvailability": [{
                    "scope": "gemini", "status": "known",
                    "effectivePercentRemaining": 70,
                    "limitingWindowIds": ["gemini_weekly"],
                    "runway": {"status": "projected_exhaustion",
                               "limitingWindowId": "gemini_weekly",
                               "projectionConfidence": "early",
                               "usableRunwaySeconds": 6000},
                }]}}]}
        state = self.mod["build"](
            self.now, self.local, quota,
            free_flash={"enabled": False, "reason": "test"})
        lane = self.agy_lane(state)
        self.assertAlmostEqual(lane["windows"][0]["burn_multiple"], 2.1, places=2)
        self.assertEqual(lane["status"], "THROTTLE")
        output = self.mod["render"](state, plain=True)
        self.assertIn("2.1x fast", output)
        self.assertNotIn("ease off", output)
        self.assertIn("Throttle", output)

    def test_model_scoped_windows_are_exposed(self):
        state = self.mod["build"](
            self.now, self.local, quota_with_agy_models(self.now),
            free_flash={"enabled": True, "reason": "test"})
        lane = self.agy_lane(state)
        windows = {w["id"]: w for w in lane["windows"]}
        self.assertEqual(set(windows), {"model:gemini-helium-high"})
        self.assertEqual(windows["model:gemini-helium-high"]["label"],
                         "Gemini Helium High")
        self.assertEqual(windows["model:gemini-helium-high"]["remaining_pct"],
                         64.0)
        self.assertIn("Gemini Helium High 64%",
                      self.mod["render"](state, plain=True))

    def test_unavailable_agy_is_hidden_and_does_not_alert(self):
        state = self.mod["build"](
            self.now, self.local, quota_without_agy(),
            free_flash={"enabled": False, "reason": "test"})
        lane = self.agy_lane(state)
        self.assertEqual(lane["windows"], [])
        self.assertEqual(lane["status"], "UNKNOWN")
        self.assertFalse(any(w.get("text", "").startswith("THROTTLE ")
                             for w in state["warnings"]))
        output = self.mod["render"](state, plain=True)
        self.assertNotIn("agy", output)
        self.assertFalse(any(l["provider"] == "agy" and l["status"] == "THROTTLE"
                             for l in state["lanes"]))

    def test_agy_lane_does_not_change_routing_roles(self):
        quota = quota_with_agy(self.now)
        state = self.mod["build"](self.now, self.local, quota,
                                  free_flash={"enabled": False,
                                              "reason": "test"})
        baseline = self.mod["build"](
            self.now, self.local,
            {"providers": [p for p in quota["providers"]
                           if p["provider"] != "agy"]},
            free_flash={"enabled": False, "reason": "test"})
        for role in ("editor", "planning", "vision", "overflow"):
            self.assertEqual(state["roles"][role], baseline["roles"][role])
        self.assertEqual(state["recommendations"], baseline["recommendations"])

    def test_json_cli_includes_agy_lane_from_quota_axi(self):
        quota = quota_with_agy(self.now)
        proc = unittest.mock.Mock(stdout=json.dumps(quota), returncode=0)
        with unittest.mock.patch.object(self.mod["subprocess"], "run",
                                        return_value=proc) as run, \
                unittest.mock.patch.object(self.mod["sys"], "argv", [
                    "ai-pace", "--at", "2026-12-20T13:00:00", "--json"]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.mod["main"]()
        self.assertTrue(run.called)
        self.assertEqual(run.call_args.args[0], ["quota-axi", "--json"])
        state = json.loads(out.getvalue())
        lane = self.agy_lane(state)
        self.assertTrue(lane["available"])
        self.assertEqual({w["id"] for w in lane["windows"]}, {
            "gemini_5h", "gemini_weekly", "claude_gpt_5h",
            "claude_gpt_weekly", "gemini_argon_weekly"})

if __name__ == "__main__":
    unittest.main()
