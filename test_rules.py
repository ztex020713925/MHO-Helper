"""Run with python -m unittest -v test_rules. No game assets required."""
import unittest
from unittest.mock import patch

import numpy as np

from analyze import FIXED, TABLES, best_match, cards, grade_for_roll


class RollTests(unittest.TestCase):
    def test_every_roll_can_be_graded_without_a_label(self):
        # Numeric recognition relies on a unique result for (level, Cost, value).
        for level, table in TABLES.items():
            for (cost, stat), values in table.items():
                with self.subTest(level=level, cost=cost, stat=stat):
                    self.assertEqual(len(values), 4)
                    self.assertEqual(sorted(set(values)), list(values))
                    for grade, value in enumerate(values):
                        self.assertEqual(grade_for_roll(level, cost, value), grade)
            for value in FIXED[level].values():
                self.assertEqual(grade_for_roll(level, 3, value), 4)

    def test_same_percentage_different_grades(self):
        self.assertEqual(grade_for_roll(10, 1, 361), 3)
        self.assertEqual(grade_for_roll(10, 4, 361), 0)
        self.assertEqual(grade_for_roll(1, 1, 181), 3)
        self.assertEqual(grade_for_roll(10, 1, 181), 0)

    def test_unknown_or_ambiguous_rolls_are_skipped(self):
        for args in ((5, 1, 181), (1, 2, 181), (1, 1, 999)):
            self.assertEqual(grade_for_roll(*args), -1)
        with patch.dict(TABLES[1], {(1, "other"): (181,)}):
            self.assertEqual(grade_for_roll(1, 1, 181), -1)

    def test_weak_or_close_matches_are_skipped(self):
        self.assertIsNone(best_match([(0.4, 1), (0.6, 3)], 0.68, 0.08))
        self.assertIsNone(best_match([(0.9, 1), (0.91, 3)], 0.68, 0.08))
        self.assertEqual(best_match([(0.5, 1), (0.91, 3)], 0.68, 0.08), 3)

    def test_gold_card_crop(self):
        frame = np.zeros((250, 420, 3), dtype=np.uint8)
        frame[10:212, 12:156] = (20, 185, 255)  # 144 x 202 card
        frame[10:154, 180:324] = (20, 185, 255)  # square icon
        frame[10:80, 335:385] = (20, 185, 255)  # tiny card
        (bounds, crop), = cards(frame)
        self.assertEqual(bounds, (12, 10, 144, 202))
        self.assertEqual(crop.shape, (404, 288))


if __name__ == "__main__":
    unittest.main()
