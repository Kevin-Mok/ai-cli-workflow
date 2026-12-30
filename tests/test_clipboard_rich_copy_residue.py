"""Rich-copy clipboard residue and leaked xclip owner repair.

Offline: the sanitizer and file mode never touch the live CLIPBOARD selection.
The reap tests mock process discovery so no real xclip is signalled.
"""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SKILL = Path(__file__).resolve().parents[1] / 'dot_agents/skills/postmortem-memory-fix'
MODULE = SKILL / 'scripts/clipboard_rich_copy_residue.py'
WRAPPER = SKILL / 'scripts/executable_fix-clipboard-rich-copy-residue.sh'

COOKED = (
    '\ufeff\ufffc\ufffc\ufffc\ufffc\ufffc:link:\ufeff\ufeff\ufeff\ufeff\ufeff'
    ' **bloodstack.dev** \u2014 28 tools and games, all built in public.\n'
    '\ufeff\ufffc\ufffc\ufffc\ufffc\ufffc:drop_of_blood:\ufeff\ufeff\ufeff\ufeff\ufeff'
    ' Blood pays every frame. Pre-alpha, no dead pixels, proof on every card.\n'
)
CLEAN = (
    '\U0001F517 **bloodstack.dev** \u2014 28 tools and games, all built in public.\n'
    '\U0001FA78 Blood pays every frame. Pre-alpha, no dead pixels, proof on every card.\n'
)


def load_module():
    spec = importlib.util.spec_from_file_location('clipboard_residue', MODULE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class SanitizeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def test_cooked_rich_copy_residue_becomes_clean_text(self):
        result = self.module.sanitize(COOKED)
        self.assertEqual(result.text, CLEAN)
        self.assertEqual(result.bom, 12)
        self.assertEqual(result.objects, 10)
        self.assertEqual(result.mapped, ['link', 'drop_of_blood'])
        self.assertTrue(result.changed)

    def test_clean_text_is_untouched_and_idempotent(self):
        result = self.module.sanitize(CLEAN)
        self.assertEqual(result.text, CLEAN)
        self.assertFalse(result.changed)
        again = self.module.sanitize(result.text)
        self.assertEqual(again.text, CLEAN)
        self.assertFalse(again.changed)

    def test_plain_emoji_without_residue_is_preserved(self):
        text = 'a \U0001F517 b \u2014 c\n'
        self.assertEqual(self.module.sanitize(text).text, text)

    def test_unmapped_shortcode_keeps_literal_code_and_drops_residue(self):
        result = self.module.sanitize('\ufffc\ufffc :not_a_real_code: tail')
        self.assertEqual(result.text, ':not_a_real_code: tail')
        self.assertEqual(result.unknown, ['not_a_real_code'])
        self.assertEqual(result.mapped, [])

    def test_bare_residue_is_dropped_without_inventing_text(self):
        result = self.module.sanitize('\ufeffstart \ufffc\ufffc end\ufeff')
        self.assertEqual(result.text, 'start  end')
        self.assertEqual(result.mapped, [])


class TargetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def test_text_targets_are_recognised(self):
        for target in ('UTF8_STRING', 'STRING', 'TEXT', 'text/plain', 'text/plain;charset=utf-8'):
            self.assertTrue(self.module.has_text_target([target]), target)

    def test_image_only_targets_are_not_text(self):
        self.assertFalse(self.module.has_text_target(['TARGETS', 'image/png', 'TIMESTAMP']))


class FileModeTest(unittest.TestCase):
    def run_wrapper(self, *args):
        return subprocess.run(
            ['bash', str(WRAPPER), *args], capture_output=True, text=True, timeout=60
        )

    def test_clean_input_output_rewrites_only_the_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'in.txt'
            target = Path(directory) / 'out.txt'
            source.write_text(COOKED, encoding='utf-8')
            proc = self.run_wrapper(
                'clean', '--input', str(source), '--output', str(target), '--plain'
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(target.read_text(encoding='utf-8'), CLEAN)
            self.assertEqual(source.read_text(encoding='utf-8'), COOKED)

    def test_dry_run_reports_defect_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'in.txt'
            target = Path(directory) / 'out.txt'
            source.write_text(COOKED, encoding='utf-8')
            proc = self.run_wrapper(
                'clean', '--input', str(source), '--output', str(target), '--dry-run'
            )
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertIn('\U0001F517 **bloodstack.dev**', proc.stdout)
            self.assertFalse(target.exists())

    def test_clean_input_that_is_already_fine_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'in.txt'
            source.write_text(CLEAN, encoding='utf-8')
            proc = self.run_wrapper('clean', '--input', str(source))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('nothing to clean', proc.stdout)


class ReapTest(unittest.TestCase):
    def setUp(self):
        self.module = load_module()

    def test_reap_kills_only_old_image_owners(self):
        owners = [(111, 600, 'xclip -selection clipboard -t image/png'),
                  (222, 5, 'xclip -selection clipboard -t image/png')]
        with mock.patch.object(self.module, '_image_clipboard_owners', return_value=owners), \
                mock.patch.object(self.module.os, 'kill') as kill:
            removed = self.module.reap(min_age=60, dry_run=False)
        killed = [call.args[0] for call in kill.call_args_list]
        self.assertEqual(killed, [111])
        self.assertEqual(len(removed), 1)
        self.assertIn('killed 111', removed[0])

    def test_dry_run_kills_nothing(self):
        owners = [(111, 600, 'xclip -selection clipboard -t image/png')]
        with mock.patch.object(self.module, '_image_clipboard_owners', return_value=owners), \
                mock.patch.object(self.module.os, 'kill') as kill:
            removed = self.module.reap(min_age=60, dry_run=True)
            kill.assert_not_called()
        self.assertEqual(removed, ['would kill 111 (600s) xclip -selection clipboard -t image/png'])


if __name__ == '__main__':
    unittest.main()
