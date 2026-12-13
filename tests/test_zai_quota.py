"""Offline Z.ai quota UX tests: fixture snapshots, math, rendering, and error paths."""
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_local/bin/executable_zai-quota'
ANSI_ESC = '\x1b['


def load():
    loader = importlib.machinery.SourceFileLoader('zai_quota', str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def make_payload(
    *,
    provider='zai',
    label='Z.AI',
    plan='lite',
    status='fresh',
    stale=False,
    error=None,
    five_rem=79,
    five_resets='2026-12-14T03:17:23.518Z',
    five_pace=None,
    week_rem=96,
    week_resets='2026-12-20T21:00:15.984Z',
    week_pace=None,
    extra_windows=None,
    effective_rem=None,
    limiting=None,
    runway=None,
    include_full=True,
):
    if five_pace is None:
        five_pace = {
            'status': 'ahead',
            'timeRemainingPercent': 94.242,
            'elapsedPercent': 5.758,
            'reservePercentPoints': -15.242,
            'cycleBasis': 'window_seconds',
            'cycleSeconds': 18000,
            'burnMultiple': 3.6471,
            'projectedExhaustedAt': '2026-12-13T23:39:38.922Z',
            'projectionConfidence': 'early',
        }
    if week_pace is None:
        week_pace = {
            'status': 'ahead',
            'timeRemainingPercent': 99.0635,
            'elapsedPercent': 0.9365,
            'reservePercentPoints': -3.0635,
            'cycleBasis': 'window_seconds',
            'cycleSeconds': 604800,
            'burnMultiple': 4.2712,
            'projectedExhaustedAt': '2026-12-15T12:20:15.209Z',
            'projectionConfidence': 'early',
        }

    windows = []
    if five_rem is not None:
        win = {
            'id': 'five_hour',
            'label': 'session',
            'kind': 'session',
            'percentRemaining': five_rem,
            'resetsAt': five_resets,
            'pace': dict(five_pace) if include_full else {
                'status': five_pace['status'],
                'reservePercentPoints': five_pace['reservePercentPoints'],
                'burnMultiple': five_pace['burnMultiple'],
            },
        }
        if include_full:
            win['percentUsed'] = round(100 - five_rem, 4)
            win['windowSeconds'] = 18000
        windows.append(win)

    if week_rem is not None:
        win = {
            'id': 'weekly' if provider == 'zai' else 'seven_day',
            'label': 'week',
            'kind': 'weekly',
            'percentRemaining': week_rem,
            'resetsAt': week_resets,
            'pace': dict(week_pace) if include_full else {
                'status': week_pace['status'],
                'reservePercentPoints': week_pace['reservePercentPoints'],
                'burnMultiple': week_pace['burnMultiple'],
            },
        }
        if include_full:
            win['percentUsed'] = round(100 - week_rem, 4)
            win['windowSeconds'] = 604800
        windows.append(win)

    if extra_windows:
        windows.extend(extra_windows)

    eff = effective_rem
    if eff is None and windows:
        vals = [w['percentRemaining'] for w in windows if w['kind'] in ('session', 'weekly')]
        eff = min(vals) if vals else None

    if limiting is None:
        limiting = ['five_hour'] if (five_rem is not None and (week_rem is None or five_rem <= week_rem)) else ['weekly']

    if runway is None:
        runway = {
            'status': 'projected_exhaustion',
            'usableRunwaySeconds': 3899,
            'projectedExhaustedAt': '2026-12-13T23:39:38.922Z',
            'limitingWindowId': 'five_hour',
            'projectionConfidence': 'early',
        }

    state = {'status': status, 'stale': stale}
    if include_full:
        state['refreshedAt'] = '2026-12-13T22:34:39.953Z'
        state['sourcesTried'] = ['pi:zai', 'opencode:auth.json']
    if error:
        state['error'] = error

    entry = {
        'provider': provider,
        'label': label,
        'source': 'api' if not stale else 'cache',
        'plan': plan,
        'windows': windows,
        'state': state,
        'attempts': [
            {'source': 'pi:zai', 'status': 'skipped', 'error': 'zai_credential_unavailable'},
            {'source': 'opencode:auth.json', 'status': 'success'},
        ] if include_full else [],
        'quotaSemantics': {
            'status': 'known' if windows else 'unknown',
            'description': 'Z.AI five-hour and weekly usage windows jointly bound model usage.',
            'effectiveAvailability': [{
                'scope': 'all_models',
                'status': 'known',
                'effectivePercentRemaining': eff,
                'boundedBy': [w['id'] for w in windows if w['kind'] in ('session', 'weekly')],
                'limitingWindowIds': limiting,
                'pace': {
                    'status': 'ahead',
                    'worstReservePercentPoints': -15.242,
                    'worstReserveWindowId': 'five_hour',
                },
                'runway': runway,
                'selection': {'status': 'known', 'spendPriority': -3.2879},
            }] if windows else [],
        },
        'accountKeys': ['default'],
    }
    return {'generatedAt': '2026-12-13T22:34:39.953Z', 'schemaVersion': 5, 'providers': [entry]}


class MathAndPricingTests(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def test_daily_budget_normal_week(self):
        payload = make_payload()
        report = self.mod.build_report(
            payload,
            provider='zai',
            now=self.mod.parse_timestamp('2026-12-13T22:34:39.953Z'),
            failover_at=30,
        )
        daily = report['windows']['daily']
        self.assertTrue(daily['derived'])
        self.assertEqual(daily['basis'], 'weekly')
        self.assertFalse(daily['finalDay'])
        self.assertAlmostEqual(daily['evenTargetPercentPerDay'], 100.0 / 7.0, places=2)
        self.assertAlmostEqual(daily['remainingDays'], 6.934, places=2)
        self.assertAlmostEqual(daily['budgetPercentPerDay'], 96.0 / daily['remainingDays'], places=2)
        self.assertAlmostEqual(daily['reserveDays'], -3.0635 * 7.0 / 100.0, places=2)

    def test_daily_budget_final_day_caps_at_remaining_weekly(self):
        # 6 hours before weekly reset with 12% left -> daily budget is 12%, NOT 48%/day.
        payload = make_payload(
            week_rem=12,
            week_resets='2026-12-14T04:34:39.953Z',
            week_pace={
                'status': 'behind',
                'timeRemainingPercent': 3.57,
                'elapsedPercent': 96.43,
                'reservePercentPoints': 8.43,
                'cycleSeconds': 604800,
                'burnMultiple': 0.91,
                'projectionConfidence': 'established',
            },
        )
        report = self.mod.build_report(
            payload,
            provider='zai',
            now=self.mod.parse_timestamp('2026-12-13T22:34:39.953Z'),
            failover_at=30,
        )
        daily = report['windows']['daily']
        self.assertTrue(daily['finalDay'])
        self.assertAlmostEqual(daily['budgetPercentPerDay'], 12.0, places=2)
        self.assertLess(daily['remainingDays'], 1.0)

    def test_daily_budget_surplus_and_squeezed_states(self):
        # Surplus: 60% left with 2 days remaining -> 30%/day (> 14.3%/day)
        surplus_payload = make_payload(week_rem=60, week_resets='2026-12-15T22:34:39.953Z')
        surplus = self.mod.build_report(
            surplus_payload,
            provider='zai',
            now=self.mod.parse_timestamp('2026-12-13T22:34:39.953Z'),
            failover_at=30,
        )['windows']['daily']
        self.assertAlmostEqual(surplus['budgetPercentPerDay'], 30.0, places=2)
        self.assertGreater(surplus['ratioOfTarget'], 2.0)

        # Squeezed: 25% left with 5 days remaining -> 5%/day (<= 50% of 14.3%)
        squeezed_payload = make_payload(week_rem=25, week_resets='2026-12-18T22:34:39.953Z')
        squeezed = self.mod.build_report(
            squeezed_payload,
            provider='zai',
            now=self.mod.parse_timestamp('2026-12-13T22:34:39.953Z'),
            failover_at=30,
        )['windows']['daily']
        self.assertAlmostEqual(squeezed['budgetPercentPerDay'], 5.0, places=2)
        self.assertLess(squeezed['ratioOfTarget'], 0.4)

    def test_pricing_window_toronto_peak_and_off_peak(self):
        # Mon Dec 14 2026 02:30 EST = 07:30 UTC -> peak 1x
        peak = self.mod.zai_pricing_window(self.mod.parse_timestamp('2026-12-14T07:30:00Z'))
        self.assertEqual(peak['window'], 'peak')
        self.assertEqual(peak['multiplier'], 1.0)

        # Mon Dec 14 2026 05:00 EST = 10:00 UTC -> off-peak 0.5x
        off = self.mod.zai_pricing_window(self.mod.parse_timestamp('2026-12-14T10:00:00Z'))
        self.assertEqual(off['window'], 'off_peak')
        self.assertEqual(off['multiplier'], 0.5)

        # Sun Dec 13 2026 02:30 EST = 07:30 UTC -> weekend off-peak 0.5x
        weekend = self.mod.zai_pricing_window(self.mod.parse_timestamp('2026-12-13T07:30:00Z'))
        self.assertEqual(weekend['window'], 'off_peak')
        self.assertEqual(weekend['multiplier'], 0.5)

    def test_non_full_payload_derives_missing_fields(self):
        payload = make_payload(include_full=False)
        report = self.mod.build_report(
            payload,
            provider='zai',
            now=self.mod.parse_timestamp('2026-12-13T22:34:39.953Z'),
            failover_at=30,
        )
        self.assertEqual(report['windows']['fiveHour']['percentUsed'], 21)
        self.assertEqual(report['windows']['weekly']['percentUsed'], 4)
        self.assertIsNotNone(report['windows']['fiveHour']['timeRemainingPercent'])
        self.assertIsNotNone(report['windows']['daily']['budgetPercentPerDay'])

    def test_failover_thresholds(self):
        now = self.mod.parse_timestamp('2026-12-13T22:34:39.953Z')
        ok_rep = self.mod.build_report(make_payload(five_rem=79), provider='zai', now=now, failover_at=30)
        self.assertEqual(ok_rep['failover']['status'], 'ok')
        self.assertFalse(ok_rep['failover']['triggered'])
        self.assertEqual(ok_rep['failover']['headroomPoints'], 49)

        tight_rep = self.mod.build_report(make_payload(five_rem=38), provider='zai', now=now, failover_at=30)
        self.assertEqual(tight_rep['failover']['status'], 'tight')
        self.assertFalse(tight_rep['failover']['triggered'])

        fail_rep = self.mod.build_report(make_payload(five_rem=24), provider='zai', now=now, failover_at=30)
        self.assertEqual(fail_rep['failover']['status'], 'failover')
        self.assertTrue(fail_rep['failover']['triggered'])
        self.assertEqual(fail_rep['failover']['fallbackModel'], 'opencode-go/deepseek-v4.1-flash')


class CliRenderingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.fixture = self.base / 'zai.json'
        self.fixture.write_text(json.dumps(make_payload()))

    def run_cli(self, args, *, stdin_data=None, env_overrides=None):
        env = dict(os.environ)
        env.pop('CLI_PLAIN', None)
        env.pop('NO_COLOR', None)
        if env_overrides:
            env.update(env_overrides)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=stdin_data,
            env=env,
            capture_output=True,
            text=True,
        )

    def test_default_rich_output_has_emoji_and_three_windows(self):
        res = self.run_cli(['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z'])
        self.assertEqual(res.returncode, 0, res.stderr)
        out = res.stdout
        self.assertIn('⚡', out)
        self.assertIn('5h limit', out)
        self.assertIn('Daily', out)
        self.assertIn('Weekly', out)
        self.assertIn('79% left', out)
        self.assertIn('96% left', out)
        self.assertIn('13.8%/d', out)
        self.assertIn('off-peak 0.5x', out)
        self.assertIn('(early)', out)
        self.assertIn('10:17 PM', out)
        # Non-TTY stdout must not emit ANSI color codes.
        self.assertNotIn(ANSI_ESC, out)

    def test_plain_flag_and_cli_plain_env_are_pure_ascii(self):
        for args, env in (
            (['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--plain'], None),
            (['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z'], {'CLI_PLAIN': '1'}),
        ):
            res = self.run_cli(args, env_overrides=env)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(res.stdout.isascii(), res.stdout)
            self.assertNotIn(ANSI_ESC, res.stdout)
            self.assertIn('5h limit', res.stdout)
            self.assertIn('Daily', res.stdout)
            self.assertIn('Weekly', res.stdout)
            self.assertIn('[', res.stdout)

    def test_no_color_keeps_emoji_and_strips_ansi(self):
        mod = load()
        report = mod.build_report(
            make_payload(),
            provider='zai',
            now=mod.parse_timestamp('2026-12-13T22:34:39Z'),
            failover_at=30,
        )
        colored = mod.render_report(report, plain=False, color=True, width=88)
        uncolored = mod.render_report(report, plain=False, color=False, width=88)
        self.assertIn(ANSI_ESC, colored)
        self.assertNotIn(ANSI_ESC, uncolored)
        self.assertIn('⚡', uncolored)
        self.assertIn('🕒', uncolored)
        self.assertIn('📅', uncolored)
        self.assertIn('📆', uncolored)

    def test_used_mode_shows_used_percentages(self):
        res = self.run_cli(['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--used', '--plain'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('21% used', res.stdout)
        self.assertIn('4% used', res.stdout)
        self.assertIn('Daily', res.stdout)

    def test_compact_mode_is_single_line(self):
        res = self.run_cli(['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--compact'])
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = [line for line in res.stdout.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, res.stdout)
        self.assertIn('5h', lines[0])
        self.assertIn('Day', lines[0])
        self.assertIn('Wk', lines[0])

    def test_details_mode_adds_diagnostics_and_early_accuracy_warning(self):
        res = self.run_cli(['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--details', '--plain'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('Details', res.stdout)
        self.assertIn('opencode:auth.json=success', res.stdout)
        self.assertIn('spendPriority', res.stdout)
        self.assertIn('early', res.stdout.lower())

    def test_json_mode_is_pure_ascii_machine_readable(self):
        res = self.run_cli(['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--json'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(res.stdout.isascii())
        data = json.loads(res.stdout)
        self.assertEqual(data['provider'], 'zai')
        self.assertEqual(data['plan'], 'lite')
        self.assertEqual(data['windows']['fiveHour']['percentRemaining'], 79)
        self.assertEqual(data['windows']['weekly']['percentRemaining'], 96)
        self.assertTrue(data['windows']['daily']['derived'])
        self.assertFalse(data['failover']['triggered'])

    def test_stdin_input_works(self):
        res = self.run_cli(
            ['--input', '-', '--at', '2026-12-13T22:34:39Z', '--compact', '--plain'],
            stdin_data=json.dumps(make_payload()),
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('5h 79%', res.stdout)

    def test_narrow_terminal_fits_width(self):
        res = self.run_cli(
            ['--input', str(self.fixture), '--at', '2026-12-13T22:34:39Z', '--plain'],
            env_overrides={'COLUMNS': '58'},
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        for line in res.stdout.splitlines():
            self.assertLessEqual(len(line), 64, f'Line too wide for narrow terminal: {line!r}')

    def test_failover_banner_names_deepseek_fallback(self):
        low = self.base / 'low.json'
        low.write_text(json.dumps(make_payload(five_rem=24, effective_rem=24)))
        res = self.run_cli(['--input', str(low), '--at', '2026-12-13T22:34:39Z', '--plain'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('Failover', res.stdout)
        self.assertIn('opencode-go/deepseek-v4.1-flash', res.stdout)

    def test_extra_window_and_other_provider_render_cleanly(self):
        claude = self.base / 'claude.json'
        claude.write_text(json.dumps(make_payload(
            provider='claude',
            label='Claude',
            plan='pro',
            five_rem=100,
            week_rem=70,
            extra_windows=[{
                'id': 'extra_usage',
                'label': 'extra usage',
                'kind': 'credits',
                'percentRemaining': 71,
                'spentUsd': 5.71,
                'limitUsd': 20,
                'pace': {'status': 'unknown', 'reason': 'missing_cycle'},
            }],
        )))
        res = self.run_cli(['--provider', 'claude', '--input', str(claude), '--at', '2026-12-13T22:34:39Z', '--plain'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('Claude Quota [pro]', res.stdout)
        self.assertIn('extra usage', res.stdout)
        self.assertNotIn('off-peak', res.stdout)

    def test_stale_cache_exits_zero_with_warning(self):
        stale = self.base / 'stale.json'
        stale.write_text(json.dumps(make_payload(status='stale', stale=True, error='network_unavailable')))
        res = self.run_cli(['--input', str(stale), '--at', '2026-12-13T22:34:39Z', '--details', '--plain'])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('stale', res.stdout.lower())
        self.assertIn('network_unavailable', res.stdout)

    def test_auth_required_exits_one_with_doctor_remedy(self):
        unauth = self.base / 'unauth.json'
        unauth.write_text(json.dumps(make_payload(
            status='auth_required',
            error='provider_auth_rejected',
            five_rem=None,
            week_rem=None,
        )))
        res = self.run_cli(['--input', str(unauth), '--plain'])
        self.assertEqual(res.returncode, 1)
        self.assertIn('zai-plan-doctor --sync', res.stderr)

    def test_missing_binary_and_malformed_json_exit_one(self):
        bad = self.base / 'bad.json'
        bad.write_text('{not json')
        res = self.run_cli(['--input', str(bad), '--plain'])
        self.assertEqual(res.returncode, 1)
        self.assertTrue(res.stderr.strip())

        res_bin = self.run_cli(['--quota-axi-bin', str(self.base / 'no-such-bin'), '--plain'])
        self.assertEqual(res_bin.returncode, 1)
        self.assertIn('quota-axi', res_bin.stderr)

    def test_help_decorated_and_plain_and_invalid_flag(self):
        rich_help = self.run_cli(['--help'])
        self.assertEqual(rich_help.returncode, 0)
        self.assertIn('⚡', rich_help.stdout)
        self.assertIn('zai-quota', rich_help.stdout)

        plain_help = self.run_cli(['--plain', '--help'])
        self.assertEqual(plain_help.returncode, 0)
        self.assertTrue(plain_help.stdout.isascii(), plain_help.stdout)

        bad_arg = self.run_cli(['--definitely-not-a-flag'])
        self.assertEqual(bad_arg.returncode, 2)


if __name__ == '__main__':
    unittest.main()
