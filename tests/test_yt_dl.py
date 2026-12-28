"""Offline CLI contract tests; no network or installed yt-dlp needed."""
import os
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_yt-dl'
URL = 'https://www.youtube.com/watch?v=oLOzkH0zVZo'
PLAYLIST_URL = 'https://www.youtube.com/playlist?list=PLfixture123'


class LauncherTest(unittest.TestCase):
    def test_deprecated_command_forwards_literals_and_status(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'bxyt'
            binary.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\nexit 42\n')
            binary.chmod(0o755)
            args = ['https://www.youtube.com/@FixtureChannel/videos', '--latest', '30',
                    '--srt', '--cookies-from-browser', 'chrome+gnomekeyring',
                    '--output-dir', '100% $(false)']
            result = subprocess.run([SCRIPT, *args], env={'PATH': directory, 'CLI_PLAIN': '1'},
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 42)
            self.assertEqual(result.stdout.splitlines(),
                             ['--plain', '--output-dir', '/mnt/linux-files-3/yt-vids', *args])
            self.assertIn('deprecated', result.stderr)
            self.assertIn('bxyt', result.stderr)
            self.assertTrue(result.stderr.isascii())
            self.assertNotIn('chrome', result.stderr)

    def test_missing_bxyt_explains_install(self):
        result = subprocess.run([SCRIPT, '--plain', '--help'], env={'PATH': '/nonexistent'},
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('install bxyt', result.stderr.lower())
        self.assertTrue(result.stderr.isascii())


class DownloaderFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        binary = shutil.which('bxyt')
        if not binary:
            self.skipTest('requires bxyt 0.2.0 or newer on PATH')
        (self.bin / 'bxyt').symlink_to(binary)
        self.output = self.root / 'output with spaces'
        self.env = dict(os.environ, PATH=str(self.bin), HOME=str(self.root))
        fake = self.bin / 'yt-dlp'
        fake.write_text(f'#!{sys.executable}\n' + '''
import json, os, pathlib, re, sys, unicodedata
from urllib.parse import parse_qs, urlsplit
a = sys.argv[1:]
with (pathlib.Path(os.environ['HOME']) / 'calls').open('a') as log:
    print(json.dumps(a), file=log)
if os.environ.get('EXPECT_COOKIE'):
    assert '--cookies-from-browser' in a, a
    assert a[a.index('--cookies-from-browser') + 1] == os.environ['EXPECT_COOKIE'], a
url = a[a.index('--') + 1] if '--' in a else ''
def video_id(u):
    parsed = urlsplit(u)
    if parsed.hostname == 'youtu.be':
        return parsed.path.removeprefix('/')
    return parse_qs(parsed.query).get('v', [''])[0]
TITLES = {'oLOzkH0zVZo': 'My VIDEO: A Great Day!', 'abcdefghijk': 'Second VIDEO: Another Day!'}
def slug(title):
    normalized = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', normalized.lower()).strip('-')[:160].rstrip('-') or 'video'
if '--flat-playlist' in a:
    assert '--dump-single-json' in a and '--skip-download' in a and '--ignore-config' in a, a
    channel = url == os.environ.get('EXPECTED_CHANNEL', 'https://www.youtube.com/@FixtureChannel/videos')
    assert channel or url == 'https://www.youtube.com/playlist?list=PLfixture123', a
    entries = [] if os.environ.get('EMPTY_PLAYLIST') else [
        {'id': vid, 'title': TITLES[vid]} for vid in ('oLOzkH0zVZo', 'abcdefghijk')]
    if channel:
        assert a[a.index('--playlist-end') + 1].isdigit(), a
        entries = entries[:int(a[a.index('--playlist-end') + 1])]
    elif '--playlist-end' in a:
        entries = entries[:int(a[a.index('--playlist-end') + 1])]
    print(json.dumps({'id': 'PLfixture123', 'title': 'Fixture Playlist',
                      'playlist_count': 0 if os.environ.get('EMPTY_PLAYLIST') else int(os.environ.get('PLAYLIST_COUNT', '2')),
                      'entries': entries}))
    sys.exit(0)
if '--print' in a and '%(title)+#U' in a[a.index('--print') + 1]:
    print(video_id(url))
    print(unicodedata.normalize('NFKD', os.environ.get('TITLE', TITLES[video_id(url)])))
    sys.exit(0)
if '--dump-single-json' in a:
    assert '--skip-download' in a and '--ignore-config' in a, a
    if os.environ.get('METADATA_WARNING'):
        print('WARNING: Some formats may be missing', file=sys.stderr)
    print(json.dumps({'id': video_id(url), 'title': TITLES.get(video_id(url), 'My VIDEO: A Great Day!'), 'formats': [
        {'vcodec': 'av01', 'acodec': 'none', 'width': 1920 if os.environ.get('ONLY_1080') else 3840, 'height': 1080 if os.environ.get('ONLY_1080') else 2160, 'fps': float(os.environ.get('SOURCE_FPS', '60')), 'url': 'https://example.invalid/video'},
        {'vcodec': 'avc1', 'acodec': 'none', 'width': 1920, 'height': 1080, 'fps': float(os.environ.get('SOURCE_FPS', '60')), 'url': 'https://example.invalid/low'}]}))
    sys.exit(0)
if '--write-subs' in a:
    assert '--skip-download' in a and '--ignore-config' in a and '--no-playlist' in a, a
    assert a[a.index('--sub-langs') + 1] == 'en', a
    assert a[a.index('--convert-subs') + 1] == 'srt', a
    assert a[a.index('--output') + 1] == slug(TITLES.get(video_id(url), 'My VIDEO: A Great Day!')) + '.%(ext)s', a
    if os.environ.get('SUB_FAIL'):
        print('fixture subtitle failure', file=sys.stderr)
        sys.exit(5)
    out_srt = pathlib.Path(a[a.index('--paths') + 1]) / (slug(TITLES.get(video_id(url), 'My VIDEO: A Great Day!')) + '.en.srt')
    out_srt.write_text('1\\n00:00:00,000 --> 00:00:01,000\\nfixture caption\\n')
    sys.exit(0)
required = ['--ignore-config', '--no-playlist', '--no-overwrites', '--no-simulate', '--no-write-info-json']
assert all(x in a for x in required), a
assert a[-2] == '--' and a[-1].startswith('https://www.youtube.com/watch?v='), a
title = os.environ.get('TITLE', TITLES[video_id(url)])
assert a[a.index('--output') + 1] == slug(title) + '.%(ext)s', a
assert a[a.index('--format') + 1] == 'bv*+ba/b', a
assert a[a.index('--merge-output-format') + 1] == 'mkv', a
assert a[a.index('--print') + 1] == 'after_move:%(.{id,filepath})j', a
if os.environ.get('FAIL_DOWNLOAD') or (os.environ.get('FAIL_SECOND_VIDEO') and video_id(url) == 'abcdefghijk'):
    print('fixture network failure', file=sys.stderr)
    sys.exit(7)
if '--progress' in a and '--no-progress' not in a:
    assert '--quiet' in a, a
    print('[download] 50.0% at 1MiB/s ETA 00:01', flush=True)
out = pathlib.Path(a[a.index('--paths') + 1]) / (slug(title) + '.mp4')
if not os.environ.get('MISSING_OUTPUT'):
    if not out.exists():
        out.write_bytes(b'' if os.environ.get('EMPTY_OUTPUT') else b'fixture media')
if not os.environ.get('NO_REPORT'):
    for _ in range(2 if os.environ.get('MULTIPLE_REPORTS') else 1):
        print(json.dumps({'id': video_id(url), 'filepath': str(out)}))
''')
        fake.chmod(0o755)
        (self.bin / 'ffmpeg').symlink_to('/bin/true')
        probe = self.bin / 'ffprobe'
        probe.write_text(f'#!{sys.executable}\n' + '''
import json, os, pathlib, sys
assert pathlib.Path(sys.argv[-1]).is_file(), sys.argv
low = os.environ.get('LOW_QUALITY') or os.environ.get('ONLY_1080')
print(json.dumps({'streams': [
    {'codec_type': 'video', 'width': 1920 if low else 3840,
     'height': 1080 if low else 2160, 'avg_frame_rate': '30/1' if os.environ.get('LOW_FPS') else os.environ.get('PROBE_FPS', '60/1')},
    {'codec_type': 'subtitle' if os.environ.get('NO_AUDIO') else 'audio'}]}))
''')
        probe.chmod(0o755)
        (self.bin / 'node').symlink_to('/bin/true')

    def invoke(self, *args):
        self.assertTrue(SCRIPT.exists(), 'scripts/yt-dl is not implemented')
        return subprocess.run([str(SCRIPT), *args],
                              env=self.env, capture_output=True, text=True)

    def calls(self):
        return [json.loads(line) for line in (self.root / 'calls').read_text().splitlines()]


class DownloaderTest(DownloaderFixture):
    def test_title_slug_is_safe_lowercase_kebab_case(self):
        for title, stem in [('Café / HELLO: 100%!', 'cafe-hello-100'), ('🎵', 'video'),
                            ('a' * 500, 'a' * 160)]:
            self.env['TITLE'] = title
            result = self.invoke(URL, '-o', str(self.output))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(Path(result.stdout.strip()).stem, stem)

    def test_help_without_dependencies(self):
        for tool in ('yt-dlp', 'ffmpeg', 'ffprobe', 'node'):
            (self.bin / tool).unlink()
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('output-dir', result.stdout)

    def test_rejects_missing_and_non_video_urls(self):
        for args in [(), ('--bad',), ('https://example.com/watch?v=oLOzkH0zVZo',),
                     ('https://youtube.com/playlist?list=abc',),
                     ('https://youtube.com.evil.test/watch?v=oLOzkH0zVZo',),
                     ('file:///tmp/video',)]:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args).returncode, 2)

    def test_download_with_spaces_and_playlist_removed(self):
        result = self.invoke(URL + '&list=ignored', '--output-dir', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.output / 'my-video-a-great-day.mp4'
        self.assertEqual(result.stdout.strip(), str(target))
        self.assertTrue(target.is_file())
        self.assertEqual(list(self.output.glob('*.json')), [])

    def test_short_url_normalized(self):
        result = self.invoke('https://youtu.be/oLOzkH0zVZo?t=1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_percentage_progress_on_stderr(self):
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('50.0%', result.stderr)
        self.assertIn('Checking saved media', result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.output / 'my-video-a-great-day.mp4'))

    def test_immediate_4k_verification(self):
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('4K', result.stderr)
        self.assertIn('VERIFIED', result.stderr)
        self.assertEqual(len(result.stdout.strip().splitlines()), 1)

    def test_existing_lower_resolution_is_not_success(self):
        self.output.mkdir()
        target = self.output / 'my-video-a-great-day.mp4'
        target.write_bytes(b'old 1080p file')
        (self.output / 'oLOzkH0zVZo.info.json').write_text('{"height": 1080}')
        self.env['LOW_QUALITY'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('2160', result.stderr)
        self.assertEqual(target.read_bytes(), b'old 1080p file')
        self.assertEqual(result.stdout, '')
        self.assertTrue((self.output / 'my-video-a-great-day.mp4').is_file())

    def test_lower_fps_is_not_highest_quality(self):
        self.env['LOW_FPS'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('fps', result.stderr)

    def test_incomplete_format_list_cannot_claim_verified(self):
        self.env['METADATA_WARNING'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('VERIFIED', result.stderr)

    def test_highest_available_1080_reports_no_4k(self):
        self.env['ONLY_1080'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('4K not reported', result.stderr)

    def test_fractional_fps_and_invalid_fps(self):
        self.env['PROBE_FPS'] = '60000/1001'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.env['PROBE_FPS'] = '0/0'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('VERIFIED', result.stderr)

    def test_nominal_30_fps_accepts_small_timing_variation(self):
        self.env['SOURCE_FPS'] = '30'
        self.env['PROBE_FPS'] = '3726/125'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('29.808 fps', result.stderr)
        self.assertIn('VERIFIED', result.stderr)

    def test_nominal_30_fps_rejects_meaningful_loss(self):
        self.env['SOURCE_FPS'] = '30'
        for rate in ('29/1', '25/1', '24/1'):
            with self.subTest(rate=rate):
                self.env['PROBE_FPS'] = rate
                result = self.invoke(URL, '-o', str(self.output))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('quality check FAILED', result.stderr)

    def test_missing_audio_fails_quality_check(self):
        self.env['NO_AUDIO'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('lacks video or audio', result.stderr)

    def test_existing_media_preserved(self):
        self.output.mkdir()
        target = self.output / 'my-video-a-great-day.mp4'
        target.write_bytes(b'original media')
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(target.read_bytes(), b'original media')

    def test_missing_dependencies(self):
        for dependency in ['yt-dlp', 'ffmpeg', 'ffprobe']:
            with self.subTest(dependency=dependency):
                path = self.bin / dependency
                renamed = self.bin / (dependency + '.disabled')
                path.rename(renamed)
                result = self.invoke(URL, '-o', str(self.output))
                renamed.rename(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn(dependency, result.stderr)

    def test_downloader_failure_propagates(self):
        self.env['FAIL_DOWNLOAD'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 7)
        self.assertIn('exit 7', result.stderr)
        self.assertNotIn('fixture network failure', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_missing_artifact_is_failure(self):
        self.env['MISSING_OUTPUT'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')

    def test_empty_artifact_is_failure(self):
        self.env['EMPTY_OUTPUT'] = '1'
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')

    def test_ambiguous_or_missing_report_is_failure(self):
        for mode in ('NO_REPORT', 'MULTIPLE_REPORTS'):
            with self.subTest(mode=mode):
                self.env[mode] = '1'
                result = self.invoke(URL, '-o', str(self.output))
                del self.env[mode]
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')

    def test_output_metacharacters_are_literal(self):
        target = self.root / '100% $(touch injected); destination'
        result = self.invoke(URL, '-o', str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(Path(result.stdout.strip()).parent, target)

    def test_output_is_file(self):
        self.output.write_text('keep')
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.output.read_text(), 'keep')

    def test_playlist_downloads_every_entry_in_order(self):
        result = self.invoke('--playlist', URL + '&list=PLfixture123', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines(), [
            str(self.output / 'my-video-a-great-day.mp4'),
            str(self.output / 'second-video-another-day.mp4')])
        self.assertIn('[1/2]', result.stderr)
        self.assertIn('[2/2]', result.stderr)
        self.assertIn('playlist finished: 2/2', result.stderr)
        self.assertTrue((self.output / 'second-video-another-day.mp4').is_file())

    def test_playlist_flag_accepts_playlist_only_url(self):
        result = self.invoke('--playlist', PLAYLIST_URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.strip().splitlines()), 2)

    def test_playlist_url_without_flag_hints_at_playlist_mode(self):
        result = self.invoke(PLAYLIST_URL)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--playlist', result.stderr)

    def test_playlist_flag_rejects_urls_without_a_playlist(self):
        result = self.invoke('--playlist', URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')

    def test_playlist_entry_failure_continues_to_next_video(self):
        self.env['FAIL_SECOND_VIDEO'] = '1'
        result = self.invoke('--playlist', URL + '&list=PLfixture123', '-o', str(self.output))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines(),
                         [str(self.output / 'my-video-a-great-day.mp4')])
        self.assertIn('FAILED [2/2] abcdefghijk', result.stderr)
        self.assertIn('playlist finished: 1/2', result.stderr)
        self.assertTrue((self.output / 'my-video-a-great-day.mp4').is_file())

    def test_playlist_incomplete_listing_is_failure(self):
        self.env['PLAYLIST_COUNT'] = '3'
        result = self.invoke('--playlist', URL + '&list=PLfixture123', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('incomplete', result.stderr)

    def test_playlist_without_entries_is_failure(self):
        self.env['EMPTY_PLAYLIST'] = '1'
        result = self.invoke('--playlist', PLAYLIST_URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('no downloadable entries', result.stderr)

    def test_cookies_from_browser_forwarded_to_every_yt_dlp_call(self):
        self.env['EXPECT_COOKIE'] = 'chrome'
        result = self.invoke(URL, '--cookies-from-browser', 'chrome', '--srt',
                             '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.output / 'my-video-a-great-day.en.srt').is_file())

    def test_cookies_from_browser_rejects_dash_prefixed_value(self):
        result = self.invoke(URL, '--cookies-from-browser=-nope', '-o', str(self.output))
        self.assertEqual(result.returncode, 2)
        self.assertIn('--cookies-from-browser', result.stderr)

    def test_srt_flag_saves_english_srt_beside_video(self):
        result = self.invoke(URL, '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.output / 'my-video-a-great-day.en.srt').is_file())
        self.assertIn('subtitles saved', result.stderr.lower())
        self.assertEqual(result.stdout.strip(), str(self.output / 'my-video-a-great-day.mp4'))

    def test_no_srt_by_default(self):
        result = self.invoke(URL, '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.output.glob('*.srt')), [])

    def test_subtitle_failure_does_not_fail_verified_video(self):
        self.env['SUB_FAIL'] = '1'
        result = self.invoke(URL, '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.output.glob('*.srt')), [])
        self.assertIn('No English subtitles saved', result.stderr)
        self.assertNotIn('fixture subtitle failure', result.stderr)

    def test_playlist_with_srt_saves_each_entry(self):
        result = self.invoke('--playlist', URL + '&list=PLfixture123', '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.output / 'my-video-a-great-day.en.srt').is_file())
        self.assertTrue((self.output / 'second-video-another-day.en.srt').is_file())
        self.assertIn('playlist finished: 2/2', result.stderr)

    def test_playlist_latest_limits_entries_and_respects_reported_count(self):
        result = self.invoke('--playlist', PLAYLIST_URL, '--latest', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines(),
                         [str(self.output / 'my-video-a-great-day.mp4')])
        self.assertIn('playlist finished: 1/1', result.stderr)
        self.assertEqual(self.invoke(PLAYLIST_URL, '--latest', '0').returncode, 2)

    def test_channel_url_parsing_normalizes_tabs(self):
        for raw, expected in [
            ('https://www.youtube.com/@xQcOW/videos',
             'https://www.youtube.com/@xQcOW/videos'),
            ('https://www.youtube.com/@xQcOW/',
             'https://www.youtube.com/@xQcOW/videos'),
            ('https://youtube.com/@xQcOW/shorts?si=ignored',
             'https://www.youtube.com/@xQcOW/shorts'),
            ('https://m.youtube.com/@xQcOW/streams',
             'https://www.youtube.com/@xQcOW/streams'),
            ('https://www.youtube.com/channel/UCfixture123/videos',
             'https://www.youtube.com/channel/UCfixture123/videos'),
            ('https://www.youtube.com/c/FixtureName',
             'https://www.youtube.com/c/FixtureName/videos'),
            ('https://www.youtube.com/user/fixture',
             'https://www.youtube.com/user/fixture/videos'),
        ]:
            with self.subTest(raw=raw):
                self.env['EXPECTED_CHANNEL'] = expected
                result = self.invoke(raw, '-o', str(self.output))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([a[-1] for a in self.calls() if '--flat-playlist' in a][-1], expected)
        for raw in ('https://www.youtube.com/@xQcOW/about',
                    'https://example.com/@xQcOW/videos',
                    'https://www.youtube.com/@/videos'):
            with self.subTest(raw=raw):
                self.assertEqual(self.invoke(raw, '-o', str(self.output)).returncode, 2)

    def test_channel_downloads_latest_and_archive_skips_on_rerun(self):
        channel = 'https://www.youtube.com/@FixtureChannel/videos'
        first = self.invoke(channel, '--latest', '1', '--srt', '-o', str(self.output))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout.strip().splitlines(),
                         [str(self.output / 'my-video-a-great-day.mp4')])
        archive = self.output / '.yt-dl-archive'
        self.assertEqual(archive.read_text(), 'youtube oLOzkH0zVZo\n')
        self.assertIn('channel finished: 1 downloaded, 0 already archived, 0 failed', first.stderr)
        second = self.invoke(channel, '--latest', '2', '--srt', '-o', str(self.output))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout.strip().splitlines(),
                         [str(self.output / 'second-video-another-day.mp4')])
        self.assertIn('already archived', second.stderr)
        self.assertIn('channel finished: 1 downloaded, 1 already archived, 0 failed', second.stderr)
        self.assertEqual(archive.read_text(), 'youtube oLOzkH0zVZo\nyoutube abcdefghijk\n')
        third = self.invoke(channel, '--latest', '2', '-o', str(self.output))
        self.assertEqual(third.returncode, 0, third.stderr)
        self.assertEqual(third.stdout, '')
        self.assertIn('channel finished: 0 downloaded, 2 already archived, 0 failed', third.stderr)

    def test_channel_defaults_to_latest_30_and_failure_is_not_archived(self):
        self.env['FAIL_SECOND_VIDEO'] = '1'
        result = self.invoke('https://www.youtube.com/@FixtureChannel/videos',
                             '-o', str(self.output))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines(),
                         [str(self.output / 'my-video-a-great-day.mp4')])
        self.assertIn('FAILED [2/2] abcdefghijk', result.stderr)
        self.assertIn('channel finished: 1 downloaded, 0 already archived, 1 failed', result.stderr)
        self.assertEqual((self.output / '.yt-dl-archive').read_text(), 'youtube oLOzkH0zVZo\n')

    def test_channel_without_entries_is_failure(self):
        self.env['EMPTY_PLAYLIST'] = '1'
        result = self.invoke('https://www.youtube.com/@FixtureChannel/videos',
                             '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('no downloadable entries', result.stderr)


if __name__ == '__main__':
    unittest.main()
