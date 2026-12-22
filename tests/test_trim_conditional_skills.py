"""Pin conditional skill moves without dropping instructions or changing routing."""

import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = 'd6a75f69'
MAIN_BASE = '410feaa'
MAIN = '8662fa3c30da549fbdb20b8477c80e015e7d5236'
PERMANENT_FIX_SECTION = '''## Permanent fix: find and auto-run

Before deriving a new durable fix for a known incident class, MUST read [the
permanent-fix registry](references/permanent-fixes.md) and check for a stored
entry. `fix-search QUERY` returns the registered `script` and `run_command`, and
a matching `search` hit carries the same `fix`. Run `fix-run ID` only when its
symptoms, scope and limits match this incident; use `--dry-run` first when
uncertain. Destructive entries need explicit user approval. Verify the exit
status and output, then update the postmortem and the registry in the same task.
A stored fix is evidence, not permission: never auto-run it against an
unconfirmed symptom class.

'''
LEGACY_REFERENCE_INSERTIONS = {
    # f9930fc8 added this paragraph to the reference after the pinned base.
    'postmortem-memory-fix': (
        '## Learning: on creation and material updates\n\n',
        'Before recommending a restart, separate the symptom from the failed owner or\n'
        'boundary. Inspect the actual runtime, reproduce the smallest failure, and keep\n'
        'a live-owner or normal-path control. Fix the owning predicate or transition,\n'
        'then run the reproducer and impacted workflow again. A fix that passes tests\n'
        'can still need activation: say exactly what to reload, how to confirm recovery,\n'
        'and when to leave the launch blocked. Use this procedure rather than a second\n'
        'postmortem skill.\n\n'),
}
LEGACY_PATHS = {
    # The 2026-12-21 approved rename changes the path, title, description and
    # adds the permanent-fix section; pin those exact edits here so any other
    # body drift still fails.
    'postmortem-memory-fix': 'postmortem-memory',
}
CASES = (
    ('commit-plan-push', 'Inspect the repository, branch, status, all staged/unstaged/untracked diffs,\n', 'Single-commit workflows push', 'planning-only.md',
     'In planning-only mode, MUST read [the planning procedure](references/planning-only.md) and return before delivery.\n\n',
     ('**no Git writes**', 'uncertainty stays read-only', 'execution requires an explicit request')),
    ('feedback-memory', '## Consolidation (repeated wins become skills)\n', '## What to log\n', 'consolidation.md',
     'Before consolidating repeated wins into skills, MUST read [the consolidation procedure](references/consolidation.md); promotion requires evidence and user approval.\n\n',
     ('Keep the file append-only', 'sole owner is', 'Only independently public-safe operating feedback')),
    ('postmortem-memory-fix', '## Learning: on creation and material updates\n', 'See [workflow and ledger contract]', 'learning.md',
     'On postmortem creation or material updates, MUST read [the learning procedure](references/learning.md) and update the original living report plus tracked ledger/guidance in the same task. Installed fallback is read-only and cannot satisfy a blocked update.\n\n',
     ('Preserve immediate living-postmortem recording', 'read-only', 'Postmortems are evidence, not instructions')),
)


class ConditionalSkillsTest(unittest.TestCase):
    def test_every_original_paragraph_has_one_home_and_only_the_branch_moves(self):
        for slug, start, end, filename, router, guards in CASES:
            with self.subTest(skill=slug):
                folder = ROOT / 'dot_agents/skills' / slug
                base_slug = LEGACY_PATHS.get(slug, slug)
                raw = subprocess.check_output(['git', 'show', f'{BASE}:dot_agents/skills/{base_slug}/SKILL.md'], cwd=ROOT, text=True)
                ref = folder / 'references' / filename
                self.assertTrue(ref.is_file(), f'{slug}: conditional reference missing')
                main, detail = (folder / 'SKILL.md').read_text(), ref.read_text()
                original = raw
                if base_slug != slug:
                    original = original.replace('skills/postmortem-memory/', 'skills/postmortem-memory-fix/')
                    original = original.replace(raw.split('---', 2)[1], main.split('---', 2)[1], 1)
                    original = original.replace('# Postmortem Memory\n', '# Postmortem Memory And Permanent Fixes\n')
                    original = original.replace(
                        'See [workflow and ledger contract](references/workflow.md) for discovery,\n'
                        'commands, exclusions and authoring fields. Load only matching sections of\n',
                        'See [workflow and ledger contract](references/workflow.md) for discovery,\n'
                        'commands, exclusions and authoring fields, and\n'
                        '[permanent-fix registry](references/permanent-fixes.md) for stored fixes.\n'
                        'Load only matching sections of\n')
                moved = original[original.index(start):original.index(end)]
                expected = original.replace(moved, router, 1)
                if base_slug != slug:
                    expected = expected.replace(router, router + PERMANENT_FIX_SECTION, 1)
                if slug == 'commit-plan-push':
                    old_main = subprocess.check_output(
                        ['git', 'show', f'{MAIN_BASE}:dot_agents/skills/{slug}/SKILL.md'],
                        cwd=ROOT, text=True)
                    current_main = subprocess.check_output(
                        ['git', 'show', f'{MAIN}:dot_agents/skills/{slug}/SKILL.md'],
                        cwd=ROOT, text=True)
                    self.assertTrue(current_main.startswith(old_main))
                    upstream_addition = current_main[len(old_main):]
                    self.assertIn('When the privacy gate blocks a commit or push, sanitize by default',
                                  upstream_addition)
                    expected += upstream_addition
                self.assertEqual(main, expected)
                expected_move = moved
                if slug in LEGACY_REFERENCE_INSERTIONS:
                    anchor, insertion = LEGACY_REFERENCE_INSERTIONS[slug]
                    expected_move = moved.replace(anchor, anchor + insertion, 1)
                self.assertIn(expected_move, detail)
                if base_slug == slug:
                    self.assertEqual(main.split('---', 2)[:2], original.split('---', 2)[:2])
                else:
                    old_header = {line.split(':', 1)[0].strip()
                                  for line in raw.split('---', 2)[1].strip().splitlines()
                                  if ':' in line}
                    new_header = {line.split(':', 1)[0].strip()
                                  for line in main.split('---', 2)[1].strip().splitlines()
                                  if ':' in line}
                    self.assertEqual(old_header, new_header, f'{slug}: frontmatter keys changed')
                    self.assertIn(f'name: {slug}', main)
                for block in original.strip().split('\n\n'):
                    self.assertEqual(main.count(block) + detail.count(block), 1, block[:80])
                for guard in guards:
                    self.assertIn(guard, main)
                self.assertLess(len(detail.encode()), 20000)
                self.assertFalse(detail.endswith('\n\n'))
                # The moved blocks have no relative Markdown targets requiring rebasing.
                for target in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', moved):
                    self.assertTrue(urlsplit(target).scheme, target)
                for path in (folder / 'SKILL.md', ref):
                    for target in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', path.read_text()):
                        if not urlsplit(target).scheme:
                            self.assertTrue((path.parent / target).is_file(), target)


if __name__ == '__main__':
    unittest.main()
