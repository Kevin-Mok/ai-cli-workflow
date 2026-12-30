"""Contract for the Blood App skill's project generator."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'dot_agents/skills/blood-app'


class BloodAppTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def generate(self, *args):
        return subprocess.run(
            ['bash', SKILL / 'scripts/bootstrap', 'sample', '--root', self.root, *args],
            text=True, capture_output=True)

    def test_requires_explicit_pin(self):
        for args in [(), ('--toolchain', 'latest')]:
            result = self.generate(*args, '--apply')
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn('--toolchain', result.stderr)
            self.assertFalse((self.root / 'sample').exists())

    def test_preview_then_create_once(self):
        args = ('--toolchain', '0.0.25', '--native')
        project = self.root / 'sample'
        preview = self.generate(*args)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn('native/shim.c', preview.stdout)
        self.assertFalse(project.exists())
        created = self.generate(*args, '--apply')
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertIn('toolchain: "0.0.25"', (project / 'workspace.blood').read_text())
        self.assertIn('0.0.25', (project / 'scripts/check').read_text())
        self.assertTrue((project / 'native/shim_tests.blood').is_file())
        self.assertEqual(self.generate(*args, '--apply').returncode, 2)

    def test_installation_paths(self):
        paths = (ROOT / 'sync-paths').read_text().splitlines()
        self.assertIn('name: blood-app\n', (SKILL / 'SKILL.md').read_text())
        self.assertIn('display_name: "Blood App"', (SKILL / 'agents/openai.yaml').read_text())
        for path in SKILL.rglob('*'):
            if path.is_file():
                self.assertIn(f'"{path.relative_to(ROOT)}"', paths)
        self.assertFalse(any('/blood-rewrite/' in path for path in paths))
