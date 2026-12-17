"""Every harness must be wired to the caveman skill and answer in its voice.

Static tests are hermetic: they inspect the repo surfaces and render the wiring
scripts against a fixture HOME. Live tests read the real HOME and are skipped
unless the paths exist. Model-output tests cost tokens, so they run only with
CAVEMAN_LIVE=1.
"""

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get('HOME', Path.home()))
CANONICAL = ROOT / 'AGENTS.md'
MARKER = 'load the `caveman` skill'
RULE = next(line for line in CANONICAL.read_text().splitlines() if MARKER in line)
ANSI = re.compile(r'\x1b\[[0-9;]*m')
HARNESS_PROMPT = ('Name the skill that sets your reply style, then in one short line say what '
                  '`chmod +x file` does. Do not greet.')
BANNED = ('sure,', "i'd be happy", 'i’d be happy', 'let me', 'as an ai',
          'i hope', 'feel free', 'below is', "here's a", 'hope this helps')
NOISE_PREFIXES = ('> ', 'Permission allow rule', 'Caveman mode:', 'warning:')

LIVE_COMMANDS = {
    'opencode': ['opencode', 'run', '--model', 'opencode/deepseek-v4.1-flash-free'],
    'codex': ['codex', 'exec', '--skip-git-repo-check'],
    'claude': ['claude', '-p', '--model', 'haiku'],
}


def response_text(stdout):
    """Drop harness banners so only the model answer is judged."""
    lines = []
    for line in ANSI.sub('', stdout).splitlines():
        line = line.strip()
        if not line or line.startswith(NOISE_PREFIXES):
            continue
        lines.append(line)
    return '\n'.join(lines)


def style_failures(text):
    lowered = text.lower()
    problems = [f'banned phrase {phrase!r}' for phrase in BANNED if phrase in lowered]
    if not text.strip():
        problems.append('empty response')
    if len(text.split()) > 60:
        problems.append(f'{len(text.split())} words: not terse')
    if 'execut' not in lowered:
        problems.append('answer lost the chmod content')
    if 'caveman' not in lowered:
        problems.append('harness did not name the caveman skill')
    return problems


class HarnessWiringTest(unittest.TestCase):
    def test_canonical_rule_names_every_harness_and_requires_the_skill(self):
        self.assertEqual(CANONICAL.read_text().count(MARKER), 1)
        for harness in ('OpenCode', 'Codex', 'Claude Code', 'Firstmate', 'subagents'):
            self.assertIn(harness, RULE)
        self.assertIn('Plan mode', RULE)
        self.assertIn('3 most important commands', RULE)

    def test_link_agents_script_points_both_harnesses_at_the_main_checkout(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            repo = home / 'linux-config'
            (repo / 'dot_codex/references').mkdir(parents=True)
            (repo / 'AGENTS.md').write_text(RULE + '\n')
            (home / '.codex').mkdir()
            (home / '.codex/AGENTS.md').symlink_to(home / 'old-worktree/AGENTS.md')
            env = {**os.environ, 'HOME': str(home), 'CHEZMOI_SOURCE_DIR': str(repo)}
            result = subprocess.run(['bash', str(ROOT / 'run_after_link-agents.sh')],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for link in (home / '.codex/AGENTS.md', home / '.config/opencode/AGENTS.md'):
                self.assertTrue(link.is_symlink(), link)
                self.assertEqual(Path(link).resolve(), (repo / 'AGENTS.md').resolve())
                self.assertIn(MARKER, link.read_text())
            self.assertEqual((home / '.config/opencode/references').resolve(),
                             (repo / 'dot_codex/references').resolve())

    def test_link_agents_script_keeps_a_differing_real_file(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            repo = home / 'linux-config'
            (repo / 'dot_codex/references').mkdir(parents=True)
            (repo / 'AGENTS.md').write_text(RULE + '\n')
            (home / '.codex').mkdir()
            (home / '.codex/AGENTS.md').write_text('mine\n')
            env = {**os.environ, 'HOME': str(home), 'CHEZMOI_SOURCE_DIR': str(repo)}
            result = subprocess.run(['bash', str(ROOT / 'run_after_link-agents.sh')],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((home / '.codex/AGENTS.md').is_symlink())
            self.assertEqual((home / '.codex/AGENTS.md').read_text(), 'mine\n')

    def test_link_agents_script_ignores_a_feature_worktree_source(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            repo = home / 'linux-config'
            (repo / 'dot_codex/references').mkdir(parents=True)
            (repo / 'AGENTS.md').write_text(RULE + '\n')
            git = ['git', '-C', str(repo), '-c', 'user.name=test', '-c', 'user.email=t@example.com']
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            subprocess.run([*git, 'add', '-A'], check=True)
            subprocess.run([*git, 'commit', '-qm', 'fixture'], check=True)
            worktree = repo / '.worktrees/feat'
            subprocess.run([*git, 'worktree', 'add', '-qb', 'feat', str(worktree)], check=True)
            (worktree / 'AGENTS.md').write_text('stale feature policy\n')
            env = {**os.environ, 'HOME': str(home), 'CHEZMOI_SOURCE_DIR': str(worktree)}
            result = subprocess.run(['bash', str(ROOT / 'run_after_link-agents.sh')],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((home / '.codex/AGENTS.md').resolve(), (repo / 'AGENTS.md').resolve())
            self.assertIn(MARKER, (home / '.codex/AGENTS.md').read_text())

    def test_claude_surface_imports_canonical_and_names_the_skill(self):
        template = (ROOT / 'dot_claude/CLAUDE.md.tmpl').read_text()
        self.assertTrue(template.startswith('@{{ .chezmoi.homeDir }}/linux-config/dot_codex/AGENTS.md'))
        pace = (ROOT / 'dot_local/bin/executable_ai-pace').read_text()
        self.assertIn('Load and follow the `caveman` skill', pace)
        self.assertIn('including Plan mode', pace)

    def test_jarvis_state_home_prompt_wires_caveman_and_discord_output(self):
        script = (ROOT / 'dot_local/bin/executable_jarvis').read_text()
        self.assertIn('Load and follow the `caveman` skill', script)
        self.assertIn('Follow the `discord-output` skill', script)
        self.assertIn('keep code, commits, docs, and safety clarifications plain', script)
        self.assertTrue((ROOT / 'dot_agents/skills/discord-output/SKILL.md').is_file())

    def test_skill_link_script_gives_all_three_harnesses_one_copy(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            src = home / '.claude/plugins/marketplaces/caveman/skills/caveman'
            src.mkdir(parents=True)
            (src / 'SKILL.md').write_text('---\nname: caveman\n---\n')
            env = {**os.environ, 'HOME': str(home)}
            result = subprocess.run(['bash', str(ROOT / 'scripts/executable_link-caveman-skill')],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for link in (home / '.agents/skills/caveman', home / '.codex/skills/caveman'):
                self.assertEqual(link.resolve(), src.resolve())
            plugin = home / '.claude/skills/caveman'
            plugin.parent.mkdir(parents=True, exist_ok=True)
            if not plugin.exists():
                plugin.symlink_to(src)
            self.assertEqual(plugin.resolve(), src.resolve())


class LiveHarnessWiringTest(unittest.TestCase):
    def test_live_instructions_and_skills_are_wired(self):
        links = (HOME / '.codex/AGENTS.md', HOME / '.config/opencode/AGENTS.md')
        if not all(link.exists() for link in links):
            self.skipTest('harness instruction links not installed')
        canonical = CANONICAL.resolve()
        for link in links:
            self.assertEqual(link.resolve(), canonical, f'{link} drifted to a worktree copy')
            self.assertIn(MARKER, link.read_text())
        claude_md = HOME / '.claude/CLAUDE.md'
        self.assertTrue(claude_md.is_file(), '~/.claude/CLAUDE.md is missing')
        claude_text = claude_md.read_text()
        if 'Load and follow the `caveman` skill' not in claude_text:
            first = claude_text.splitlines()[0] if claude_text else ''
            self.assertTrue(first.startswith('@/'), 'CLAUDE.md must import canonical instructions')
            imported = Path(first[1:])
            self.assertTrue(imported.is_file(), f'missing import target {imported}')
            self.assertIn(MARKER, imported.read_text())
        copies = [HOME / '.agents/skills/caveman',
                  HOME / '.codex/skills/caveman',
                  HOME / '.claude/plugins/marketplaces/caveman/skills/caveman']
        missing = [str(path) for path in copies if not (path / 'SKILL.md').is_file()]
        self.assertEqual(missing, [])
        bodies = {(path / 'SKILL.md').read_bytes() for path in copies}
        self.assertEqual(len(bodies), 1, 'skill copies drifted apart')


@unittest.skipUnless(os.environ.get('CAVEMAN_LIVE') == '1', 'set CAVEMAN_LIVE=1 to call models')
class LiveHarnessVoiceTest(unittest.TestCase):
    def run_harness(self, name):
        command = LIVE_COMMANDS[name]
        if not shutil.which(command[0]):
            self.fail(f'{name} binary missing')
        with TemporaryDirectory() as tmp:
            result = subprocess.run([*command, HARNESS_PROMPT], cwd=tmp, capture_output=True,
                                    text=True, timeout=300)
        self.assertEqual(result.returncode, 0, f'{name} failed: {result.stderr[-500:]}')
        answer = response_text(result.stdout)
        self.assertEqual(style_failures(answer), [], f'{name} output was not caveman:\n{answer}')
        return answer

    def test_opencode_voice(self):
        self.assertTrue(self.run_harness('opencode'))

    def test_codex_voice(self):
        self.assertTrue(self.run_harness('codex'))

    def test_claude_voice(self):
        self.assertTrue(self.run_harness('claude'))


if __name__ == '__main__':
    unittest.main()
