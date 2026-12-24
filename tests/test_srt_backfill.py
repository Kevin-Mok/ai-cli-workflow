"""Offline contract tests for srt-backfill; no network or real yt-dlp needed."""
import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_srt-backfill'

FAKE_YT_DLP = '''#!{python}
import json, os, pathlib, sys
args = sys.argv[1:]
if os.environ.get('EXPECT_COOKIE'):
    assert '--cookies-from-browser' in args, args
    assert args[args.index('--cookies-from-browser') + 1] == os.environ['EXPECT_COOKIE'], args
marker = os.environ.get('LISTING_MARKER')
if '--flat-playlist' in args or '--dump-single-json' in args:
    if marker:
        pathlib.Path(marker).write_text('called')
    print(os.environ['LISTING_JSON'])
    sys.exit(0)
if marker:
    pathlib.Path(marker + '.subs').write_text('called')
output = args[args.index('--output') + 1]
paths = pathlib.Path(args[args.index('--paths') + 1])
stem = output.split('.%(ext)s')[0]
counter = pathlib.Path(os.environ['FAIL_COUNTER'])
attempts = int(counter.read_text()) if counter.exists() else 0
if attempts < int(os.environ.get('FAIL_TIMES', '0')):
    counter.write_text(str(attempts + 1))
    print("ERROR: Unable to download video subtitles for 'en': HTTP Error 429: Too Many Requests",
          file=sys.stderr)
    sys.exit(1)
(paths / (stem + '.en.srt')).write_text('1\\n00:00:00,000 --> 00:00:01,000\\nhi\\n')
'''


def load_module():
    spec = importlib.util.spec_from_loader(
        'srt_backfill', importlib.machinery.SourceFileLoader('srt_backfill', str(SCRIPT)))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def listing(*titles):
    return json.dumps({'entries': [{'id': f'vid{i:08d}'[:11], 'title': title}
                                   for i, title in enumerate(titles)]})


class StemTest(unittest.TestCase):
    def test_matches_yt_dl_slug_rule(self):
        module = load_module()
        cases = {
            'xQc Gets Jumpscared by His Own Vibe Coded Horror Game':
                'xqc-gets-jumpscared-by-his-own-vibe-coded-horror-game',
            'Café — Test (2026)':
                'cafe-test-2026',
            '  ...  ': 'video',
            'A' * 200: 'a' * 160,
        }
        for title, expected in cases.items():
            self.assertEqual(module.download_stem(title), expected)

    def test_match_reports_ambiguity_and_misses(self):
        module = load_module()
        entries = [{'id': 'aaaaaaaaaaa', 'title': 'Same Title'},
                   {'id': 'bbbbbbbbbbb', 'title': 'Same Title'},
                   {'id': 'ccccccccccc', 'title': 'Only Title'}]
        matches, unresolved = module.match_stems(['only-title', 'same-title', 'missing'],
                                                 entries, {'missing': 'ddddddddddd'})
        self.assertEqual(matches['only-title'], 'ccccccccccc')
        self.assertEqual(matches['missing'], 'ddddddddddd')
        self.assertNotIn('same-title', matches)
        self.assertIn('slug', unresolved['same-title'])

    def test_scan_ignores_present_and_empty_srt(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'one.mkv').write_text('x')
            (root / 'one.en.srt').write_text('1\n')
            (root / 'two.mkv').write_text('x')
            (root / 'two.en.srt').write_text('')
            (root / 'notes.txt').write_text('x')
            missing, present = module.scan_stems(root)
            self.assertEqual([stem for stem, _ in missing], ['two'])
            self.assertEqual(present, 1)


class CliTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        fake = self.bin / 'yt-dlp'
        fake.write_text(FAKE_YT_DLP.format(python=sys.executable))
        fake.chmod(0o755)
        self.media = self.root / 'vids'
        self.media.mkdir()
        self.env = dict(os.environ, PATH=str(self.bin), HOME=str(self.root),
                        FAIL_COUNTER=str(self.root / 'counter'),
                        LISTING_MARKER=str(self.root / 'listing'))
        self.env.pop('LISTING_JSON', None)

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, env=self.env, timeout=120)

    def test_help_exits_zero_and_names_program(self):
        result = self.run_script('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('srt-backfill', result.stdout)
        self.assertIn('usage:', result.stdout)

    def test_unknown_flag_exits_two_and_names_it(self):
        result = self.run_script('--frobnicate')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--frobnicate', result.stderr)

    def test_missing_directory_exits_two_and_names_path(self):
        missing = self.root / 'nowhere'
        result = self.run_script(str(missing))
        self.assertEqual(result.returncode, 2)
        self.assertIn(str(missing), result.stderr)

    def test_nothing_missing_exits_zero(self):
        (self.media / 'a.mkv').write_text('x')
        (self.media / 'a.en.srt').write_text('1\n')
        result = self.run_script(str(self.media), '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'listing').exists())
        self.assertIn('already had English SRT', result.stdout)

    def test_dry_run_lists_without_calling_yt_dlp(self):
        (self.media / 'one.mkv').write_text('x')
        result = self.run_script(str(self.media), '--dry-run', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('would fetch subtitles for one', result.stderr)
        self.assertFalse((self.root / 'listing').exists())
        self.assertFalse((self.root / 'listing.subs').exists())

    def test_backfills_only_missing_and_preserves_existing(self):
        (self.media / 'keep-me.mkv').write_text('x')
        (self.media / 'keep-me.en.srt').write_text('old\n')
        (self.media / 'need-me.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('Keep Me', 'Need Me')
        result = self.run_script(str(self.media), '--source', '@someone', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.media.glob('*.srt')),
                         ['keep-me.en.srt', 'need-me.en.srt'])
        self.assertEqual((self.media / 'keep-me.en.srt').read_text(), 'old\n')
        self.assertIn('0 failed', result.stdout)
        self.assertIn('need-me.en.srt', result.stdout)

    def test_cookies_flag_forwarded(self):
        (self.media / 'one.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('One')
        self.env['EXPECT_COOKIE'] = 'chrome'
        result = self.run_script(str(self.media), '--source', '@someone',
                                 '--cookies-from-browser', 'chrome', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rate_limit_retry_then_success(self):
        (self.media / 'one.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('One')
        self.env['FAIL_TIMES'] = '1'
        result = self.run_script(str(self.media), '--source', '@someone',
                                 '--retries', '2', '--retry-delay', '1', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.media / 'one.en.srt').is_file())
        self.assertIn('retrying in 1s', result.stderr)

    def test_exhausted_rate_limit_reports_failure(self):
        (self.media / 'one.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('One')
        self.env['FAIL_TIMES'] = '5'
        result = self.run_script(str(self.media), '--source', '@someone',
                                 '--retries', '2', '--retry-delay', '1', '--plain')
        self.assertEqual(result.returncode, 3)
        self.assertIn('429', result.stderr)
        self.assertFalse((self.media / 'one.en.srt').exists())

    def test_unmatched_stem_exits_three(self):
        (self.media / 'need-me.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('Something Else')
        result = self.run_script(str(self.media), '--source', '@someone', '--plain')
        self.assertEqual(result.returncode, 3)
        self.assertIn('unresolved need-me', result.stderr)

    def test_id_override_skips_listing(self):
        (self.media / 'one.mkv').write_text('x')
        result = self.run_script(str(self.media), '--id', 'one=dQw4w9WgXcQ', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.media / 'one.en.srt').is_file())
        self.assertFalse((self.root / 'listing').exists())

    def test_plain_output_has_no_emoji(self):
        (self.media / 'one.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('One')
        result = self.run_script(str(self.media), '--source', '@someone', '--plain')
        glyphs = re.findall(r'[\U0001F300-\U0001FAFF\u2700-\u27BF\u2B00-\u2BFF\uFE0F]',
                            result.stdout + result.stderr)
        self.assertEqual(glyphs, [], result.stdout + result.stderr)

    def test_json_output_parses(self):
        (self.media / 'one.mkv').write_text('x')
        self.env['LISTING_JSON'] = listing('One')
        result = self.run_script(str(self.media), '--source', '@someone', '--json', '--quiet')
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload['summary'], {'present': 0, 'saved': 1, 'failed': 0,
                                             'unresolved': 0, 'dry_run': False})
        self.assertEqual(payload['missing'], ['one'])


if __name__ == '__main__':
    unittest.main()
