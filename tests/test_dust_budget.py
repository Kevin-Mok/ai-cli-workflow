"""CLI checks for Fortnite Infinite season budgets."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import io
import os
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch


COMMAND = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_dust-budget"


def budget(*args, as_of="2026-11-25"):
    return subprocess.run(
        [sys.executable, str(COMMAND), *args, "--as-of", as_of, "--plain"],
        env={**os.environ, "TZ": "Pacific/Kiritimati"},
        capture_output=True,
        text=True,
    )


class DustBudgetTest(unittest.TestCase):
    def test_infinite_kills_reaches_40_with_whole_daily_targets(self):
        result = budget("--kills", "35", as_of="2027-03-01")
        self.assertEqual(self.rows(result), [
            ["2027-03-01", "2", "37"],
            ["2027-03-02", "2", "39"],
            ["2027-03-03", "1", "40"],
        ])
        self.assertIn("Infinite Kills: 35 of 40", result.stdout)

    def test_kills_at_or_above_goal_need_no_more(self):
        for current in ("40", "42"):
            with self.subTest(current=current):
                result = budget("-k", current, as_of="2027-03-03")
                self.assertEqual(self.rows(result), [["2027-03-03", "0", current]])
                self.assertIn(f"Infinite Kills: {current} of 40\n   Goal reached.", result.stdout)

    def test_summary_shows_kill_rate_without_daily_rows(self):
        result = budget("--kills", "7", "--summary", as_of="2026-12-08")
        self.assertEqual(self.rows(result), [])
        self.assertIn("Infinite Kills: 7 of 40", result.stdout)
        self.assertIn("13 days ahead of pace (season target: 0.45/day).", result.stdout)
        self.assertIn("Averaging 2.33 kills/day. About 14 days to goal.", result.stdout)
        self.assertIn("33 to go. Aim for 1 kill every 2.6 days (0.38/day).", result.stdout)
        self.assertNotIn("Kills total", result.stdout)

    def test_kill_pace_handles_behind_and_on_pace(self):
        behind = budget("-k", "35", "--summary", as_of="2027-03-02")
        self.assertIn("9 days behind pace", behind.stdout)
        self.assertIn("5 to go. Aim for 2.50 kills/day (1 every 9.6 hours).", behind.stdout)
        on_pace = budget("-k", "0", "--summary", as_of="2026-12-05")
        self.assertIn("On pace (season target: 0.45/day).", on_pace.stdout)
        self.assertNotIn("Averaging", on_pace.stdout)

    def test_default_window_starts_on_december_5(self):
        rows = self.rows(budget("--kills", "0", as_of="2026-12-01"))
        self.assertEqual(len(rows), 89)
        self.assertEqual(rows[0], ["2026-12-05", "1", "1"])
        self.assertEqual(rows[-1], ["2027-03-03", "0", "40"])

    def rows(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii())
        return [
            line.split() for line in result.stdout.splitlines()
            if line[:4] in ("2026", "2027")
        ]

    def test_budget_distributes_whole_units_and_excludes_cutoff(self):
        result = budget("178k", "2026-12-04")
        rows = self.rows(result)
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[0], ["2026-11-25", "19,778", "158,222"])
        self.assertEqual(rows[-1], ["2026-12-03", "19,777", "0"])
        self.assertEqual(
            [row[1] for row in rows], ["19,778"] * 7 + ["19,777"] * 2
        )
        self.assertIn("End target: 0", result.stdout)

    def test_short_balance_uses_thousands_and_default_cutoff(self):
        result = budget("187", as_of="2027-03-02")
        rows = self.rows(result)
        self.assertIn("last day 2027-03-03, Toronto time", result.stdout)
        self.assertEqual(rows, [
            ["2027-03-02", "93,500", "93,500"],
            ["2027-03-03", "93,500", "0"],
        ])
        self.assertNotIn("Upgrades", result.stdout)
        self.assertNotIn("Grey -> Legendary", result.stdout)

    def test_exact_balance_and_cutoff_override(self):
        rows = self.rows(budget("187d", "2026-12-02", "--target", "87",
                                as_of="2026-12-01"))
        self.assertEqual(rows, [["2026-12-01", "100", "87"]])

    def test_live_budget_expires_at_the_cutoff_instant(self):
        cases = [
            ("2027-03-03T00:30:00+00:00", 2),
            ("2027-03-04T04:59:59+00:00", 1),
            ("2027-03-04T05:00:00+00:00", None),
        ]
        for utc_time, spending_days in cases:
            with self.subTest(utc_time=utc_time):
                now = datetime.fromisoformat(utc_time)
                with patch("datetime.datetime", wraps=datetime) as clock, \
                     patch.object(sys, "argv", [str(COMMAND), "187d", "--plain"]), \
                     redirect_stdout(io.StringIO()) as stdout, \
                     redirect_stderr(io.StringIO()) as stderr:
                    clock.now.side_effect = lambda zone=None: now.astimezone(zone or timezone.utc)
                    if spending_days is not None:
                        runpy.run_path(str(COMMAND), run_name="__main__")
                        self.assertIn(f"Budget days: {spending_days}", stdout.getvalue())
                    else:
                        with self.assertRaises(SystemExit) as error:
                            runpy.run_path(str(COMMAND), run_name="__main__")
                        self.assertEqual(error.exception.code, 2)
                        self.assertIn("season cutoff has passed", stderr.getvalue())

    def test_reserve_and_one_remaining_day(self):
        rows = self.rows(budget("178,000", "2026-12-04", "--target", "25k",
                                as_of="2026-12-03"))
        self.assertEqual(rows, [["2026-12-03", "153,000", "25,000"]])

    def test_combined_dust_and_kills_share_dates(self):
        rows = self.rows(budget("-d", "187", "-k", "37", "--target", "25k",
                                as_of="2027-03-02"))
        self.assertEqual(rows, [
            ["2027-03-02", "81,000", "106,000", "2", "39"],
            ["2027-03-03", "81,000", "25,000", "1", "40"],
        ])

    def test_rejects_unusable_inputs(self):
        cases = [
            (("bad", "2026-12-04"), "whole dust"),
            ((), "provide --dust or --kills"),
            (("--kills", "-1"), "nonnegative"),
            (("--kills", "3.5"), "invalid int"),
            (("--extractors", "3"), "unrecognized arguments"),
            (("--accelerators", "3"), "unrecognized arguments"),
            (("--kills", "5", "--target", "2"), "dust balance"),
            (("--kills", "5", "--cutoff", "2026-11-25"), "no budget days"),
            (("187", "--dust", "187"), "once"),
            (("178k", "2026-02-30"), "YYYY-MM-DD"),
            (("178k", "2026-12-04", "--target", "200k"), "current balance"),
            (("178k", "2026-11-25"), "no budget days"),
        ]
        for args, message in cases:
            with self.subTest(args=args):
                result = budget(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
