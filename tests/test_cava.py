from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest import mock
import math
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_local/bin/executable_cava'
loader = SourceFileLoader('local_cava', str(SCRIPT))
cava = module_from_spec(spec_from_loader('local_cava', loader))
loader.exec_module(cava)


class CavaTest(unittest.TestCase):
    def test_monitor_and_parec_command_use_sink_monitor(self):
        self.assertEqual(cava.monitor_for_sink('alc897_dual_output'), 'alc897_dual_output.monitor')
        command = cava.capture_command('alc897_dual_output.monitor', rate=48000)
        self.assertEqual(command[:2], ['pw-cat', '--record'])
        self.assertEqual(command[command.index('--target') + 1], 'alc897_dual_output')
        self.assertEqual(command[command.index('--format') + 1], 'f32')
        self.assertEqual(command[command.index('--channels') + 1], '1')
        self.assertEqual(command[command.index('--rate') + 1], '48000')
        self.assertEqual(command[-1], '-')

    def test_discover_source_prefers_default_sink_monitor(self):
        with mock.patch.object(cava, 'run', return_value='desk\n') as run:
            self.assertEqual(cava.discover_source(), 'desk.monitor')
        run.assert_called_once_with('pactl', 'get-default-sink')

    def test_parse_cava_config_reads_general_input_options(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config'
            path.write_text('[general]\nbars = 24\nframerate = 60\nsensitivity = 150\n'
                            '[input]\nsource = custom.monitor\n')
            options = cava.parse_config(path)
        self.assertEqual(options['bars'], 24)
        self.assertEqual(options['framerate'], 60)
        self.assertEqual(options['sensitivity'], 1.5)
        self.assertEqual(options['source'], 'custom.monitor')

    def test_parse_config_accepts_installed_empty_config(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config'
            path.write_text('')
            self.assertEqual(cava.parse_config(path), {})

    def test_spectrum_sine_peaks_in_matching_log_band(self):
        rate, size = 44100, 4096
        t = np.arange(size) / rate
        samples = (0.5 * np.sin(2 * math.pi * 1000 * t)).astype(np.float32)
        levels = cava.spectrum_levels(samples, 16, rate, sensitivity=1.0)
        self.assertEqual(len(levels), 16)
        self.assertGreaterEqual(max(levels), 0.4)
        edges = cava.band_edges(16, rate)
        peak = max(range(16), key=lambda i: levels[i])
        self.assertLess(edges[peak], 1000)
        self.assertGreaterEqual(edges[peak + 1], 1000)

    def test_spectrum_silence_is_flat_and_sensitivity_raises_levels(self):
        quiet = np.zeros(4096, dtype=np.float32)
        self.assertEqual(cava.spectrum_levels(quiet, 12, 44100), [0.0] * 12)
        rate, size = 44100, 4096
        t = np.arange(size) / rate
        soft = (0.01 * np.sin(2 * math.pi * 440 * t)).astype(np.float32)
        low = max(cava.spectrum_levels(soft, 12, rate, sensitivity=1.0))
        high = max(cava.spectrum_levels(soft, 12, rate, sensitivity=2.0))
        self.assertGreater(high, low)

    def test_smoothing_falls_gradually_and_rises_immediately(self):
        self.assertEqual(cava.smooth_levels([0.8, 0.2], [0.3, 0.6], 0.5), [0.4, 0.6])
        self.assertAlmostEqual(cava.smooth_levels([0.8], [0.3])[0], 0.8 * 0.82)

    def test_render_bar_uses_eighth_block_tops_and_plain_ascii(self):
        self.assertEqual(cava.render_bar(0.0, 3), '   ')
        self.assertEqual(cava.render_bar(1.0, 2), '██')
        self.assertEqual(cava.render_bar(0.25, 2), '▄ ')
        self.assertEqual(cava.render_bar(0.5, 4, plain=True), '##  ')
        self.assertEqual(cava.render_bar(0.4, 1, plain=True), '#')

    def test_gradient_runs_green_to_yellow_to_red(self):
        low, mid, high = (cava.gradient_rgb(f) for f in (0.0, 0.8, 1.0))
        self.assertGreater(low[1], low[0])
        self.assertGreater(mid[0], low[0])
        self.assertGreater(high[0], high[1])

    def test_band_edges_cover_audible_log_range(self):
        edges = cava.band_edges(10, 48000)
        self.assertEqual(len(edges), 11)
        self.assertAlmostEqual(edges[0], 20)
        self.assertAlmostEqual(edges[-1], 16000)
        self.assertTrue(all(a < b for a, b in zip(edges, edges[1:])))


if __name__ == '__main__':
    unittest.main()
