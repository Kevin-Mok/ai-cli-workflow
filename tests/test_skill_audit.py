"""Exercise skill-audit against a disposable home; never touches live skills."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_skill-audit'


class SkillAuditTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / 'home'
        self.repo = Path(temporary.name) / 'repo'
        self.live = self.home / '.agents/skills'
        self.archive = self.home / '.local/share/skill-archive'
        self.skill(self.live, 'used')
        self.skill(self.live, 'dead', body='See [gone](references/gone.md).\n')
        self.skill(self.live, 'tracked')
        self.skill(self.repo / 'dot_agents/skills', 'tracked')
        log = self.home / '.claude/projects/p/s.jsonl'
        log.parent.mkdir(parents=True)
        row = {'type': 'assistant', 'timestamp': '2026-12-20T00:00:00Z', 'message': {'content': [
            {'type': 'tool_use', 'name': 'Skill', 'input': {'skill': 'used'}}]}}
        log.write_text(json.dumps(row) + '\n{broken "Skill"\n')

    def skill(self, base, name, body='Do it.\n', extra=''):
        path = base / name / 'SKILL.md'
        path.parent.mkdir(parents=True)
        path.write_text(f'---\nname: {name}\ndescription: Use for {name}.\n{extra}---\n{body}')

    def run_audit(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), '--repo', str(self.repo), *args],
                              env={**os.environ, 'HOME': str(self.home)}, capture_output=True, text=True)

    def rows(self):
        result = self.run_audit('--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        return {row['name']: row for row in json.loads(result.stdout)['skills']}

    def test_audit_reports_use_owner_cost_and_broken_links(self):
        rows = self.rows()
        self.assertEqual(rows['used']['uses'], 1)
        self.assertEqual(rows['used']['last_used'], '2026-12-20')
        self.assertEqual(rows['tracked']['owner'], 'repo')
        self.assertEqual(rows['dead']['owner'], 'live-only')
        self.assertEqual(rows['dead']['listed_tokens'], len('deadUse for dead.') / 4)
        self.assertIn('no-use', rows['dead']['flags'])
        self.assertIn('broken-link:references/gone.md', rows['dead']['flags'])
        self.assertNotIn('no-use', rows['used']['flags'])

    def test_disabled_plugins_are_excluded_and_hidden_skills_cost_nothing(self):
        plugin = self.home / 'cache/pack'
        self.skill(plugin / 'skills', 'shown')
        self.skill(plugin / 'skills', 'hidden', extra='disable-model-invocation: true\n')
        plugins = self.home / '.claude/plugins'
        plugins.mkdir(parents=True)
        (plugins / 'installed_plugins.json').write_text(json.dumps(
            {'plugins': {'pack@m': [{'installPath': str(plugin)}]}}))
        settings = self.home / '.claude/settings.json'
        settings.write_text('{"enabledPlugins": {"pack@m": true}}')
        rows = self.rows()
        self.assertGreater(rows['pack:shown']['listed_tokens'], 0)
        self.assertEqual(rows['pack:hidden']['listed_tokens'], 0)
        settings.write_text('{"enabledPlugins": {"pack@m": false}}')
        self.assertNotIn('pack:shown', self.rows())

    def test_harness_only_skills_are_listed_once(self):
        self.skill(self.home / '.codex/skills', 'codex-own')
        self.skill(self.home / '.claude/skills', 'claude-own')
        (self.home / '.claude/skills/used').symlink_to(self.live / 'used')
        rows = self.rows()
        self.assertEqual(rows['codex-own']['owner'], 'codex-only')
        self.assertEqual(rows['claude-own']['owner'], 'claude-only')
        self.assertEqual(rows['used']['owner'], 'live-only')

    def test_archive_previews_then_moves_and_restores(self):
        self.assertEqual(self.run_audit('archive', 'dead').returncode, 0)
        self.assertTrue((self.live / 'dead').exists(), 'preview must not move anything')
        self.assertEqual(self.run_audit('archive', 'dead', '--apply').returncode, 0)
        self.assertFalse((self.live / 'dead').exists())
        self.assertEqual(len(list(self.archive.glob('*/dead/SKILL.md'))), 1)
        self.assertEqual(self.run_audit('restore', 'dead', '--apply').returncode, 0)
        self.assertTrue((self.live / 'dead/SKILL.md').is_file())

    def test_archive_is_all_or_nothing_and_refuses_unsafe_names(self):
        for bad in ('tracked', 'missing', '../skills', ''):
            with self.subTest(bad=bad):
                result = self.run_audit('archive', 'dead', bad, '--apply')
                self.assertEqual(result.returncode, 2)
                self.assertTrue((self.live / 'dead').exists())
                self.assertTrue((self.live / 'tracked').exists())

    def test_restore_never_overwrites_a_live_skill(self):
        self.run_audit('archive', 'dead', '--apply')
        self.skill(self.live, 'dead', body='new\n')
        self.assertEqual(self.run_audit('restore', 'dead', '--apply').returncode, 2)
        self.assertTrue((self.live / 'dead/SKILL.md').read_text().endswith('new\n'))


if __name__ == '__main__':
    unittest.main()
