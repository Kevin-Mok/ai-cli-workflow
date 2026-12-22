#!/usr/bin/env python3
"""Monitor geometry reads must be cached: every xrandr probe costs ~220ms of X server time."""
import importlib
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
main = importlib.import_module('media_screensaver.main')

GEOMETRY = [dict(name='DP-2', x=0, y=0, width=3840, height=2160),
            dict(name='DVI-D-0', x=3840, y=0, width=2048, height=1152),
            dict(name='HDMI-0', x=5888, y=0, width=1920, height=1080)]


class MonitorCacheTests(unittest.TestCase):
    def setUp(self):
        self.reads = []
        self.original = main.monitors
        def fake_monitors():
            self.reads.append(1)
            return GEOMETRY
        main.monitors = fake_monitors

    def tearDown(self):
        main.monitors = self.original

    def test_idle_loop_reads_geometry_once_per_refresh_window(self):
        cache = main.MonitorCache(refresh=30.)
        for step in range(40):
            cache.current(now=step * 0.5)
        self.assertEqual(len(self.reads), 1, 'repeated idle ticks must not re-probe X11')

    def test_refresh_reads_again_after_interval(self):
        cache = main.MonitorCache(refresh=30.)
        cache.current(now=0.)
        cache.current(now=29.9)
        self.assertEqual(len(self.reads), 1)
        cache.current(now=30.1)
        self.assertEqual(len(self.reads), 2)

    def test_failure_does_not_cache_and_retries_next_tick(self):
        def broken():
            self.reads.append(1)
            raise ValueError('Cannot read X11 monitors')
        main.monitors = broken
        cache = main.MonitorCache(refresh=30.)
        for step in range(3):
            with self.assertRaises(ValueError):
                cache.current(now=step * 0.5)
        self.assertEqual(len(self.reads), 3)

    def test_refresh_reuses_value_within_window(self):
        cache = main.MonitorCache(refresh=5.)
        cache.current(now=0.)
        cache.current(now=6.)
        self.assertEqual(cache.current(now=6.1), GEOMETRY)


if __name__ == '__main__':
    unittest.main()
