#!/usr/bin/env python3
"""Regression tests for the xqc-vibe-sync channel sync script."""
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/executable_xqc-vibe-sync'
LOADER = SourceFileLoader('xqc_vibe_sync', str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
SYNC = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(SYNC)
ASCII = set(range(32, 127)) | {10}


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = SYNC.main(argv)
    return code, out.getvalue(), err.getvalue()


def entry(video_id, title):
    return {'id': video_id, 'title': title}


class LibTests(unittest.TestCase):
    def test_stem_matches_bxyt_slug(self):
        self.assertEqual(SYNC.download_stem("xQc and Summit1g's Wild West Game"),
                         'xqc-and-summit1g-s-wild-west-game')
        self.assertEqual(SYNC.download_stem('100% Wins!'), '100-wins')

    def test_plan_stops_at_archive_and_filters_reacts(self):
        entries = [
            entry('CLu9z0sSKa4', 'xQc keeps improving Rolly!'),
            entry('A9RcbGe-QqQ', 'xQc and Summit1g Build a Game'),
            entry('WrkwvP9W43g', 'The Reading Crisis | xQc Reacts'),
        ]
        match = SYNC.compile_pattern(SYNC.DEFAULT_MATCH, '--match')
        exclude = SYNC.compile_pattern(SYNC.DEFAULT_EXCLUDE, '--exclude')
        candidates, skipped, boundary = SYNC.plan(
            entries, {'A9RcbGe-QqQ'}, set(), match, exclude)
        self.assertEqual([c['id'] for c in candidates], ['CLu9z0sSKa4'])
        self.assertEqual(skipped, [])
        self.assertEqual(boundary['reason'], 'archived')

    def test_plan_stops_at_local_media_stem(self):
        entries = [
            entry('CLu9z0sSKa4', 'xQc keeps improving Rolly!'),
            entry('GfGHRgsDdzI', 'Girlfriend Sends Car Flying | xQc Reacts'),
        ]
        match = SYNC.compile_pattern(SYNC.DEFAULT_MATCH, '--match')
        exclude = SYNC.compile_pattern(SYNC.DEFAULT_EXCLUDE, '--exclude')
        stems = {'girlfriend-sends-car-flying-xqc-reacts'}
        candidates, _, boundary = SYNC.plan(entries, set(), stems, match, exclude)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(boundary['reason'], 'local file')

    def test_plan_skips_react_but_keeps_later_vibe_video(self):
        entries = [
            entry('AAAAAAAAAAA', 'Something Drama | xQc Reacts'),
            entry('BBBBBBBBBBB', 'xQc Vibe Codes Another Game'),
        ]
        match = SYNC.compile_pattern(SYNC.DEFAULT_MATCH, '--match')
        exclude = SYNC.compile_pattern(SYNC.DEFAULT_EXCLUDE, '--exclude')
        candidates, skipped, boundary = SYNC.plan(entries, set(), set(), match, exclude)
        self.assertEqual([c['id'] for c in candidates], ['BBBBBBBBBBB'])
        self.assertEqual(skipped[0]['reason'], 'excluded')
        self.assertIsNone(boundary)

    def test_archive_parsing_ignores_malformed_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / '.yt-dl-archive'
            path.write_text('youtube CLu9z0sSKa4\ngarbage line\n\n', encoding='utf-8')
            self.assertEqual(SYNC.read_archive(Path(tmp)), {'CLu9z0sSKa4'})

    def test_transient_failure_is_retryable(self):
        self.assertTrue(SYNC.retryable('bxyt: Reading video title failed (exit 1).'))
        self.assertTrue(SYNC.retryable('HTTP Error 429: Too Many Requests'))
        self.assertFalse(SYNC.retryable('quality check FAILED: saved 720p'))

    def test_append_archive_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(SYNC.append_archive(Path(tmp), 'CLu9z0sSKa4'))
            self.assertFalse(SYNC.append_archive(Path(tmp), 'CLu9z0sSKa4'))
            self.assertEqual((Path(tmp) / '.yt-dl-archive').read_text().splitlines(),
                             ['youtube CLu9z0sSKa4'])


class CliTests(unittest.TestCase):
    def test_unknown_flag_exits_2(self):
        result = subprocess.run([sys.executable, str(SCRIPT), '--nope'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--nope', result.stderr)

    def test_missing_directory_exits_2(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--dir', '/no/such/dir', '--dry-run'],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('/no/such/dir', result.stderr)

    def dry_run(self, argv):
        entries = [
            entry('CLu9z0sSKa4', 'xQc keeps improving Rolly!'),
            entry('WrkwvP9W43g', 'The Reading Crisis | xQc Reacts'),
            entry('A9RcbGe-QqQ', 'xQc and Summit1g Build a Game'),
        ]
        original = SYNC.fetch_listing
        SYNC.fetch_listing = lambda *args: entries
        try:
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / '.yt-dl-archive').write_text(
                    'youtube A9RcbGe-QqQ\n', encoding='utf-8')
                return run_main([*argv, '--dir', tmp, '--dry-run'])
        finally:
            SYNC.fetch_listing = original

    def test_dry_run_json_parses(self):
        code, out, _ = self.dry_run(['--json', '--quiet'])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([c['id'] for c in payload['candidates']], ['CLu9z0sSKa4'])
        self.assertEqual(payload['boundary']['reason'], 'archived')

    def test_dry_run_plain_has_no_glyphs(self):
        code, out, _ = self.dry_run(['--plain'])
        self.assertEqual(code, 0)
        self.assertNotIn('⬇️', out)
        self.assertTrue(all(ord(ch) in ASCII for ch in out), out)

    def test_all_ignores_filters(self):
        code, out, _ = self.dry_run(['--all', '--json', '--quiet'])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([c['id'] for c in payload['candidates']],
                         ['CLu9z0sSKa4', 'WrkwvP9W43g'])


if __name__ == '__main__':
    unittest.main()
