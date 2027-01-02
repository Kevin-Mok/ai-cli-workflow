import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/executable_set-dual-jack-audio'


HW = 'alsa_output.pci-0000_30_00.6.pro-output-0'
CARD = 'alsa_card.pci-0000_30_00.6'
ALC = 'card 3: Generic [HD-Audio], device 0: ALC897 Analog'
BT = 'bluez_output.5C_D1_9C_AE_8D_E6.1'
JACK_SINKS = f'{HW}\n306\talc897_dual_output\tPipeWire\tfloat32le 2ch 48000Hz\tRUNNING'
BT_SINK_LINE = f'2977\t{BT}\tPipeWire\ts16le 2ch 48000Hz\tSUSPENDED'
STREAMS = 'Sink Input #51\n\tSink: 306\n\t\tmedia.name = "loopback-2786-13 output"\nSink Input #52\n\tSink: 306\n\t\tapplication.name = "Spotify"\n\t\tmedia.name = "Spotify"'


class DualJackAudioTest(unittest.TestCase):
    def run_script(self, listing, fail=False, *args, default_sink="alc897_dual_output", sinks=HW, revive=True, on=('Front', 'Surround'), saved=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'aplay').write_text('#!/bin/sh\nprintf "%s\\n" "$CARD_LIST"\n')
            (root / 'amixer').write_text(
                '#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALL_LOG"\n'
                'if [ "$3" = sget ]; then case " $ON " in *" $4 "*) echo "[on]";; *) echo "[off]";; esac; fi\n'
                'test "$MIXER_FAIL" != 1\n'
            )
            (root / 'pactl').write_text(
                '#!/bin/sh\nprintf "pactl %s\\n" "$*" >> "$CALL_LOG"\n'
                'if [ "$1" = get-default-sink ]; then printf "%s\\n" "$DEFAULT_SINK"; fi\n'
                'if [ "$*" = "list short sinks" ]; then printf "%s\\n" "$SINKS"; cat "$REVIVED" 2>/dev/null; fi\n'
                'if [ "$3" = pro-audio ] && [ "$REVIVE" = 1 ]; then printf "%s\\n" "$HW" > "$REVIVED"; fi\n'
                'if [ "$*" = "list sink-inputs" ]; then printf "%s\\n" "$STREAMS"; fi\n'
            )
            (root / 'sleep').write_text('#!/bin/sh\n')
            for name in ('aplay', 'amixer', 'pactl', 'sleep'):
                (root / name).chmod(0o755)
            state = root / 'state' / 'dual-jack-output'
            if saved:
                state.parent.mkdir()
                state.write_text(saved + '\n')
            env = dict(os.environ, XDG_STATE_HOME=str(root / 'state'), ON=' '.join(on), PATH=f'{tmp}:{os.environ["PATH"]}',
                       CARD_LIST=listing, CALL_LOG=str(root / 'calls'),
                       MIXER_FAIL=str(int(fail)), DEFAULT_SINK=default_sink,
                       SINKS=sinks, HW=HW, REVIVE=str(int(revive)),
                       STREAMS=STREAMS, REVIVED=str(root / 'revived'))
            result = subprocess.run(['bash', str(SCRIPT), *args], env=env,
                                    text=True, capture_output=True)
            calls = (root / 'calls').read_text() if (root / 'calls').exists() else ''
            self.saved = state.read_text().strip() if state.exists() else None
            return result, calls

    def test_unmutes_both_jacks_without_changing_volume(self):
        result, calls = self.run_script('card 7: Generic [HD-Audio], device 0: ALC897 Analog [ALC897 Analog]')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls.splitlines(), ['pactl list short sinks'] * 2 + [f'-q -c 7 sset {name} unmute' for name in ('Master', 'Front', 'Surround')])
        self.assertIn('🔊', result.stdout)

    def test_headphone_gain_lowers_desktop_volume_before_setting_master(self):
        result, calls = self.run_script(
            'card 7: Generic [HD-Audio], device 0: ALC897 Analog', False,
            '--restore-headphone-gain',
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('pactl get-default-sink', calls.splitlines())
        self.assertEqual(calls.splitlines()[-2:], [
            'pactl set-sink-volume alc897_dual_output 50%',
            '-q -c 7 sset Master 87',
        ])

    def test_headphone_gain_requires_dual_output_default(self):
        result, calls = self.run_script(
            'card 7: Generic [HD-Audio], device 0: ALC897 Analog', False,
            '--restore-headphone-gain', default_sink='other_sink',
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls.splitlines(), ['pactl get-default-sink'])

    def test_hardware_gain_keeps_desktop_volume_and_restores_master(self):
        result, calls = self.run_script(ALC, False, '--restore-hardware-gain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('pactl set-sink-volume alc897_dual_output 50%', calls.splitlines())
        self.assertEqual(calls.splitlines()[-1], '-q -c 3 sset Master 87')
        self.assertIn('desktop volume unchanged', result.stdout)

    def test_hardware_gain_restores_saved_output_too(self):
        result, calls = self.run_script(ALC, False, '--restore-hardware-gain', saved='headphones')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('-q -c 3 sset Front unmute', calls.splitlines())
        self.assertIn('-q -c 3 sset Surround mute', calls.splitlines())
        self.assertIn('-q -c 3 sset Master 87', calls.splitlines())
        self.assertEqual(self.saved, 'headphones')

    def test_missing_hardware_sink_is_recreated(self):
        result, calls = self.run_script(ALC, sinks='alc897_dual_output')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls.splitlines()[:3], [
            'pactl list short sinks',
            f'pactl set-card-profile {CARD} off',
            f'pactl set-card-profile {CARD} pro-audio',
        ])

    def test_unrecoverable_hardware_sink_is_reported(self):
        result, _ = self.run_script(ALC, sinks='', revive=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('output is missing', result.stderr)

    def test_other_hardware_is_untouched(self):
        result, calls = self.run_script('card 0: HDMI [HDMI], device 0: HDMI')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, '')
        self.assertIn('Skipping', result.stdout)

    def test_mixer_failure_is_reported(self):
        result, _ = self.run_script('card 3: Generic [HD-Audio], device 0: ALC897 Analog', True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Could not unmute', result.stderr)

    def test_toggle_cycles_between_speakers_and_headphones(self):
        for on, target, front, surround in [
            (('Front', 'Surround'), 'speakers', 'mute', 'unmute'),
            (('Surround',), 'headphones', 'unmute', 'mute'),
            (('Front',), 'speakers', 'mute', 'unmute'),
        ]:
            with self.subTest(on=on):
                result, calls = self.run_script(ALC, False, '--toggle-output', on=on)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f'-q -c 3 sset Front {front}', calls.splitlines())
                self.assertIn(f'-q -c 3 sset Surround {surround}', calls.splitlines())
                self.assertEqual(self.saved, target)

    def test_cycle_walks_speakers_and_headphones_without_bluetooth(self):
        for on, target, front, surround in [
            (('Front', 'Surround'), 'speakers', 'mute', 'unmute'),
            (('Surround',), 'headphones', 'unmute', 'mute'),
            (('Front',), 'speakers', 'mute', 'unmute'),
        ]:
            with self.subTest(on=on):
                result, calls = self.run_script(
                    ALC, False, '--cycle-output', on=on, sinks=JACK_SINKS,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('pactl set-default-sink alc897_dual_output', calls.splitlines())
                self.assertIn(f'-q -c 3 sset Front {front}', calls.splitlines())
                self.assertIn(f'-q -c 3 sset Surround {surround}', calls.splitlines())
                self.assertIn('pactl move-sink-input 52 alc897_dual_output', calls.splitlines())
                self.assertNotIn('pactl move-sink-input 51 alc897_dual_output', calls.splitlines())
                self.assertEqual(self.saved, target)

    def test_cycle_adds_bluetooth_when_the_speaker_is_connected(self):
        result, calls = self.run_script(
            ALC, False, '--cycle-output', on=('Front',),
            sinks=JACK_SINKS + '\n' + BT_SINK_LINE,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'pactl set-default-sink {BT}', calls.splitlines())
        self.assertIn(f'pactl move-sink-input 52 {BT}', calls.splitlines())
        self.assertNotIn(f'pactl move-sink-input 51 {BT}', calls.splitlines())
        self.assertNotIn('-q -c 3 sset Front mute', calls.splitlines())
        self.assertIsNone(self.saved)
        self.assertIn('Audio output: bluetooth', result.stdout)

    def test_cycle_leaves_bluetooth_for_speakers(self):
        result, calls = self.run_script(
            ALC, False, '--cycle-output', default_sink=BT,
            sinks=JACK_SINKS + '\n' + BT_SINK_LINE,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('pactl set-default-sink alc897_dual_output', calls.splitlines())
        self.assertIn('-q -c 3 sset Front mute', calls.splitlines())
        self.assertIn('-q -c 3 sset Surround unmute', calls.splitlines())
        self.assertEqual(self.saved, 'speakers')

    def test_cycle_moves_the_real_stream_and_keeps_loopbacks(self):
        result, calls = self.run_script(
            ALC, False, '--cycle-output', on=('Surround',),
            sinks=JACK_SINKS + '\n' + BT_SINK_LINE,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('pactl set-default-sink alc897_dual_output', calls.splitlines())
        self.assertIn('pactl move-sink-input 52 alc897_dual_output', calls.splitlines())
        self.assertNotIn('pactl move-sink-input 51 alc897_dual_output', calls.splitlines())
        self.assertEqual(self.saved, 'headphones')

    def test_plain_run_restores_saved_output(self):
        result, calls = self.run_script(ALC, saved='headphones')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('-q -c 3 sset Front unmute', calls.splitlines())
        self.assertIn('-q -c 3 sset Surround mute', calls.splitlines())

    def test_output_reports_live_state(self):
        for on, name in [(('Front', 'Surround'), 'both'), (('Surround',), 'speakers'), (('Front',), 'headphones')]:
            result, _ = self.run_script(ALC, False, '--output', on=on)
            self.assertEqual(result.stdout.strip(), name)

    def test_explicit_output_selects_and_saves(self):
        for value, front, surround in [('headphones', 'unmute', 'mute'), ('speakers', 'mute', 'unmute')]:
            with self.subTest(value=value):
                result, calls = self.run_script(ALC, False, '--output', value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f'-q -c 3 sset Front {front}', calls.splitlines()[-2:])
                self.assertIn(f'-q -c 3 sset Surround {surround}', calls.splitlines()[-2:])
                self.assertEqual(self.saved, value)
                self.assertIn('volume unchanged', result.stdout)

    def test_explicit_both_output_unmutes_both_jacks(self):
        result, calls = self.run_script(ALC, False, '--output', 'both', saved='speakers')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls.splitlines()[-2:], [
            '-q -c 3 sset Front unmute', '-q -c 3 sset Surround unmute',
        ])
        self.assertEqual(self.saved, 'both')

    def test_unknown_explicit_output_is_rejected(self):
        result, _ = self.run_script(ALC, False, '--output', 'banana')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Unknown option', result.stderr)

    def test_plain_output(self):
        result, _ = self.run_script('', False, '--plain')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii())


if __name__ == '__main__':
    unittest.main()
