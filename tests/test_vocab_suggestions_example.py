import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'dot_agents/skills/vocab-suggestions/SKILL.md'
EXAMPLE = ROOT / 'dot_agents/skills/vocab-suggestions/references/example-community-theater.md'


class VocabSuggestionsExampleTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SKILL.is_file(), 'vocab-suggestions skill is missing')
        self.assertTrue(EXAMPLE.is_file(), 'worked example is missing')

    def sections(self):
        text = EXAMPLE.read_text()
        starts = [match.start() for match in re.finditer(r'^\*\*.+?\*\* — ', text, re.M)]
        self.assertTrue(starts, 'example has no term entries')
        bounds = starts + [text.index('\nAdopt ') if '\nAdopt ' in text else len(text)]
        return [text[start:end] for start, end in zip(bounds, bounds[1:])]

    def test_example_has_exactly_three_terms(self):
        self.assertEqual(len(self.sections()), 3, 'skill caps output at three terms')

    def test_each_term_has_meaning_usage_and_own_rewrite(self):
        for section in self.sections():
            term = re.match(r'\*\*(.+?)\*\* — (.+)', section, re.S)
            self.assertIsNotNone(term, section[:60])
            self.assertTrue(term.group(2).strip(), 'term needs a one-line meaning')
            usage = re.search(r'Usage: "?([^\n]+)', section)
            rewrite = re.search(r'Your prompt: "?([^\n]+)', section)
            self.assertIsNotNone(usage, 'term needs a usage sentence')
            self.assertIsNotNone(rewrite, 'term needs its own rewritten prompt')
            self.assertIn(term.group(1), rewrite.group(1), 'rewrite must use its own term')

    def test_example_rewrites_are_distinct_not_one_combined_rewrite(self):
        rewrites = [re.search(r'Your prompt: "?([^\n]+)', section).group(1)
                    for section in self.sections()]
        self.assertEqual(len(set(rewrites)), 3, 'rewrites must differ per term')
        self.assertNotRegex(EXAMPLE.read_text(), r'(?i)combined rewrite')

    def test_example_is_non_software_and_names_one_first_adoption(self):
        text = EXAMPLE.read_text()
        self.assertIn('community theater', text.lower())
        self.assertIn('Adopt `', text)
        self.assertEqual(text.count('\nAdopt `'), 1, 'exactly one adoption recommendation')

    def test_skill_template_still_requires_the_per_term_shape(self):
        skill = SKILL.read_text()
        for marker in ('**<term>**', 'Usage:', 'Your prompt:'):
            self.assertIn(marker, skill)
        self.assertIn('Per term, never one combined rewrite', skill)


if __name__ == '__main__':
    unittest.main()