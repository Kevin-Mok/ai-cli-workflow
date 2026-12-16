"""Caveman skill links follow the daily plugin checkout for every harness."""

import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_link-caveman-skill'
SRC = Path('.claude/plugins/marketplaces/caveman/skills/caveman')


def run(home):
    env = {**os.environ, 'HOME': str(home)}
    env.pop('CAVEMAN_SKILL_SRC', None)
    return subprocess.run([str(SCRIPT)], env=env, capture_output=True, text=True)


class CavemanSkillLinkTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.src = self.home / SRC
        self.src.mkdir(parents=True)
        (self.src / 'SKILL.md').write_text('caveman skill\n')
        self.agents = self.home / '.agents/skills/caveman'
        self.codex = self.home / '.codex/skills/caveman'

    def tearDown(self):
        self.tmp.cleanup()

    def test_links_both_agent_skill_dirs(self):
        result = run(self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        for link in (self.agents, self.codex):
            self.assertTrue(link.is_symlink(), link)
            self.assertEqual(link.readlink(), self.src)
            self.assertEqual((link / 'SKILL.md').read_text(), 'caveman skill\n')

    def test_archives_stale_hand_installed_copy(self):
        self.agents.mkdir(parents=True)
        (self.agents / 'SKILL.md').write_text('stale copy\n')
        result = run(self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.agents.is_symlink())
        retired = list((self.home / '.local/share/caveman/retired').glob('*'))
        self.assertEqual(len(retired), 1)
        self.assertEqual((retired[0] / 'SKILL.md').read_text(), 'stale copy\n')

    def test_repoints_old_symlink_and_is_idempotent(self):
        self.agents.parent.mkdir(parents=True)
        self.agents.symlink_to(self.home / 'old-copy')
        self.assertEqual(run(self.home).returncode, 0)
        self.assertEqual(self.agents.readlink(), self.src)
        again = run(self.home)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn('linked', again.stdout)

    def test_missing_upstream_checkout_fails_without_touching_links(self):
        (self.src / 'SKILL.md').unlink()
        self.agents.parent.mkdir(parents=True)
        self.agents.symlink_to(self.home / 'old-copy')
        result = run(self.home)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('missing', result.stderr)
        self.assertEqual(self.agents.readlink(), self.home / 'old-copy')


if __name__ == '__main__':
    unittest.main()
