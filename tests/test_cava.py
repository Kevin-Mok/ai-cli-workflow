from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest import mock
import json
import math
import os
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

    def test_pywal_palette_builds_bottom_to_top_gradient(self):
        colors = {f'color{i}': f'#{i:02X}0000' for i in range(1, 7)}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'colors.json'
            path.write_text(json.dumps({'colors': colors}))
            stops = cava.load_pywal_stops(path)
        self.assertEqual([fraction for fraction, _ in stops],
                         [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        self.assertEqual([rgb for _, rgb in stops],
                         [(1, 0, 0), (2, 0, 0), (3, 0, 0),
                          (4, 0, 0), (5, 0, 0), (6, 0, 0)])
        self.assertEqual(cava.gradient_rgb(0.4, stops), (3, 0, 0))
        self.assertEqual(cava.gradient_rgb(-1, stops), (1, 0, 0))
        self.assertEqual(cava.gradient_rgb(2, stops), (6, 0, 0))

    def test_pywal_raw_scheme_colors_drive_gradient_over_static_repaired_palette(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            schemes = cache / 'schemes'
            schemes.mkdir()
            palette = cache / 'colors.json'
            wallpaper = '/wallpapers/city-lights.jpg'
            repaired = {f'color{i}': '#DF989A' for i in range(1, 7)}
            raw = {f'color{i}': f'#{i:02X}0000' for i in range(1, 7)}
            palette.write_text(json.dumps({'wallpaper': wallpaper, 'colors': repaired}))
            (schemes / '_wallpapers_city-lights_jpg_dark_None_0.8_1.1.0.json').write_text(
                json.dumps({'wallpaper': wallpaper, 'colors': raw}))
            stops = cava.load_pywal_stops(palette)
        self.assertEqual([rgb for _, rgb in stops],
                         [(1, 0, 0), (2, 0, 0), (3, 0, 0),
                          (4, 0, 0), (5, 0, 0), (6, 0, 0)])

    def test_pywal_palette_falls_back_when_raw_scheme_is_missing_or_malformed(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            schemes = cache / 'schemes'
            schemes.mkdir()
            palette = cache / 'colors.json'
            wallpaper = '/wallpapers/no-cache.png'
            repaired = {f'color{i}': f'#{i:02X}1010' for i in range(1, 7)}
            palette.write_text(json.dumps({'wallpaper': wallpaper, 'colors': repaired}))
            (schemes / '_wallpapers_no-cache_png_dark_None_0.8_1.1.0.json').write_text(
                json.dumps({'wallpaper': wallpaper, 'colors': {'color1': 'bad'}}))
            stops = cava.load_pywal_stops(palette)
        self.assertEqual([rgb for _, rgb in stops],
                         [(i, 16, 16) for i in range(1, 7)])

    def test_palette_watcher_changes_gradient_when_wallpaper_scheme_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            schemes = cache / 'schemes'
            schemes.mkdir()
            palette = cache / 'colors.json'
            repaired = {f'color{i}': '#DF989A' for i in range(1, 7)}
            stops_for_wallpaper = ('/wallpapers/a.jpg', (10, 0, 0))
            signature = None
            for index in range(2):
                wallpaper, rgb = stops_for_wallpaper if index == 0 else (
                    '/wallpapers/b.jpg', (0, 0, 20))
                palette.write_text(json.dumps({'wallpaper': wallpaper, 'colors': repaired}))
                raw = {f'color{i}': '#{:02X}{:02X}{:02X}'.format(*rgb) for i in range(1, 7)}
                name = f'_{wallpaper.lstrip("/").replace("/", "_")}_dark_None_0.8_1.1.0.json'
                (schemes / name).write_text(json.dumps({'wallpaper': wallpaper, 'colors': raw}))
                if signature is None:
                    signature = cava.palette_signature(palette)
                    self.assertEqual(cava.load_pywal_stops(palette)[0][1], rgb)
                else:
                    later = signature[0] + 1_000_000
                    os.utime(palette, ns=(later, later))
                    new_signature, stops = cava.reload_pywal_stops_if_changed(palette, signature)
                    self.assertNotEqual(new_signature, signature)
                    self.assertEqual(stops[0][1], rgb)

    def test_missing_or_malformed_pywal_palette_uses_default_gradient(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / 'missing.json'
            malformed = Path(directory) / 'colors.json'
            malformed.write_text('{"colors": {"color1": "not-a-color"}}')
            self.assertEqual(cava.load_pywal_stops(missing), cava.DEFAULT_STOPS)
            self.assertEqual(cava.load_pywal_stops(malformed), cava.DEFAULT_STOPS)

    def test_palette_watcher_reloads_on_rewrite_and_survives_partial_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'colors.json'
            first = {f'color{i}': f'#{i:02X}0000' for i in range(1, 7)}
            path.write_text(json.dumps({'colors': first}))
            signature = cava.palette_signature(path)
            self.assertEqual(
                cava.reload_pywal_stops_if_changed(path, signature),
                (signature, None),
            )

            second = {f'color{i}': f'#0000{i:02X}' for i in range(1, 7)}
            path.write_text(json.dumps({'colors': second}))
            later = signature[0] + 1_000_000
            os.utime(path, ns=(later, later))
            new_signature, stops = cava.reload_pywal_stops_if_changed(path, signature)
            self.assertNotEqual(new_signature, signature)
            self.assertEqual(stops[0][1], (0, 0, 1))
            self.assertEqual(stops[-1][1], (0, 0, 6))

            path.write_text('{"colors":')
            os.utime(path, ns=(later + 1_000_000, later + 1_000_000))
            self.assertEqual(
                cava.reload_pywal_stops_if_changed(path, new_signature),
                (new_signature, None),
            )

            path.unlink()
            self.assertEqual(
                cava.reload_pywal_stops_if_changed(path, new_signature),
                (None, cava.DEFAULT_STOPS),
            )

    def test_palette_reload_forces_full_screen_repaint(self):
        stdscr = mock.Mock()
        stops = cava.DEFAULT_STOPS
        with mock.patch.object(cava.curses, 'has_colors', return_value=True), \
                mock.patch.object(cava.curses, 'start_color'), \
                mock.patch.object(cava.curses, 'use_default_colors'), \
                mock.patch.object(cava.curses, 'init_pair'), \
                mock.patch.object(cava.curses, 'COLORS', 256, create=True):
            self.assertTrue(cava.apply_palette(stdscr, False, stops))
        stdscr.clearok.assert_called_once_with(True)

    def test_band_edges_cover_audible_log_range(self):
        edges = cava.band_edges(10, 48000)
        self.assertEqual(len(edges), 11)
        self.assertAlmostEqual(edges[0], 20)
        self.assertAlmostEqual(edges[-1], 16000)
        self.assertTrue(all(a < b for a, b in zip(edges, edges[1:])))


if __name__ == '__main__':
    unittest.main()
