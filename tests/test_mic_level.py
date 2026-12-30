"""Exercise the microphone level helper against synthetic wav fixtures.

The fixtures are written with the standard library so the test needs no sound
card, no microphone and no ffmpeg capture; ffmpeg only has to read the file.
"""
import importlib.machinery
import importlib.util
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_mic-level'
PROG = 'mic-level'


def load_module():
    sys.dont_write_bytecode = True  # keep the repo tree free of __pycache__ from the loader
    loader = importlib.machinery.SourceFileLoader('mic_level', str(SCRIPT))
    spec = importlib.util.spec_from_loader('mic_level', loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def write_tone(path, amplitude, seconds=1.0, rate=48000, silent=False):
    frames = int(rate * seconds)
    with wave.open(str(path), 'wb') as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        if silent:
            handle.writeframes(b'\x00\x00' * frames)
            return
        samples = []
        for index in range(frames):
            # A square wave keeps peak and average close, so the amplitude
            # maps predictably onto both measured levels.
            value = amplitude if (index // 24) % 2 == 0 else -amplitude
            samples.append(struct.pack('<h', value))
        handle.writeframes(b''.join(samples))


class MicLevelCliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()
        cls.ffmpeg = subprocess.run(['sh', '-c', 'command -v ffmpeg'], capture_output=True, text=True).stdout.strip()
        if not cls.ffmpeg:
            raise unittest.SkipTest('ffmpeg is required to analyse wav fixtures')

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def invoke(self, *arguments):
        return subprocess.run([sys.executable, str(SCRIPT), *arguments],
                              capture_output=True, text=True, timeout=120)

    def fixture(self, name, **kwargs):
        path = self.root / name
        write_tone(path, kwargs.pop('amplitude', 0), **kwargs)
        return path

    def test_help_uses_the_typed_name(self):
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'usage: {PROG}', result.stdout)
        self.assertIn('exit codes: 0 healthy', result.stdout)

    def test_unknown_flag_is_a_usage_error(self):
        result = self.invoke('--nonsense')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--nonsense', result.stderr)

    def test_missing_file_is_a_usage_error(self):
        missing = self.root / 'absent.wav'
        result = self.invoke('--analyze', str(missing))
        self.assertEqual(result.returncode, 2)
        self.assertIn(str(missing), result.stderr)

    def test_bad_seconds_is_a_usage_error(self):
        result = self.invoke('--seconds', '0')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--seconds', result.stderr)

    def test_healthy_recording_exits_zero_if_it_is_not_recording(self):
        path = self.fixture('loud.wav', amplitude=9000)
        result = self.invoke('--analyze', str(path), '--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['verdict'], 'healthy')
        self.assertGreater(report['peak_dbfs'], -20)
        self.assertGreater(report['mean_dbfs'], -45)

    def test_quiet_recording_exits_four(self):
        path = self.fixture('soft.wav', amplitude=60)
        result = self.invoke('--analyze', str(path), '--json')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(json.loads(result.stdout)['verdict'], 'quiet')

    def test_digital_silence_is_reported_as_silent(self):
        path = self.fixture('silence.wav', silent=True)
        result = self.invoke('--analyze', str(path), '--json')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(json.loads(result.stdout)['verdict'], 'silent')

    def test_full_scale_tone_is_reported_as_clipping(self):
        path = self.fixture('clip.wav', amplitude=32700)
        result = self.invoke('--analyze', str(path), '--json')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(json.loads(result.stdout)['verdict'], 'clipping')

    def test_plain_output_has_no_glyphs(self):
        path = self.fixture('plain.wav', amplitude=9000)
        result = self.invoke('--analyze', str(path), '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii(), result.stdout)
        self.assertNotIn('🎙', result.stdout)

    def test_quiet_suppresses_output(self):
        path = self.fixture('quiet.wav', amplitude=60)
        result = self.invoke('--analyze', str(path), '--quiet')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(result.stdout.strip(), '')

    def test_thresholds_can_be_lowered(self):
        path = self.fixture('soft2.wav', amplitude=60)
        result = self.invoke('--analyze', str(path), '--json',
                             '--min-peak', '-60', '--min-mean', '-70')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['verdict'], 'healthy')

    def test_parse_handles_digital_silence(self):
        mean, peak = self.module.parse_volumedetect(
            '[Parsed_volumedetect_0 @ 0x1] mean_volume: -inf dB\n'
            '[Parsed_volumedetect_0 @ 0x1] max_volume: -inf dB\n')
        self.assertEqual(mean, -96.0)
        self.assertEqual(peak, -96.0)

    def test_parse_requires_both_levels(self):
        with self.assertRaises(ValueError):
            self.module.parse_volumedetect('max_volume: -10.0 dB\n')

    def test_judge_boundaries(self):
        judge = self.module.judge
        self.assertEqual(judge(-30.0, -15.0), 'healthy')
        self.assertEqual(judge(-50.0, -15.0), 'quiet')
        self.assertEqual(judge(-30.0, -30.0), 'quiet')
        self.assertEqual(judge(-0.5, -0.2), 'clipping')
        self.assertEqual(judge(-90.0, -90.0), 'silent')


if __name__ == '__main__':
    unittest.main()
