import runpy
import unittest
from pathlib import Path

guard = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/executable_agent-cpu'))


class AgentCPU(unittest.TestCase):
    def test_shared_ceiling(self):
        for count in range(1, 65):
            mask = guard['pool'](count)
            self.assertEqual(len(mask), max(1, count * 4 // 5))
            self.assertLessEqual(mask, set(range(count)))

    def test_nested_workers(self):
        tree = {1: ('i3bar', 0), 2: ('codex', 0), 3: ('sh', 2),
                4: ('blood', 3), 5: ('opencode', 0), 6: ('claude', 0)}
        self.assertEqual(guard['workers'](tree), {2, 3, 4, 5, 6})

    def test_restricted_worker(self):
        self.assertEqual(guard['target']({0}, {2, 3}), {2, 3})
        self.assertEqual(guard['target']({2}, {2, 3}), {2})

    def test_admission(self):
        self.assertFalse(guard['admit'](10, 12))
        self.assertTrue(guard['admit'](1, 12))


if __name__ == '__main__':
    unittest.main()
