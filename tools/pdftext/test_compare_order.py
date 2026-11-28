"""Checks for the host sort-order comparison."""

import unittest

from compare_order import anchor_locations, compare_document, page_delta


class CompareOrderTests(unittest.TestCase):
    def test_reordering_preserves_multiset(self):
        baseline, missing, extra, repeated, score = page_delta("three four", "four three")
        self.assertEqual((baseline, missing, extra, repeated), (2, 0, 0, 0))
        self.assertLess(score, 1)

    def test_tallies_excess_existing_word_separately(self):
        self.assertEqual(page_delta("word letter", "word word figure")[:4], (2, 1, 2, 1))

    def test_page_numbers_and_alignment(self):
        self.assertEqual(anchor_locations("three four", ["three four", "", "three four"]), "1,3")
        self.assertEqual(anchor_locations("three four", ["three", "", "four"]), "cross-page")
        self.assertEqual(anchor_locations("absent", ["three", "four"]), "")
        with self.assertRaisesRegex(ValueError, "different physical page counts"):
            compare_document(["one", ""], ["one"])


if __name__ == "__main__":
    unittest.main()
