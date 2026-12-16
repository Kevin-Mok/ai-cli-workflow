from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import curses
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/executable_volmix'
loader = SourceFileLoader('volmix', str(SCRIPT))
volmix = module_from_spec(spec_from_loader('volmix', loader))
loader.exec_module(volmix)


def stream(index, app=None, volume=100, mute=False, corked=False):
    return {'index': index, 'mute': mute, 'corked': corked,
            'volume': {side: {'value_percent': f'{volume}%'} for side in ('left', 'right')},
            'properties': {'application.name': app} if app else {'node.name': 'loopback'}}


class VolmixTest(unittest.TestCase):
    def test_streams_group_by_app_and_hide_loopbacks(self):
        apps = volmix.group([stream(1), stream(2, 'opencode', 40, corked=True), stream(3, 'opencode', 60)])
        self.assertEqual(list(apps), ['opencode'])
        self.assertEqual(apps['opencode'], {'ids': [2, 3], 'volume': 60, 'mute': False, 'playing': True})

    def test_playing_first_then_most_recent_and_closed_stay(self):
        history = {}
        volmix.update(history, volmix.group([stream(1, 'old')]), now=10)
        volmix.update(history, volmix.group([stream(2, 'new')]), now=20)
        apps = volmix.group([stream(3, 'live')])
        volmix.update(history, apps, now=30)
        rows = volmix.app_rows(history, apps)
        self.assertEqual([row['name'] for row in rows], ['live', 'new', 'old'])
        self.assertEqual([bool(row['ids']) for row in rows], [True, False, False])

    def test_volume_set_on_closed_app_applies_when_it_returns(self):
        history = {'vlc': {'last': 1, 'volume': 30, 'mute': True, 'pending': True}}
        apps = volmix.group([stream(7, 'vlc', 100)])
        self.assertEqual(volmix.update(history, apps, now=5), [('vlc', 30, True)])
        self.assertEqual((apps['vlc']['volume'], apps['vlc']['mute']), (30, True))
        self.assertNotIn('pending', history['vlc'])
        self.assertEqual(volmix.update(history, apps, now=6), [])

    def test_filled_cells_scale_with_volume(self):
        self.assertEqual([volmix.filled_cells(v, 10) for v in (-5, 0, 50, 100, 150)], [0, 0, 5, 10, 10])

    def test_icons_by_app_type_with_ascii_fallback(self):
        self.assertEqual(volmix.icon_for('Spotify'), '🎵')
        self.assertEqual(volmix.icon_for('Google Chrome'), '🌐')
        self.assertEqual(volmix.icon_for('opencode'), '💻')
        self.assertEqual(volmix.icon_for('Master'), '🔊')
        self.assertEqual(volmix.icon_for('Desktop'), '🖥️')
        self.assertEqual(volmix.icon_for('Unknown app'), '🎶')
        self.assertEqual(volmix.icon_for('Spotify', plain=True), '~')
        self.assertTrue(volmix.icon_for('Unknown app', plain=True).isascii())

    def test_scroll_keeps_selection_visible(self):
        self.assertEqual(volmix.scroll_to(0, 7, 3, 10), 5)
        self.assertEqual(volmix.scroll_to(5, 1, 3, 10), 1)
        self.assertEqual(volmix.scroll_to(8, 9, 3, 10), 7)
        self.assertEqual(volmix.scroll_to(0, 0, 3, 2), 0)

    def test_keyed_volume_digits_and_scroll_step(self):
        self.assertEqual(volmix.keyed_volume(ord('5'), 30), 50)
        self.assertEqual(volmix.keyed_volume(ord('0'), 30), 0)
        self.assertEqual(volmix.keyed_volume(ord('9'), 30), 90)
        self.assertEqual(volmix.keyed_volume(0x103, 30), 35)  # curses.KEY_UP
        self.assertEqual(volmix.keyed_volume(0x102, 30), 25)  # curses.KEY_DOWN
        self.assertIsNone(volmix.keyed_volume(ord('m'), 30))
        self.assertEqual(volmix.STEP, 5)

    def test_percent_label_replaces_mute_marker(self):
        self.assertEqual(volmix.percent_label({'volume': 50, 'mute': False}), '50%')
        self.assertEqual(volmix.percent_label({'volume': 50, 'mute': True}), '50% M')
        self.assertEqual(volmix.percent_label({'volume': 0, 'mute': False}), '0%')

    def test_geometry_gives_rows_and_horizontal_bar_columns(self):
        geo = volmix.geometry(100, 20)
        self.assertEqual(geo['top'], 2)
        self.assertEqual(geo['rows'], 17)
        self.assertEqual(geo['bar_x'], geo['name_w'] + 3)
        self.assertGreaterEqual(geo['bar_w'], 20)
        self.assertEqual(geo['pct_x'], geo['bar_x'] + geo['bar_w'] + 1)
        self.assertLessEqual(geo['pct_x'] + 6, 100)

    def test_bar_text_is_btop_style_horizontal_blocks(self):
        self.assertEqual(volmix.bar_text(50, 10, plain=True), '#####-----')
        self.assertEqual(volmix.bar_text(-5, 10, plain=True), '----------')
        self.assertEqual(volmix.bar_text(100, 10, plain=True), '##########')
        self.assertEqual(volmix.bar_text(50, 4), '████')
        self.assertEqual(sum(filled for _, filled in volmix.bar_cells(50, 10)), 5)

    def test_gradient_runs_green_to_yellow_to_red(self):
        low, mid, high = (volmix.gradient_rgb(f) for f in (0.0, 0.8, 1.0))
        self.assertGreater(low[1], low[0])
        self.assertGreater(mid[0], low[0])
        self.assertGreater(mid[1], mid[2])
        self.assertGreater(high[0], high[1])
        self.assertEqual(volmix.gradient_rgb(-1), volmix.gradient_rgb(0))
        self.assertEqual(volmix.gradient_rgb(2), volmix.gradient_rgb(1))

    def test_mouse_row_maps_visible_rows_only(self):
        geo = volmix.geometry(100, 20)
        self.assertEqual(volmix.mouse_row(geo['top'], 2, geo, 10), 2)
        self.assertEqual(volmix.mouse_row(geo['top'] + 2, 2, geo, 10), 4)
        self.assertIsNone(volmix.mouse_row(0, 2, geo, 10))
        self.assertIsNone(volmix.mouse_row(geo['top'] + geo['rows'], 2, geo, 10))
        self.assertIsNone(volmix.mouse_row(geo['top'], 9, geo, 9))

    def test_mouse_hover_does_not_change_volume(self):
        geo = {'bar_x': 20, 'bar_w': 50}
        wheel_down = 0x200000
        self.assertEqual(volmix.MOTION, curses.REPORT_MOUSE_POSITION)
        self.assertIsNone(volmix.mouse_volume(volmix.MOTION, 44, 50, geo, wheel_down))
        self.assertIsNone(volmix.mouse_volume(volmix.MOTION | curses.BUTTON1_PRESSED, 44, 50, geo, wheel_down))
        self.assertEqual(volmix.mouse_volume(curses.BUTTON4_PRESSED, 44, 50, geo, wheel_down), 55)
        self.assertEqual(volmix.mouse_volume(wheel_down, 44, 50, geo, wheel_down), 45)
        self.assertEqual(volmix.mouse_volume(curses.BUTTON1_PRESSED, 20, 50, geo, wheel_down), 2)
        self.assertEqual(volmix.mouse_volume(curses.BUTTON1_PRESSED, 44, 50, geo, wheel_down), 50)
        self.assertEqual(volmix.mouse_volume(curses.BUTTON1_PRESSED, 69, 50, geo, wheel_down), 100)
        self.assertIsNone(volmix.mouse_volume(curses.BUTTON1_PRESSED, 19, 50, geo, wheel_down))
        self.assertIsNone(volmix.mouse_volume(curses.BUTTON1_PRESSED, 70, 50, geo, wheel_down))

    def test_hover_tracking_enables_any_motion_reporting(self):
        with mock.patch.object(volmix.os, 'write') as write:
            volmix.set_hover(True)
            volmix.set_hover(False)
        fd = volmix.sys.stdout.fileno()
        self.assertEqual(write.call_args_list,
                         [mock.call(fd, b'\x1b[?1003h'), mock.call(fd, b'\x1b[?1003l')])


if __name__ == '__main__':
    unittest.main()
