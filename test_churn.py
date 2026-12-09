import unittest
from split import partition

class SplitTest(unittest.TestCase):
    def test_hash_stable_and_disjoint(self):
        ids = [str(x) for x in range(1000)]
        groups = [partition(x) for x in ids]
        self.assertEqual(groups, [partition(x) for x in ids])
        self.assertEqual(set(groups), {'train', 'test'})
        self.assertEqual(len(set(ids)), len(ids))

if __name__ == '__main__':
    unittest.main()
