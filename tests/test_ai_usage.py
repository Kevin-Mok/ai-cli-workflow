"""ai-usage reports completed model/API running time from local OpenCode and Claude data.

Fixtures mirror observed schemas (OpenCode session_message.type/data JSON in epoch ms,
Claude cost-state lines in ms) without copying any real transcript content.
"""
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_local/bin/executable_ai-usage'


def load():
    loader = importlib.machinery.SourceFileLoader('ai_usage', str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


at = load()

TORONTO = ZoneInfo('America/Toronto')


def ms(year, month, day, hour=12, minute=0, second=0, tz=TORONTO):
    return int(datetime(year, month, day, hour, minute, second, tzinfo=tz).timestamp() * 1000)


def make_db(path, rows, parents=()):
    """rows: (session_id, type, provider, model_id, created, streamed, completed)."""
    con = sqlite3.connect(path)
    con.execute('create table session_v2 (id text primary key, parent_id text)')
    con.execute('create table session_message (id text primary key, session_id text not null, '
                'type text not null, seq integer not null, time_created integer not null, '
                'time_updated integer not null, data text not null)')
    sessions = {r[0] for r in rows}
    for sid in sessions:
        con.execute('insert into session_v2 values (?, ?)', (sid, dict(parents).get(sid)))
    for i, (sid, kind, provider, model, created, streamed, completed) in enumerate(rows):
        data = {'time': {'created': created}, 'model': {'providerID': provider, 'id': model}}
        if streamed is not None:
            data['time']['streamed'] = streamed
        if completed is not None:
            data['time']['completed'] = completed
        con.execute('insert into session_message values (?,?,?,?,?,?,?)',
                    (f'm{i}', sid, kind, i, created, created, json.dumps(data)))
    con.commit()
    con.close()


def cost_state(api, start, **extra):
    return json.dumps({'type': 'cost-state', 'sessionId': 's', 'totalAPIDuration': api,
                       'totalToolDuration': 1, 'totalDuration': api * 3, 'startTime': start, **extra})


def write_jsonl(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines) + '\n')


DAY = (ms(2026, 12, 15, 0), ms(2026, 12, 16, 0))


class DayWindow(unittest.TestCase):
    def test_explicit_date_uses_local_midnights(self):
        start, end = at.day_window('2026-12-15', 'America/Toronto')
        self.assertEqual((start.hour, end.hour), (0, 0))
        self.assertEqual(int(start.timestamp() * 1000), DAY[0])
        self.assertEqual(int(end.timestamp() * 1000), DAY[1])

    def test_dst_spring_forward_day_is_23_hours(self):
        start, end = at.day_window('2026-03-08', 'America/Toronto')
        self.assertEqual(end.timestamp() - start.timestamp(), 23 * 3600)

    def test_dst_fall_back_day_is_25_hours(self):
        start, end = at.day_window('2026-11-01', 'America/Toronto')
        self.assertEqual(end.timestamp() - start.timestamp(), 25 * 3600)

    def test_default_is_today_in_requested_timezone(self):
        now = datetime(2026, 12, 16, 2, 30, tzinfo=ZoneInfo('UTC'))  # still Dec 15 in Toronto
        start, _ = at.day_window(None, 'America/Toronto', now=now)
        self.assertEqual(start.date().isoformat(), '2026-12-15')
        start, _ = at.day_window(None, 'UTC', now=now)
        self.assertEqual(start.date().isoformat(), '2026-12-16')

    def test_bad_date_and_timezone_raise_actionable_errors(self):
        with self.assertRaisesRegex(at.ReportError, 'YYYY-MM-DD'):
            at.day_window('15/12/2026', 'UTC')
        with self.assertRaisesRegex(at.ReportError, 'timezone'):
            at.day_window('2026-12-15', 'Mars/Olympus')


class ProviderLabels(unittest.TestCase):
    def test_known_providers(self):
        self.assertEqual(at.provider_label('opencode-go', 'deepseek-v4.1-flash'), 'OpenCode')
        self.assertEqual(at.provider_label('zai-coding-plan', 'glm-5.4'), 'Z.ai')
        self.assertEqual(at.provider_label('opencode', 'deepseek-v4.1-flash-free'), 'OpenCode free')

    def test_paid_model_on_opencode_provider_is_not_free(self):
        self.assertEqual(at.provider_label('opencode', 'some-paid-model'), 'OpenCode (opencode)')

    def test_unknown_provider_is_kept(self):
        self.assertEqual(at.provider_label('acme', 'x'), 'OpenCode (acme)')
        self.assertEqual(at.provider_label(None, 'x'), 'OpenCode (unknown)')


class OpenCodeSource(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / 'opencode.db'

    def run_report(self, rows, parents=()):
        make_db(self.db, rows, parents)
        return at.opencode_usage(self.db, *DAY)

    def test_streamed_minus_created_summed_per_provider_with_distinct_sessions(self):
        t = ms(2026, 12, 15, 9)
        usage, notes = self.run_report([
            ('a', 'assistant', 'opencode-go', 'm1', t, t + 4000, t + 9000),
            ('a', 'assistant', 'opencode-go', 'm1', t + 20000, t + 21000, t + 22000),
            ('b', 'assistant', 'zai-coding-plan', 'glm-5.4', t, t + 2500, t + 3000),
            ('c', 'assistant', 'opencode', 'x-free', t, t + 1000, t + 1100),
        ])
        self.assertEqual(usage['OpenCode'], (1, 5000))  # session a, 4s + 1s
        self.assertEqual(usage['Z.ai'], (1, 2500))
        self.assertEqual(usage['OpenCode free'], (1, 1000))
        self.assertEqual(notes, [])

    def test_child_session_counted_as_its_own_session(self):
        t = ms(2026, 12, 15, 9)
        usage, _ = self.run_report([
            ('parent', 'assistant', 'opencode-go', 'm', t, t + 1000, t + 1500),
            ('child', 'assistant', 'opencode-go', 'm', t, t + 2000, t + 2500),
        ], parents=[('child', 'parent')])
        self.assertEqual(usage['OpenCode'], (2, 3000))

    def test_incomplete_and_unstreamed_turns_are_excluded_and_reported(self):
        t = ms(2026, 12, 15, 9)
        usage, notes = self.run_report([
            ('a', 'assistant', 'opencode-go', 'm', t, t + 1000, t + 1500),
            ('a', 'assistant', 'opencode-go', 'm', t, t + 5000, None),      # not completed
            ('a', 'assistant', 'opencode-go', 'm', t, None, t + 9000),      # never streamed
            ('a', 'assistant', 'opencode-go', 'm', t + 10, t + 5, t + 20),  # negative span
        ])
        self.assertEqual(usage['OpenCode'], (1, 1000))
        text = ' '.join(notes)
        self.assertIn('1 incomplete', text)
        self.assertIn('2 completed turns without a valid streamed', text)

    def test_non_assistant_rows_ignored(self):
        t = ms(2026, 12, 15, 9)
        usage, _ = self.run_report([('a', 'user', 'opencode-go', 'm', t, t + 1000, t + 1500)])
        self.assertEqual(usage, {})

    def test_window_uses_created_time_half_open(self):
        usage, _ = self.run_report([
            ('in0', 'assistant', 'opencode-go', 'm', DAY[0], DAY[0] + 1000, DAY[0] + 1100),
            ('out', 'assistant', 'opencode-go', 'm', DAY[1], DAY[1] + 1000, DAY[1] + 1100),
            ('prev', 'assistant', 'opencode-go', 'm', DAY[0] - 1, DAY[0] + 5000, DAY[0] + 5100),
        ])
        self.assertEqual(usage['OpenCode'], (1, 1000))

    def test_unknown_provider_listed(self):
        t = ms(2026, 12, 15, 9)
        usage, _ = self.run_report([('a', 'assistant', 'acme', 'm', t, t + 1000, t + 1100)])
        self.assertEqual(usage['OpenCode (acme)'], (1, 1000))

    def test_malformed_message_json_is_skipped_and_reported(self):
        t = ms(2026, 12, 15, 9)
        make_db(self.db, [('a', 'assistant', 'opencode-go', 'm', t, t + 1000, t + 1100)])
        con = sqlite3.connect(self.db)
        con.execute("insert into session_message values ('bad','a','assistant',99,?,?,'{not json')", (t, t))
        con.commit()
        con.close()
        usage, notes = at.opencode_usage(self.db, *DAY)
        self.assertEqual(usage['OpenCode'], (1, 1000))
        self.assertIn('1 malformed', ' '.join(notes))

    def test_database_is_opened_read_only(self):
        t = ms(2026, 12, 15, 9)
        make_db(self.db, [('a', 'assistant', 'opencode-go', 'm', t, t + 1000, t + 1100)])
        before = hashlib.sha256(self.db.read_bytes()).hexdigest()
        at.opencode_usage(self.db, *DAY)
        self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), before)
        with self.assertRaises(sqlite3.OperationalError):
            at.open_readonly(self.db).execute('create table x (a)')

    def test_missing_database_and_wrong_schema_raise_actionable_errors(self):
        with self.assertRaisesRegex(at.ReportError, 'not found'):
            at.opencode_usage(Path(self.tmp.name) / 'nope.db', *DAY)
        other = Path(self.tmp.name) / 'other.db'
        sqlite3.connect(other).close()
        with self.assertRaisesRegex(at.ReportError, 'session_message'):
            at.opencode_usage(other, *DAY)


class ClaudeSource(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def usage(self):
        return at.claude_usage(self.root, *DAY)

    def test_latest_cost_state_per_file_not_summed(self):
        t = ms(2026, 12, 15, 9)
        write_jsonl(self.root / 'proj' / 's1.jsonl', [
            cost_state(1000, t), '{"type":"user"}', cost_state(4000, t), cost_state(9000, t)])
        write_jsonl(self.root / 'proj' / 's2.jsonl', [cost_state(2000, t)])
        sessions, millis, notes = self.usage()
        self.assertEqual((sessions, millis), (2, 11000))
        self.assertEqual(notes, [])

    def test_day_comes_from_latest_start_time(self):
        in_day, other = ms(2026, 12, 15, 9), ms(2026, 12, 14, 23)
        write_jsonl(self.root / 'p' / 'a.jsonl', [cost_state(1000, other), cost_state(3000, in_day)])
        write_jsonl(self.root / 'p' / 'b.jsonl', [cost_state(5000, other)])
        write_jsonl(self.root / 'p' / 'c.jsonl', [cost_state(7000, DAY[1])])
        sessions, millis, _ = self.usage()
        self.assertEqual((sessions, millis), (1, 3000))

    def test_zero_api_duration_excluded_with_note(self):
        t = ms(2026, 12, 15, 9)
        write_jsonl(self.root / 'p' / 'z.jsonl', [cost_state(0, t)])
        sessions, millis, notes = self.usage()
        self.assertEqual((sessions, millis), (0, 0))
        self.assertIn('1 Claude transcript', ' '.join(notes))
        self.assertIn('totalAPIDuration is 0', ' '.join(notes))

    def test_missing_api_field_excluded_not_replaced_by_total_duration(self):
        t = ms(2026, 12, 15, 9)
        line = json.dumps({'type': 'cost-state', 'totalDuration': 99999, 'startTime': t})
        write_jsonl(self.root / 'p' / 'm.jsonl', [line])
        sessions, millis, notes = self.usage()
        self.assertEqual((sessions, millis), (0, 0))
        self.assertIn('missing totalAPIDuration', ' '.join(notes))

    def test_subagent_with_own_cost_state_is_separate_session(self):
        t = ms(2026, 12, 15, 9)
        write_jsonl(self.root / 'p' / 'top.jsonl', [cost_state(1000, t)])
        write_jsonl(self.root / 'p' / 'top' / 'subagents' / 'agent-1.jsonl', [cost_state(500, t)])
        write_jsonl(self.root / 'p' / 'top' / 'subagents' / 'agent-2.jsonl', ['{"type":"user"}'])
        sessions, millis, _ = self.usage()
        self.assertEqual((sessions, millis), (2, 1500))

    def test_malformed_lines_skipped_and_reported_prior_snapshot_kept(self):
        t = ms(2026, 12, 15, 9)
        write_jsonl(self.root / 'p' / 'x.jsonl', [cost_state(1000, t), '{"type":"cost-state", broken'])
        sessions, millis, notes = self.usage()
        self.assertEqual((sessions, millis), (1, 1000))
        self.assertIn('1 malformed', ' '.join(notes))

    def test_missing_cost_state_reported_only_when_file_modified_in_window(self):
        import os
        inside = self.root / 'p' / 'in.jsonl'
        outside = self.root / 'p' / 'out.jsonl'
        write_jsonl(inside, ['{"type":"user"}'])
        write_jsonl(outside, ['{"type":"user"}'])
        os.utime(inside, (DAY[0] / 1000 + 60, DAY[0] / 1000 + 60))
        os.utime(outside, (DAY[0] / 1000 - 86400, DAY[0] / 1000 - 86400))
        _, _, notes = self.usage()
        self.assertEqual(len([n for n in notes if 'no cost-state' in n]), 1)
        self.assertIn('1 Claude transcript', ' '.join(notes))

    def test_never_leaks_transcript_text(self):
        t = ms(2026, 12, 15, 9)
        secret = 'SECRET-PROMPT-TEXT'
        write_jsonl(self.root / 'p' / 's.jsonl', [
            json.dumps({'type': 'user', 'message': {'content': secret}}),
            '{"type":"cost-state", ' + secret + '}', cost_state(1000, t)])
        _, _, notes = self.usage()
        self.assertNotIn(secret, ' '.join(notes))

    def test_missing_root_raises_actionable_error(self):
        with self.assertRaisesRegex(at.ReportError, 'not found'):
            at.claude_usage(self.root / 'nope', *DAY)


class Rendering(unittest.TestCase):
    def report(self, **overrides):
        base = {
            'window': {'date': '2026-12-15', 'timezone': 'America/Toronto',
                       'start': '2026-12-15T00:00:00-05:00', 'end': '2026-12-16T00:00:00-05:00'},
            'sources': [
                {'source': 'OpenCode', 'sessions': 118, 'duration_seconds': 40354.0},
                {'source': 'Z.ai', 'sessions': 4, 'duration_seconds': 201.0},
                {'source': 'OpenCode free', 'sessions': 4, 'duration_seconds': 1.0},
                {'source': 'Claude Code', 'sessions': 54, 'duration_seconds': 2487.0},
            ],
            'diagnostics': [],
        }
        base.update(overrides)
        return base

    def test_duration_format(self):
        self.assertEqual(at.format_duration(0), '0s')
        self.assertEqual(at.format_duration(1.9), '1s')
        self.assertEqual(at.format_duration(201), '3m21s')
        self.assertEqual(at.format_duration(40354), '11h12m34s')
        self.assertEqual(at.format_duration(3600), '1h00m00s')

    def test_table_layout_and_order(self):
        lines = at.format_table(self.report()).splitlines()
        self.assertEqual(lines[0], '⏱️ AI usage for 2026-12-15 (America/Toronto)')
        self.assertEqual(lines[2].split(), ['Source', 'Sessions', 'Running', 'time'])
        rows = lines[4:8]
        self.assertEqual([l.split()[1] for l in rows], ['OpenCode', 'Z.ai', 'OpenCode', 'Claude'])
        self.assertTrue(rows[0].endswith('11h12m34s'))
        self.assertEqual(set(lines[3]), {'\u2500'})
        self.assertEqual(lines[3], lines[8])
        self.assertTrue(lines[9].endswith('11h57m23s'), lines[9])  # 40354+201+1+2487 s
        self.assertEqual(lines[9].split()[1:3], ['Total', '180'])
        sessions = [l[:l.index(w)] for l, w in zip(rows + [lines[9]], ('118', '4', '4', '54', '180'))]
        self.assertEqual(len({at.display_width(x) for x in sessions}), 1)  # left-aligned by display width

    def test_extra_sources_follow_fixed_four_and_empty_day_shows_zero_rows(self):
        usage = {'OpenCode (acme)': (1, 2000)}
        rep = at.build_report(('2026-12-15', 'America/Toronto'), usage, (0, 0), [])
        self.assertEqual([s['source'] for s in rep['sources']],
                         ['OpenCode', 'Z.ai', 'OpenCode free', 'Claude Code', 'OpenCode (acme)'])
        self.assertEqual(rep['sources'][0], {'source': 'OpenCode', 'sessions': 0, 'duration_seconds': 0.0})
        self.assertEqual(rep['sources'][4]['duration_seconds'], 2.0)

    def test_diagnostics_hidden_by_default_and_shown_with_details(self):
        report = self.report(diagnostics=['1 thing excluded'])
        self.assertNotIn('excluded', at.format_table(report))
        self.assertTrue(at.format_table(report, details=True).rstrip().endswith('note: 1 thing excluded'))

    def test_plain_table_is_ascii_without_badges(self):
        text = at.format_table(self.report(), plain=True)
        self.assertTrue(text.isascii())
        self.assertTrue(text.splitlines()[2].startswith('Source'))
        self.assertTrue(text.splitlines()[3].startswith('---'))


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.db, self.claude = root / 'o.db', root / 'claude'
        t = ms(2026, 12, 15, 9)
        make_db(self.db, [('a', 'assistant', 'opencode-go', 'm', t, t + 61000, t + 62000)])
        write_jsonl(self.claude / 'p' / 's.jsonl', [cost_state(5000, t)])
        os.environ.pop('CLI_PLAIN', None)
        self.args = ['--date', '2026-12-15', '--timezone', 'America/Toronto',
                     '--opencode-db', str(self.db), '--claude-projects', str(self.claude)]

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = at.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_table_output_and_determinism(self):
        code, out, _ = self.run_cli(self.args)
        self.assertEqual(code, 0)
        self.assertIn('OpenCode', out)
        self.assertRegex(out, r'OpenCode\s+1\s+1m01s')
        self.assertRegex(out, r'Total\s+2\s+1m06s')
        self.assertTrue(all(at.display_width(l) <= 116 for l in out.splitlines()))
        self.assertRegex(out, r'Claude Code\s+1\s+5s')
        self.assertEqual(self.run_cli(self.args)[1], out)

    def test_json_output(self):
        code, out, _ = self.run_cli(self.args + ['--json'])
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(data['window']['date'], '2026-12-15')
        self.assertEqual(data['window']['timezone'], 'America/Toronto')
        self.assertEqual(data['window']['start'], '2026-12-15T00:00:00-05:00')
        self.assertEqual([s['source'] for s in data['sources']],
                         ['OpenCode', 'Z.ai', 'OpenCode free', 'Claude Code'])
        self.assertEqual(data['sources'][0], {'source': 'OpenCode', 'sessions': 1, 'duration_seconds': 61.0})
        self.assertEqual(data['diagnostics'], [])

    def test_empty_day_prints_zero_rows_not_error(self):
        code, out, _ = self.run_cli(['--date', '2026-01-02'] + self.args[2:])
        self.assertEqual(code, 0)
        self.assertRegex(out, r'OpenCode\s+0\s+0s')

    def test_missing_input_is_actionable_error_exit_2(self):
        code, out, err = self.run_cli(self.args[:-1] + [str(Path(self.tmp.name) / 'gone')])
        self.assertEqual((code, out), (2, ''))
        self.assertIn('error:', err)
        self.assertIn('--claude-projects', err)

    def test_bad_date_exit_2(self):
        code, _, err = self.run_cli(['--date', 'nope'] + self.args[2:])
        self.assertEqual(code, 2)
        self.assertIn('YYYY-MM-DD', err)


class HouseStyle(unittest.TestCase):
    """lc CLI rules: emoji by default, ASCII under --plain or CLI_PLAIN=1, errors on stderr."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.db, self.claude = root / 'o.db', root / 'claude'
        t = ms(2026, 12, 15, 9)
        make_db(self.db, [('a', 'assistant', 'opencode-go', 'm', t, t + 2000, None)])  # incomplete -> note
        write_jsonl(self.claude / 'p' / 's.jsonl', [cost_state(5000, t)])
        self.args = ['--date', '2026-12-15', '--timezone', 'America/Toronto',
                     '--opencode-db', str(self.db), '--claude-projects', str(self.claude)]

    def run_script(self, *args, plain_env=False):
        env = dict(os.environ)
        env.pop('CLI_PLAIN', None)
        if plain_env:
            env['CLI_PLAIN'] = '1'
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True)

    def test_default_is_decorated_and_plain_strips_only_glyphs(self):
        self.assertNotIn('note:', self.run_script(*self.args).stdout)
        fancy = self.run_script(*self.args, '--details')
        self.assertEqual(fancy.returncode, 0, fancy.stderr)
        self.assertTrue(fancy.stdout.startswith('⏱️ AI usage for 2026-12-15'), fancy.stdout)
        self.assertIn('⚠️ note: 1 incomplete', fancy.stdout)
        for plain in (self.run_script(*self.args, '--details', '--plain'),
                      self.run_script(*self.args, '--details', plain_env=True)):
            self.assertEqual(plain.returncode, 0)
            self.assertTrue(plain.stdout.isascii(), plain.stdout)
            words = lambda text: [w for w in text.split() if w.isascii() and w not in ('-',) and set(w) != {'-'}]
            self.assertEqual(words(fancy.stdout), words(plain.stdout))

    def test_error_is_decorated_on_stderr_with_plain_escape(self):
        bad = self.args[:5] + [str(Path(self.tmp.name) / 'gone.db')] + self.args[6:]
        fancy = self.run_script(*bad)
        self.assertEqual((fancy.returncode, fancy.stdout), (2, ''))
        self.assertTrue(fancy.stderr.startswith('❌ error: OpenCode database not found'), fancy.stderr)
        plain = self.run_script(*bad, '--plain')
        self.assertEqual(fancy.stderr.removeprefix('❌ '), plain.stderr)

    def test_help_is_decorated_and_plain_help_is_ascii(self):
        fancy = self.run_script('--help')
        self.assertEqual(fancy.returncode, 0)
        self.assertIn('⏱️ Completed model/API running time', fancy.stdout)
        plain = self.run_script('--help', plain_env=True)
        self.assertTrue(plain.stdout.isascii())
        self.assertIn('Completed model/API running time', plain.stdout)

    def test_json_stays_plain_machine_output(self):
        result = self.run_script(*self.args, '--json')
        self.assertTrue(result.stdout.isascii())
        self.assertEqual(json.loads(result.stdout)['sources'][3]['sessions'], 1)
        self.assertEqual(json.loads(result.stdout)['total']['sessions'], 1)


if __name__ == '__main__':
    unittest.main()
