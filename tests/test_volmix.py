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


class ActiveSinkTest(unittest.TestCase):
    BT = "bluez_output.5C_D1_9C_AE_8D_E6.1"
    HW = "alsa_output.pci-0000_30_00.6.pro-output-0"

    def test_running_bluetooth_wins(self):
        sinks = {self.HW: {"state": "RUNNING"}, self.BT: {"state": "RUNNING"}}
        self.assertEqual(volmix.active_sink(sinks, "alc897_dual_output"), self.BT)

    def test_idle_bluetooth_loses_to_running_hardware(self):
        sinks = {self.HW: {"state": "RUNNING"}, self.BT: {"state": "IDLE"}}
        self.assertEqual(volmix.active_sink(sinks, "alc897_dual_output"), self.HW)

    def test_bluetooth_wins_when_default_and_idle(self):
        sinks = {self.HW: {"state": "RUNNING"}, self.BT: {"state": "IDLE"}}
        self.assertEqual(volmix.active_sink(sinks, self.BT), self.BT)

    def test_without_bluetooth_hardware_sink_wins(self):
        sinks = {self.HW: {"state": "RUNNING"}, "alc897_dual_output": {"state": "IDLE"}}
        self.assertEqual(volmix.active_sink(sinks, "alc897_dual_output"), self.HW)

    def test_falls_back_to_default_sink(self):
        sinks = {"alsa_output.other": {"state": "RUNNING"}}
        self.assertEqual(volmix.active_sink(sinks, "alsa_output.other"), "alsa_output.other")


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

    def test_playing_apps_sort_newest_playing_first_master_stays_left(self):
        history = {}
        volmix.update(history, volmix.group([stream(1, 'alpha')]), now=10)
        apps = volmix.group([stream(1, 'alpha'), stream(2, 'beta')])
        volmix.update(history, apps, now=20)
        self.assertEqual([row['name'] for row in volmix.app_rows(history, apps)],
                         ['beta', 'alpha'])
        self.assertEqual(volmix.update(history, apps, now=30), [])
        self.assertEqual(volmix.app_rows(history, apps)[0]['name'], 'beta')

    def test_playing_then_most_recent_apps_ignore_pinned_order(self):
        history = {
            'zeta': {'last': 50, 'volume': 100, 'mute': False},
            'mpv': {'last': 1, 'volume': 100, 'mute': False},
            'Spotify': {'last': 20, 'volume': 100, 'mute': False},
            'Google Chrome': {'last': 10, 'volume': 100, 'mute': False},
            'alpha': {'last': 5, 'volume': 100, 'mute': False},
        }
        rows = volmix.app_rows(history, {})
        self.assertEqual([row['name'] for row in rows],
                         ['zeta', 'Spotify', 'Google Chrome', 'alpha', 'mpv'])
        playing = volmix.group([stream(1, 'mpv')])
        volmix.update(history, playing, now=40)
        rows = volmix.app_rows(history, playing)
        self.assertEqual([row['name'] for row in rows][:2], ['mpv', 'zeta'])

    def test_refresh_places_master_first_before_playing_apps(self):
        sinks = [{'name': volmix.HARDWARE_SINK, 'mute': False,
                  'volume': {'side': {'value_percent': '100%'}}}]
        streams = [stream(1, 'zeta', corked=True), stream(2, 'alpha', corked=False)]

        def run(*command):
            if command[1:3] == ('-f', 'json') and command[-1] == 'sinks':
                return __import__('json').dumps(sinks)
            if command[1:3] == ('-f', 'json') and command[-1] == 'sink-inputs':
                return __import__('json').dumps(streams)
            return volmix.HARDWARE_SINK + '\n'

        with mock.patch.object(volmix, 'run', side_effect=run):
            names = [row['name'] for row in volmix.refresh({})]
        self.assertEqual(names[:2], ['Master', 'alpha'])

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

    def test_geometry_leaves_dot_bar_rows_below_header(self):
        geometry = volmix.geometry(20)
        self.assertEqual(geometry['bar_h'], 14)
        self.assertEqual(geometry['bar'], 2)
        self.assertEqual(geometry['label'], 18)
        self.assertLess(geometry['label'], 19)

    def test_bar_rows_use_spaced_dot_matrix(self):
        self.assertEqual(volmix.bar_rows(50, 4, plain=True), ['# # #', '# # #', '     ', '     '])
        self.assertEqual(volmix.bar_rows(0, 2, plain=True), ['     ', '     '])
        self.assertEqual(volmix.bar_rows(100, 2)[0], '▪ ▪ ▪')
        self.assertEqual(volmix.bar_rows(50, 4)[1], '▪ ▪ ▪')
        self.assertGreaterEqual(volmix.COLUMN - 5, 5)

    def test_gradient_runs_green_to_yellow_to_red(self):
        low, mid, high = (volmix.gradient_rgb(f) for f in (0.0, 0.8, 1.0))
        self.assertGreater(low[1], low[0])
        self.assertGreater(mid[0], low[0])
        self.assertGreater(mid[1], mid[2])
        self.assertGreater(high[0], high[1])
        self.assertEqual(volmix.gradient_rgb(-1), volmix.gradient_rgb(0))
        self.assertEqual(volmix.gradient_rgb(2), volmix.gradient_rgb(1))

    def test_mouse_column_maps_visible_columns_only(self):
        self.assertEqual(volmix.mouse_column(25, 2, 4, 10), 4)
        self.assertIsNone(volmix.mouse_column(99, 2, 4, 10))
        self.assertIsNone(volmix.mouse_column(-1, 0, 4, 10))
        self.assertIsNone(volmix.mouse_column(15, 7, 4, 8))

    def test_mouse_hover_does_not_change_volume(self):
        geo = volmix.geometry(20)
        wheel_down = 0x200000
        self.assertEqual(volmix.MOTION, curses.REPORT_MOUSE_POSITION)
        self.assertIsNone(volmix.mouse_volume(volmix.MOTION, geo['bar'], 50, geo, wheel_down))
        self.assertIsNone(volmix.mouse_volume(volmix.MOTION | curses.BUTTON1_PRESSED, geo['bar'], 50, geo, wheel_down))
        self.assertEqual(volmix.mouse_volume(curses.BUTTON4_PRESSED, geo['bar'], 50, geo, wheel_down), 55)
        self.assertEqual(volmix.mouse_volume(wheel_down, geo['bar'], 50, geo, wheel_down), 45)
        self.assertEqual(volmix.mouse_volume(curses.BUTTON1_PRESSED, geo['bar'], 50, geo, wheel_down), 100)
        bottom = geo['bar'] + geo['bar_h'] - 1
        self.assertEqual(volmix.mouse_volume(curses.BUTTON1_PRESSED, bottom, 50, geo, wheel_down), 7)
        self.assertIsNone(volmix.mouse_volume(curses.BUTTON1_PRESSED, 0, 50, geo, wheel_down))

    def refresh_rows(self, default, hw=True, hw_volume='100%'):
        sinks = [{'name': 'desk', 'mute': False,
                  'volume': {'left': {'value_percent': '65%'}}}]
        if hw:
            sinks.append({'name': volmix.HARDWARE_SINK, 'mute': False,
                          'volume': {'aux0': {'value_percent': hw_volume}}})

        def run(*command):
            if command[1:3] == ('-f', 'json') and command[-1] == 'sinks':
                return __import__('json').dumps(sinks)
            if command[1:3] == ('-f', 'json') and command[-1] == 'sink-inputs':
                return '[]'
            return default + '\n'

        with mock.patch.object(volmix, 'run', side_effect=run):
            return volmix.refresh({})

    def test_refresh_uses_single_master_on_hardware_sink(self):
        rows = self.refresh_rows('desk')
        self.assertEqual(rows, [{'name': 'Master', 'kind': 'sink',
                                 'sink': volmix.HARDWARE_SINK, 'volume': 50,
                                 'mute': False, 'default': False}])

    def test_refresh_clamps_master_gain_to_300_percent(self):
        rows = self.refresh_rows('desk', hw_volume='250%')
        self.assertEqual(rows[0]['volume'], 87)

    def test_refresh_falls_back_to_default_sink_when_hardware_missing(self):
        rows = self.refresh_rows('desk', hw=False)
        self.assertEqual(rows, [{'name': 'Master', 'kind': 'sink', 'sink': 'desk',
                                 'volume': 32, 'mute': False, 'default': True}])

    def test_power_flag_maps_slider_top_to_500_percent(self):
        master = {'name': 'Master', 'kind': 'sink', 'sink': volmix.HARDWARE_SINK,
                  'volume': 100, 'mute': False, 'default': False}
        history = {}
        with mock.patch.object(volmix, 'POWER', 500), mock.patch.object(volmix, 'apply') as apply:
            rows = self.refresh_rows('desk', hw_volume='500%')
            volmix.change(history, master, volume=100)
            self.assertEqual(rows[0]['volume'], 100)
            self.assertEqual(volmix.sink_volume(50), 100)
            self.assertEqual(volmix.sink_volume(75), 300)
            self.assertEqual(volmix.sink_volume(100), 500)
            self.assertEqual(volmix.slider_from_gain(300), 75)
            self.assertEqual(volmix.slider_from_gain(500), 100)
            self.assertEqual(apply.call_args_list, [mock.call(master, 500, None)])

    def test_power_flag_stays_off_by_default(self):
        self.assertEqual(volmix.POWER, 0)
        self.assertEqual(volmix.gain_ceiling(), 300)
        with mock.patch.object(volmix, 'POWER', 500):
            self.assertEqual(volmix.gain_ceiling(), 500)

    def test_power_argument_accepts_multiplier_or_percent(self):
        parser = __import__('argparse').ArgumentParser()
        parser.add_argument('--power', nargs='?', const=volmix.POWER_DEFAULT, type=volmix.power_ceiling)
        self.assertEqual(parser.parse_args(['--power']).power, 500)
        self.assertEqual(parser.parse_args(['--power', '5']).power, 500)
        self.assertEqual(parser.parse_args(['--power', '5x']).power, 500)
        self.assertEqual(parser.parse_args(['--power', '500%']).power, 500)
        self.assertEqual(parser.parse_args(['--power', '3']).power, 300)
        for bad in ('0', 'x', '50'):
            with self.assertRaises(__import__('argparse').ArgumentTypeError):
                volmix.power_ceiling(bad)

    def test_master_slider_50_is_unity_and_100_is_triple_gain(self):
        master = {'name': 'Master', 'kind': 'sink', 'sink': volmix.HARDWARE_SINK,
                  'volume': 50, 'mute': False, 'default': False}
        app = {'name': 'Spotify', 'kind': 'app', 'ids': [1], 'volume': 100, 'mute': False}
        self.assertEqual(volmix.sink_volume(0), 0)
        self.assertEqual(volmix.sink_volume(50), 100)
        self.assertEqual(volmix.sink_volume(75), 200)
        self.assertEqual(volmix.sink_volume(100), 300)
        self.assertEqual(volmix.slider_from_gain(0), 0)
        self.assertEqual(volmix.slider_from_gain(100), 50)
        self.assertEqual(volmix.slider_from_gain(200), 75)
        self.assertEqual(volmix.slider_from_gain(300), 100)
        history = {'Spotify': {'last': 1, 'volume': 100, 'mute': False}}
        with mock.patch.object(volmix, 'apply') as apply:
            volmix.change(history, master, volume=50)
            volmix.change(history, master, volume=150)
            volmix.change(history, app, volume=150)
        self.assertEqual(master['volume'], 100)
        self.assertEqual(history['Spotify']['volume'], 100)
        self.assertEqual(apply.call_args_list,
                         [mock.call(master, 100, None), mock.call(master, 300, None),
                          mock.call(app, 100, None)])

    def test_playing_row_shows_animated_cava_indicator_in_icon_row(self):
        row = {'name': 'Spotify', 'kind': 'app', 'playing': True}
        first = volmix.middle_indicator(row, 0, 11)
        second = volmix.middle_indicator(row, 3, 11)
        self.assertEqual(len(first), 11)
        self.assertEqual(len(second), 11)
        self.assertNotEqual(first, second)
        self.assertTrue(any(glyph in first for glyph in '▁▂▃▄▅▆▇█'))
        self.assertNotEqual(volmix.middle_indicator({'name': 'Spotify'}, 0, 11), first)
        self.assertEqual(volmix.middle_indicator({'name': 'Master'}, 0, 11), '🔊')

    def test_plain_playing_indicator_uses_ascii_bars(self):
        row = {'name': 'Spotify', 'kind': 'app', 'playing': True}
        first = volmix.middle_indicator(row, 0, 11, plain=True)
        second = volmix.middle_indicator(row, 3, 11, plain=True)
        self.assertEqual(len(first), 11)
        self.assertTrue(first.isascii())
        self.assertNotEqual(first, second)
        self.assertEqual(volmix.middle_indicator({'name': 'Spotify'}, 0, 11, plain=True), '~')

    def test_animation_timeout_fast_only_while_playing(self):
        self.assertEqual(volmix.frame_timeout([{'name': 'Master'}]), 1000)
        self.assertEqual(volmix.frame_timeout([{'name': 'Spotify', 'playing': True}]), 125)
        self.assertEqual(volmix.frame_timeout([]), 1000)

    def test_hover_tracking_enables_any_motion_reporting(self):
        with mock.patch.object(volmix.os, 'write') as write:
            volmix.set_hover(True)
            volmix.set_hover(False)
        fd = volmix.sys.stdout.fileno()
        self.assertEqual(write.call_args_list,
                         [mock.call(fd, b'\x1b[?1003h'), mock.call(fd, b'\x1b[?1003l')])


if __name__ == '__main__':
    unittest.main()
