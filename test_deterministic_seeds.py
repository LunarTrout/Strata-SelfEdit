"""Offline unit tests for deterministic_seeds (P0.3). No GPU, no live engine."""
import unittest

import deterministic_seeds as ds


class DeterministicSeedsTests(unittest.TestCase):
    def test_derive_seed_stable(self):
        a = ds.derive_seed("manifest-sha", "task-7", 3)
        b = ds.derive_seed("manifest-sha", "task-7", 3)
        self.assertEqual(a, b)
        self.assertNotEqual(a, ds.derive_seed("manifest-sha", "task-7", 4))

    def test_abba_seeds_distinct_and_stable_per_order(self):
        s1a, s2a = ds.abba_seeds("m", "t", 0)
        s1b, s2b = ds.abba_seeds("m", "t", 0)
        self.assertEqual((s1a, s2a), (s1b, s2b))  # stable across calls
        self.assertNotEqual(s1a, s2a)             # A/B order != B/A order
        # different replicate -> different seeds
        s1c, _ = ds.abba_seeds("m", "t", 1)
        self.assertNotEqual(s1a, s1c)

    def test_negative_replicate_rejected(self):
        with self.assertRaises(ValueError):
            ds.derive_seed("m", "t", -1)

    def test_sampling_seeds_within_valid_range(self):
        for rep in range(5):
            s1, s2 = ds.abba_sampling_seeds("m", "t", rep)
            self.assertGreaterEqual(s1, 1); self.assertLessEqual(s1, 2**31 - 1)
            self.assertGreaterEqual(s2, 1); self.assertLessEqual(s2, 2**31 - 1)
            self.assertNotEqual(s1, s2)

    def test_sampling_seed_stable_and_distinct_per_order(self):
        a = ds.abba_sampling_seeds("m", "t", 2)
        b = ds.abba_sampling_seeds("m", "t", 2)
        self.assertEqual(a, b)
        self.assertNotEqual(a[0], ds.abba_sampling_seeds("m", "t", 3)[0])

    def test_supports_seed_explicit(self):
        self.assertFalse(ds.supports_seed({}))
        self.assertFalse(ds.supports_seed({"sampling": {}}))
        self.assertTrue(ds.supports_seed({"sampling": {"seed": 1}}))


if __name__ == "__main__":
    unittest.main()