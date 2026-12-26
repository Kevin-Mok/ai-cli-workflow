"""Exercise listing selection in a fresh, isolated Fish session."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Listings(unittest.TestCase):
    def test_listing_shortcuts_and_cd(self):
        catalog = (ROOT / 'aliases/key_aliases.tmpl').read_text().splitlines()
        rows = [line for line in catalog if 'lsd ' in line and not line.startswith('#')]
        self.assertEqual(len(rows), 13)
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            for folder in ('aliases', '.config/fish', '.config/ranger', 'bin', 'dest'):
                (home / folder).mkdir(parents=True)
            for name in ('key_dirs', 'key_files'):
                (home / 'aliases' / name).touch()
            (home / 'aliases/key_aliases').write_text('\n'.join(rows + ['plain "ls"']) + '\n')
            env = dict(HOME=tmp, PATH=f'{tmp}/bin:/usr/bin:/bin', TERM='xterm')
            subprocess.run(['bash', ROOT / 'scripts/executable_sync-shortcuts'],
                           env=env, cwd=home, check=True)
            aliases = (home / 'aliases/.key_aliases').read_text()
            for line in rows:
                self.assertIn(line.replace(' ', '=', 1), aliases)
            for tool in ('lsd', 'bls'):
                exe = home / 'bin' / tool
                exe.write_text('#!/bin/sh\necho ' + tool + ' "$@"\n')
                exe.chmod(0o755)
                setup = f'source {ROOT}/dot_config/fish/functions/cd.fish\n'
                setup += 'source ~/.config/fish/key_abbr.fish\n'
                setup += 'cd dest; and test "$last_dir" = "$PWD"; and test "$dirprev[-1]" = "$HOME"; or exit 1\n'
                setup += 'cd .; cd ../missing 2>/dev/null; and exit 1\n'
                setup += 'echo $PWD; abbr --show'
                result = subprocess.run(['fish', '--no-config', '-ic', setup],
                                        cwd=home, env=env, text=True, capture_output=True, check=True)
                lines = result.stdout.splitlines()
                self.assertEqual(lines[:2], [tool + ' -F --group-dirs first', str(home / 'dest')])
                self.assertIn('abbr -a -- plain ls', lines)
                for line in rows:
                    key, value = line.split(' ', 1)
                    expected = value[1:-1].replace('lsd ', tool + ' ')
                    actual = next(row for row in lines if row.startswith('abbr -a -- ' + key + ' '))
                    decoded = subprocess.check_output(['fish', '-N', '-c',
                        'printf %s ' + actual.split(' ', 4)[4]], env=env, text=True)
                    self.assertEqual(decoded, expected)

    def test_restore_does_no_listing(self):
        template = (ROOT / 'dot_config/fish/config.fish.tmpl').read_text()
        restore = template.split('# last_dir restore [[[ #')[1].split('# ]]] last_dir restore #')[0]
        self.assertNotRegex(restore, r'\b(?:ls|lsd|bls)\b')
