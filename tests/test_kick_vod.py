"""Offline CLI contract tests; no network or installed yt-dlp needed."""
import calendar
import contextlib
import io
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path
from unittest import mock
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_kick-vod'
UUID1 = '01a25772-e408-7433-a9a7-4fc7a1417baa'
UUID2 = '01a25d3b-8ed0-7caf-8dd1-42e5aed02af5'
UUID3 = '01a2626b-02f0-75c1-b36c-362d737a2d9f'
T1 = calendar.timegm((2026, 12, 8, 18, 0, 0))
T2, T3 = T1 + 86400, T1 + 2 * 86400
VODS = [  # newest first, like the kick.com videos grid
    {'id': UUID3, 'title': '📸LIVE📸ALERT📸THE GAME AWARDS📸ARE HERE📸IMPORTANT',
     'duration': 24842, 'timestamp': T3, 'view_count': 122200},
    {'id': UUID2, 'title': '🍥LIVE🍥ALERT🍥DRAMA🍥NEWS🍥VIDEOS🍥LOCK IN🍥GAMES',
     'duration': 33331, 'timestamp': T2, 'view_count': 92800},
    {'id': UUID1, 'title': '🩳LIVE🩳CLICK🩳DRAMA🩳NEWS🩳VIDEOS🩳GAMES🩳THINGS🩳STUFF🩳IMPORTANT BROADCAST🩳',
     'duration': 37841, 'timestamp': T1, 'view_count': 99098},
]
FIXTURES = {v['id']: {'title': v['title'], 'duration': v['duration'],
                      'timestamp': v['timestamp'], 'views': v['view_count']}
            for v in VODS}


def local_date(ts):
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d')


def slug(title):
    normalized = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', normalized.lower()).strip('-')[:160].rstrip('-') or 'video'


def vod_stem(vod, sample=0):
    stem = f"{local_date(vod['timestamp'])}_{slug(vod['title'])[:60]}_{vod['id'].split('-')[0]}"
    return stem + (f'-sample{sample}s' if sample else '')


FAKE_YTDLP = '''
import json, os, pathlib, re, sys, unicodedata
from datetime import datetime
a = sys.argv[1:]
url = a[a.index('--') + 1] if '--' in a else ''
assert url.startswith('https://kick.com/'), a
FIX = json.loads(os.environ['KICK_FIXTURES'])
def slug(title):
    normalized = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', normalized.lower()).strip('-')[:160].rstrip('-') or 'video'
def uuid_of(u):
    return u.rstrip('/').rsplit('/', 1)[-1].lower()
if '--flat-playlist' in a:
    assert '--dump-single-json' in a and '--skip-download' in a and '--ignore-config' in a, a
    assert a[a.index('--playlist-end') + 1] == '50', a
    if os.environ.get('LIST_FAIL'):
        print('fixture listing failure', file=sys.stderr)
        sys.exit(9)
    if os.environ.get('LIST_MARKER'):
        pathlib.Path(os.environ['LIST_MARKER']).write_text('listed')
    print(json.dumps({'entries': json.loads(os.environ['KICK_LISTING'])}))
    sys.exit(0)
if '--dump-single-json' in a:
    assert '--skip-download' in a and '--no-playlist' in a and '--ignore-config' in a, a
    print('WARNING: [kick:vod] The extractor is attempting impersonation', file=sys.stderr)
    vid = uuid_of(url)
    if vid not in FIX or os.environ.get('METADATA_FAIL'):
        print('fixture metadata failure', file=sys.stderr)
        sys.exit(9)
    item = FIX[vid]
    print(json.dumps({'id': vid + os.environ.get('METADATA_ID_SUFFIX', ''),
                      'title': item['title'], 'duration': item['duration'],
                      'timestamp': item['timestamp'], 'view_count': item['views'], 'formats': [
        {'vcodec': 'avc1', 'acodec': 'mp4a', 'width': 1920, 'height': 1080,
         'fps': float(os.environ.get('SOURCE_FPS', '60')), 'url': 'https://example.invalid/high'},
        {'vcodec': 'avc1', 'acodec': 'mp4a', 'width': 1280, 'height': 720, 'fps': 60.0,
         'url': 'https://example.invalid/low'}]}))
    sys.exit(0)
required = ['--ignore-config', '--no-playlist', '--no-overwrites', '--no-simulate', '--no-write-info-json', '--no-warnings']
assert all(x in a for x in required), a
assert a[-2] == '--' and '/videos/' in a[-1], a
vid = uuid_of(url)
assert vid in FIX, a
assert a[a.index('--format') + 1] == 'bv*+ba/b', a
assert a[a.index('--format-sort') + 1] == 'res,fps' and '--format-sort-force' in a, a
assert a[a.index('--merge-output-format') + 1] == 'mp4', a
assert a[a.index('--concurrent-fragments') + 1] == '5', a
assert '--write-subs' not in a and '--write-auto-subs' not in a, a
item = FIX[vid]
stem = datetime.fromtimestamp(item['timestamp']).strftime('%Y-%m-%d') + '_' \\
       + slug(item['title'])[:60] + '_' + vid.split('-')[0]
if '--download-sections' in a:
    assert a[a.index('--download-sections') + 1] == os.environ['SAMPLE_EXPECT'], a
    stem += '-sample' + os.environ['SAMPLE_SECONDS'] + 's'
assert a[a.index('--output') + 1] == stem + '.%(ext)s', (a, stem)
out = pathlib.Path(a[a.index('--paths') + 1]) / (stem + '.mp4')
if os.environ.get('FAIL_DOWNLOAD') or os.environ.get('FAIL_UUID') == vid:
    print('fixture network failure', file=sys.stderr)
    sys.exit(7)
if not os.environ.get('MISSING_OUTPUT') and not out.exists():
    out.write_bytes(b'' if os.environ.get('EMPTY_OUTPUT') else b'fixture media')
if not os.environ.get('NO_REPORT'):
    report = pathlib.Path(a[a.index('--print-to-file') + 2])
    report.write_text(str(out) + chr(10))
    if os.environ.get('MULTIPLE_REPORTS'):
        report.write_text((str(out) + chr(10)) * 2)
'''

FAKE_FFPROBE = '''
import json, os, pathlib, sys
assert pathlib.Path(sys.argv[-1]).is_file(), sys.argv
low = os.environ.get('LOW_QUALITY')
print(json.dumps({'streams': [
    {'codec_type': 'video', 'width': 1280 if low else 1920, 'height': 720 if low else 1080,
     'avg_frame_rate': os.environ.get('PROBE_FPS', '60/1')},
    {'codec_type': 'subtitle' if os.environ.get('NO_AUDIO') else 'audio'}]}))
'''

FAKE_SYSTEMD_RUN = '''
import json, os, sys
capture = os.environ.get('SYSTEMD_RUN_CAPTURE')
if capture:
    with open(capture, 'a') as handle:
        handle.write(json.dumps({'argv': sys.argv[1:]}) + chr(10))
sys.exit(0)
'''

FAKE_SYSTEMCTL = '''
import os, sys
if 'is-active' in sys.argv[1:]:
    print('inactive')
    sys.exit(3)
capture = os.environ.get('SYSTEMCTL_CAPTURE')
if 'set-property' in sys.argv[1:]:
    if capture:
        with open(capture, 'a') as handle:
            handle.write(' '.join(sys.argv[1:]) + chr(10))
    sys.exit(0)
sys.exit(1)
'''


class KickVodTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.output = self.root / 'output with spaces'
        self.capture = self.root / 'systemd-run.json'
        self.systemctl_capture = self.root / 'systemctl.log'
        self.env = dict(os.environ, PATH=str(self.bin), HOME=str(self.root),
                        KICK_FIXTURES=json.dumps(FIXTURES),
                        KICK_LISTING=json.dumps(VODS),
                        KICK_VOD_CPU_CORES='12',
                        SYSTEMD_RUN_CAPTURE=str(self.capture),
                        SYSTEMCTL_CAPTURE=str(self.systemctl_capture))
        for name, body in (('yt-dlp', FAKE_YTDLP), ('ffprobe', FAKE_FFPROBE),
                           ('systemd-run', FAKE_SYSTEMD_RUN), ('systemctl', FAKE_SYSTEMCTL)):
            fake = self.bin / name
            fake.write_text(f'#!{sys.executable}\n' + body)
            fake.chmod(0o755)
        (self.bin / 'ffmpeg').symlink_to('/bin/true')
        (self.bin / 'whisper').symlink_to('/bin/true')

    def invoke(self, *args):
        self.assertTrue(SCRIPT.exists(), 'scripts/kick-vod is not implemented')
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              env=self.env, capture_output=True, text=True)

    def run_jobs(self):
        if not self.capture.exists():
            return []
        return [json.loads(line) for line in self.capture.read_text().splitlines() if line]

    def test_filename_stem_uses_local_date_slug_and_uuid(self):
        functions = runpy.run_path(str(SCRIPT))
        self.assertEqual(functions['vod_stem'](dict(VODS[2])),
                         f"{local_date(T1)}_{slug(VODS[2]['title'])[:60]}_01a25772")
        emoji_only = functions['vod_stem'](
            {'id': UUID1, 'title': '🩳🩳', 'timestamp': T1})
        self.assertIn('_video_01a25772', emoji_only)

    def test_help_without_dependencies(self):
        self.env['PATH'] = ''
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('output-dir', result.stdout)

    def test_rejects_invalid_channels_urls_and_missing_selectors(self):
        bad = [('https://kick.com/xqc',), ('XQC',), ('x qc',), ('xqc/videos',),
               ('xqc',), ('xqc', '--date', '2026-13-40'),
               ('xqc', '--url', 'https://kick.com/xqc/video/' + UUID1),
               ('xqc', '--url', 'https://www.youtube.com/watch?v=x'),
               ('--url', 'https://kick.com/xqc/videos/not-a-uuid')]
        for args in bad:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args).returncode, 2)

    def test_list_shows_recent_vods_newest_first(self):
        result = self.invoke('xqc', '--list')
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(len(lines), 5)
        for text in ('06:54:02', '09:15:31', '10:30:41', '122.2K', '99.1K', '92.8K'):
            self.assertIn(text, result.stdout)
        self.assertLess(result.stdout.index('06:54:02'), result.stdout.index('10:30:41'))
        self.assertIn('...', result.stdout)
        self.assertNotIn('BROADCAST', result.stdout)
        self.assertIn('Select with --index', result.stderr)

    def test_list_plain_output_has_no_emoji(self):
        result = self.invoke('xqc', '--list', '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('📋', result.stdout)
        self.assertNotIn('🎬', result.stderr)

    def test_index_selects_newest_vod(self):
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.output / (vod_stem(VODS[0]) + '.mp4')
        self.assertEqual(result.stdout.strip(), str(target))
        self.assertTrue(target.is_file())
        self.assertIn('VERIFIED', result.stderr)
        self.assertEqual(list(self.output.glob('*.json')), [])

    def test_index_out_of_range_fails_with_hint(self):
        result = self.invoke('xqc', '--index', '99', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('--list', result.stderr)

    def test_index_selects_multiple_vods_in_order(self):
        result = self.invoke('xqc', '--index', '3', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines(), [
            str(self.output / (vod_stem(VODS[2]) + '.mp4')),
            str(self.output / (vod_stem(VODS[0]) + '.mp4'))])
        self.assertIn('[1/2]', result.stderr)
        self.assertIn('kick-vods finished: 2/2', result.stderr)

    def test_date_selects_every_vod_started_that_day(self):
        result = self.invoke('xqc', '--date', local_date(T1), '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.output / (vod_stem(VODS[2]) + '.mp4')))

    def test_date_without_match_lists_available_dates(self):
        result = self.invoke('xqc', '--date', '2020-01-01', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertIn(local_date(T1), result.stderr)
        self.assertIn('no VOD', result.stderr)

    def test_title_match_is_case_insensitive_and_unique(self):
        result = self.invoke('xqc', '--title-match', 'CLICK', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.output / (vod_stem(VODS[2]) + '.mp4')))

    def test_title_match_ambiguity_and_miss_fail(self):
        for text, expected in (('live', 'matches 3'), ('zzz', 'no VOD title contains')):
            with self.subTest(text=text):
                result = self.invoke('xqc', '--title-match', text, '-o', str(self.output))
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertIn(expected, result.stderr)

    def test_url_downloads_without_listing(self):
        marker = self.root / 'listing.marker'
        self.env['LIST_MARKER'] = str(marker)
        result = self.invoke('--url', f'https://kick.com/xqc/videos/{UUID1}', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.output / (vod_stem(VODS[2]) + '.mp4')))
        self.assertFalse(marker.exists())

    def test_url_with_channel_argument_is_rejected(self):
        result = self.invoke('xqc', '--url', f'https://kick.com/xqc/videos/{UUID1}')
        self.assertEqual(result.returncode, 2)

    def test_sample_downloads_opening_section(self):
        self.env['SAMPLE_EXPECT'] = '*00:00:00-00:02:00'
        self.env['SAMPLE_SECONDS'] = '120'
        result = self.invoke('xqc', '--index', '3', '--sample', '120', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.output / (vod_stem(VODS[2], sample=120) + '.mp4')
        self.assertTrue(target.is_file())
        self.assertEqual(result.stdout.strip(), str(target))

    def test_sample_rejects_list_and_bad_bounds(self):
        bad = [('xqc', '--list', '--sample', '60'), ('xqc', '--index', '1', '--sample', '10'),
               ('xqc', '--index', '1', '--sample', '99999')]
        for args in bad:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args).returncode, 2)

    def test_benign_kick_warnings_hidden_on_success(self):
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('impersonation', result.stderr)

    def test_details_flag_shows_suppressed_diagnostics(self):
        result = self.invoke('xqc', '--index', '1', '--details', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('impersonation', result.stderr)

    def test_default_output(self):
        main = runpy.run_path(str(SCRIPT))['main']
        with mock.patch.object(sys, 'argv', [str(SCRIPT), 'xqc', '--index', '1']), \
                mock.patch('shutil.which', return_value='/fixture/tool'), \
                mock.patch.object(Path, 'mkdir', autospec=True,
                                  side_effect=OSError('stop before filesystem writes')) as mkdir, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(), 1)
        mkdir.assert_called_once_with(Path('/mnt/linux-files-3/kick-vods'),
                                      parents=True, exist_ok=True)

    def test_existing_media_preserved(self):
        self.output.mkdir()
        target = self.output / (vod_stem(VODS[0]) + '.mp4')
        target.write_bytes(b'original media')
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(target.read_bytes(), b'original media')

    def test_low_resolution_fails_quality_check(self):
        self.env['LOW_QUALITY'] = '1'
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertIn('quality check FAILED', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_missing_audio_fails_quality_check(self):
        self.env['NO_AUDIO'] = '1'
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertIn('lacks video or audio', result.stderr)

    def test_invalid_probe_fps_fails(self):
        self.env['PROBE_FPS'] = '0/0'
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('VERIFIED', result.stderr)

    def test_metadata_id_mismatch_fails(self):
        self.env['METADATA_ID_SUFFIX'] = 'x'
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertIn('mismatch', result.stderr)

    def test_downloader_failure_propagates(self):
        self.env['FAIL_DOWNLOAD'] = '1'
        result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
        self.assertEqual(result.returncode, 7)
        self.assertIn('fixture network failure', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_batch_continues_after_failure(self):
        self.env['FAIL_UUID'] = UUID2
        result = self.invoke('xqc', '--index', '1', '2', '-o', str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip().splitlines(),
                         [str(self.output / (vod_stem(VODS[0]) + '.mp4'))])
        self.assertIn(f'FAILED [2/2] {UUID2}', result.stderr)
        self.assertIn('kick-vods finished: 1/2', result.stderr)

    def test_missing_artifact_report_failures(self):
        for mode in ('MISSING_OUTPUT', 'EMPTY_OUTPUT', 'NO_REPORT', 'MULTIPLE_REPORTS'):
            with self.subTest(mode=mode):
                self.env[mode] = '1'
                result = self.invoke('xqc', '--index', '1', '-o', str(self.output))
                del self.env[mode]
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')

    def test_missing_dependencies(self):
        for dependency in ('yt-dlp', 'ffmpeg', 'ffprobe'):
            with self.subTest(dependency=dependency):
                path = self.bin / dependency
                renamed = self.bin / (dependency + '.disabled')
                path.rename(renamed)
                result = self.invoke('xqc', '--index', '1')
                renamed.rename(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn(dependency, result.stderr)

    def test_srt_launches_capped_background_job_after_download(self):
        result = self.invoke('xqc', '--index', '3', '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('transcription queued', result.stderr)
        jobs = self.run_jobs()
        self.assertEqual(len(jobs), 1)
        argv = jobs[0]['argv']
        for flag in ('--user', '--slice=kick-srt.slice', '--unit=kick-srt-01a25772', '--collect'):
            self.assertIn(flag, argv)
        for prop in ('Nice=19', 'IOSchedulingClass=idle'):
            index = argv.index('-p')
            self.assertIn(prop, argv)
        command = argv[argv.index('-c') + 1]
        stem = vod_stem(VODS[2])
        artifact = self.output / (stem + '.mp4')
        tmp = self.output / '.kick-srt-01a25772'
        for fragment in (f'whisper "{artifact}"', '--model small.en', '--language en',
                         '--task transcribe', '--output_format srt', '--fp16 False',
                         '--condition_on_previous_text False', '--beam_size 1',
                         '--temperature 0', f'--output_dir "{tmp}"',
                         f'mv "{tmp}/{stem}.srt" "{self.output}/{stem}.en.srt"',
                         f'rm -rf "{tmp}"'):
            self.assertIn(fragment, command)
        set_property = self.systemctl_capture.read_text().strip()
        self.assertIn('kick-srt.slice', set_property)
        self.assertIn('CPUQuota=300%', set_property)
        self.assertIn('MemoryMax=25%', set_property)

    def test_srt_model_flag_passes_through(self):
        result = self.invoke('xqc', '--index', '3', '--srt', '--srt-model', 'base.en',
                             '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        command = self.run_jobs()[0]['argv']
        script = command[command.index('-c') + 1]
        self.assertIn('--model base.en', script)

    def test_srt_requires_whisper_dependency(self):
        renamed = self.bin / 'whisper.disabled'
        (self.bin / 'whisper').rename(renamed)
        result = self.invoke('xqc', '--index', '3', '--srt', '-o', str(self.output))
        renamed.rename(self.bin / 'whisper')
        self.assertEqual(result.returncode, 1)
        self.assertIn('whisper', result.stderr)

    def test_srt_without_systemd_run_warns_and_succeeds(self):
        renamed = self.bin / 'systemd-run.disabled'
        (self.bin / 'systemd-run').rename(renamed)
        result = self.invoke('xqc', '--index', '3', '--srt', '-o', str(self.output))
        renamed.rename(self.bin / 'systemd-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('systemd-run', result.stderr)
        self.assertEqual(self.run_jobs(), [])

    def test_srt_skips_existing_srt(self):
        self.output.mkdir()
        stem = vod_stem(VODS[2])
        (self.output / f'{stem}.en.srt').write_text('1\n00:00:00,000 --> 00:00:01,000\nold\n')
        result = self.invoke('xqc', '--index', '3', '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('already exists', result.stderr)
        self.assertEqual(self.run_jobs(), [])

    def test_srt_with_list_fails(self):
        result = self.invoke('xqc', '--list', '--srt')
        self.assertEqual(result.returncode, 2)

    def test_srt_batch_queues_one_job_per_vod(self):
        result = self.invoke('xqc', '--index', '3', '1', '--srt', '-o', str(self.output))
        self.assertEqual(result.returncode, 0, result.stderr)
        units = [job['argv'] for job in self.run_jobs()]
        self.assertIn('--unit=kick-srt-01a25772', units[0])
        self.assertIn('--unit=kick-srt-01a2626b', units[1])


if __name__ == '__main__':
    unittest.main()
