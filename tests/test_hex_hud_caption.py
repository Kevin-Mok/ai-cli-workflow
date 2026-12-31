"""Exercise the Hex caption pill without GTK, a display, or a real Hex.

The script is imported with stub `gi` modules so its state and geometry helpers
run offline against stub `hex` and `xdotool` binaries on PATH.
"""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_hex-hud-caption'

HEX_STUB = '''#!/usr/bin/env python3
import json, os, sys
if os.environ.get('HEX_DOWN') == '1':
    sys.exit(3)
if os.environ.get('HEX_GARBAGE') == '1':
    print('not json')
    sys.exit(0)
print(json.dumps({'version': 6, 'capture': {'state': os.environ.get('STATE', 'idle')}}))
'''

XDOTOOL_STUB = '''#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
if args[:1] == ['search']:
    for wid in os.environ.get('HUD_IDS', '').split():
        print(wid)
elif args[:1] == ['getwindowgeometry']:
    print(os.environ.get('HUD_GEOM', ''))
'''

SHELL_GEOM = 'WINDOW=4194309\nX=810\nY=521\nWIDTH=428\nHEIGHT=113\nSCREEN=0'


def load_script():
    """Import the script with stub gi modules so GTK never loads."""
    gi = types.ModuleType('gi')
    gi.require_version = lambda *args, **kwargs: None
    repository = types.ModuleType('gi.repository')
    for name in ('Gdk', 'GLib', 'Gtk'):
        module = types.ModuleType(f'gi.repository.{name}')
        setattr(repository, name, module)
        setattr(gi, name, module)
    sys.modules['gi'] = gi
    sys.modules['gi.repository'] = repository
    loader = importlib.machinery.SourceFileLoader('hex_hud_caption', str(SCRIPT))
    spec = importlib.util.spec_from_loader('hex_hud_caption', loader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HexHudCaptionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.bin = self.dir / 'bin'
        self.bin.mkdir()
        (self.bin / 'hex').write_text(HEX_STUB)
        (self.bin / 'xdotool').write_text(XDOTOOL_STUB)
        for name in ('hex', 'xdotool'):
            (self.bin / name).chmod(0o755)
        self.hex = str(self.bin / 'hex')
        self.env = dict(os.environ, PATH=f'{self.bin}:{os.environ["PATH"]}')
        self.module = load_script()

    def tearDown(self):
        self.tmp.cleanup()

    def state(self, **env):
        with mock.patch.dict(os.environ, {**self.env, **env}, clear=False):
            return self.module.capture_state(self.hex)

    def geometry(self, **env):
        with mock.patch.dict(os.environ, {**self.env, **env}, clear=False):
            return self.module.hud_geometry()

    def test_reports_recording_and_dictating_as_recording(self):
        self.assertEqual(self.state(STATE='recording'), 'recording')
        self.assertEqual(self.state(STATE='dictating'), 'recording')

    def test_reports_transcribing_and_pending_as_transcribing(self):
        self.assertEqual(self.state(STATE='transcribing'), 'transcribing')
        self.assertEqual(self.state(STATE='pending'), 'transcribing')

    def test_reports_idle_when_nothing_records(self):
        self.assertEqual(self.state(STATE='idle'), 'idle')

    def test_reports_none_when_hex_is_down(self):
        self.assertIsNone(self.state(HEX_DOWN='1'))

    def test_reports_none_when_hex_prints_no_json(self):
        self.assertIsNone(self.state(HEX_GARBAGE='1'))

    def test_reads_the_hud_geometry(self):
        geometry = self.geometry(HUD_IDS='4194309', HUD_GEOM=SHELL_GEOM)
        self.assertEqual({key: geometry[key] for key in ('X', 'Y', 'WIDTH', 'HEIGHT')},
                         {'X': 810, 'Y': 521, 'WIDTH': 428, 'HEIGHT': 113})

    def test_returns_none_without_a_hud_window(self):
        self.assertIsNone(self.geometry(HUD_IDS='', HUD_GEOM=SHELL_GEOM))

    def test_returns_none_for_a_truncated_geometry(self):
        self.assertIsNone(self.geometry(HUD_IDS='4194309', HUD_GEOM='WINDOW=4194309\nX=810\n'))

    def test_labels_cover_both_states(self):
        module = self.module
        self.assertEqual(module.LABELS['recording'], 'hex dictating')
        self.assertEqual(module.LABELS['transcribing'], 'hex transcribing')


if __name__ == '__main__':
    unittest.main()
