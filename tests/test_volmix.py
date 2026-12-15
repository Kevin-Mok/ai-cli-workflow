from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import unittest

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


if __name__ == '__main__':
    unittest.main()
