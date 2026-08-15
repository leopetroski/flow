import unittest

from treasure_hunter.validation import pct_diff


class ValidationTests(unittest.TestCase):
    def test_percentage_difference(self):
        self.assertEqual(pct_diff(101, 100), 1.0)

    def test_missing_or_zero_reference_is_not_comparable(self):
        self.assertIsNone(pct_diff(None, 100))
        self.assertIsNone(pct_diff(100, 0))


if __name__ == "__main__":
    unittest.main()
