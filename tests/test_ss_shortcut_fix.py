"""Exercise the live ss shortcut reconciler in an isolated home."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_fix-ss-screensaver-shortcut'
TARGET = '~/scripts/media-screensaver preview --media /mnt/usb-8tb/hevin'


class SsShortcutFixTests(unittest.TestCase):
    def test_reconciles_only_ss_and_is_idempotent(self):
        self.assertTrue(SCRIPT.exists(), 'ss shortcut fix script is missing')
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            aliases = home / 'aliases'
            aliases.mkdir()
            (home / '.config/fish').mkdir(parents=True)
            (home / '.config/ranger').mkdir(parents=True)
            (aliases / 'key_dirs').write_text('# sys [[[ #\nlc ~/linux-config\n# ]]] sys #\n')
            (aliases / 'key_files').write_text('')
            catalog = ('# power options  [[[ #\n'
                       'ss "~/scripts/media-screensaver preview"\n'
                       'sofs "~/linux-config/scripts/executable_setup-screensaver-timer --black-until-10"\n'
                       '# ]]] power options  #\n')
            (aliases / 'key_aliases').write_text(catalog)
            env = {**os.environ, 'HOME': str(home)}
            check = subprocess.run([str(SCRIPT), '--check', '--plain'], env=env,
                                   text=True, capture_output=True)
            self.assertEqual(check.returncode, 1, check.stderr)
            self.assertEqual((aliases / 'key_aliases').read_text(), catalog)

            dry = subprocess.run([str(SCRIPT), '--dry-run', '--plain'], env=env,
                                 text=True, capture_output=True)
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertEqual((aliases / 'key_aliases').read_text(), catalog)

            applied = subprocess.run([str(SCRIPT), '--plain'], env=env,
                                     text=True, capture_output=True)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            live = (aliases / 'key_aliases').read_text()
            self.assertIn('# ss "~/scripts/media-screensaver preview"\n', live)
            active = [line for line in live.splitlines() if line.startswith('ss ')]
            self.assertEqual(active, ['ss "' + TARGET + '"'])
            self.assertIn('sofs "~/linux-config/scripts/executable_setup-screensaver-timer --black-until-10"\n', live)
            generated = (home / '.config/fish/key_abbr.fish').read_text()
            self.assertIn('abbr ss "' + TARGET + '"', generated)
            syntax = subprocess.run(['fish', '-n', str(home / '.config/fish/key_abbr.fish')])
            self.assertEqual(syntax.returncode, 0)
            verified = subprocess.run([str(SCRIPT), '--check', '--plain'], env=env,
                                      text=True, capture_output=True)
            self.assertEqual(verified.returncode, 0, verified.stderr)

            repeated = subprocess.run([str(SCRIPT), '--json'], env=env,
                                      text=True, capture_output=True)
            self.assertEqual(repeated.returncode, 0, repeated.stderr)
            result = json.loads(repeated.stdout)
            self.assertFalse(result['changed'])
            self.assertEqual((aliases / 'key_aliases').read_text(), live)


if __name__ == '__main__':
    unittest.main()
