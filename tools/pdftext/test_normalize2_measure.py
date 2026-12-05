"""Regressions for native FTS4 and numeric comparison of PDF caches."""

from io import StringIO
import csv
import unittest

from normalize2_measure import (
    NUMERIC_FIELDS, TERM_FIELDS, document_changes, fts_prefix_changes, numeric_signatures,
)


class Normalize2MeasurementTests(unittest.TestCase):
    def test_actual_prefix_lookup_separates_page_and_document_gain(self):
        before = ["alpha on—target; alpha on—position", "targeted"]
        after = ["alpha on target; alpha on position", "targeted"]
        changes = {change.term: change for change in fts_prefix_changes(before, after)}
        self.assertEqual(changes["target"].gained_pages, 1)
        self.assertFalse(changes["target"].document_gained)
        self.assertTrue(changes["position"].document_gained)
        self.assertFalse(changes["on"].document_gained)
        self.assertNotIn("on—target", changes)

    def test_actual_prefix_lookup_detects_joined_full_form_and_lost_fragment(self):
        changes = {change.term: change for change in fts_prefix_changes(["petrol\u00ad\neum"], ["petroleum"])}
        self.assertTrue(changes["petroleum"].document_gained)
        self.assertTrue(changes["eum"].document_lost)

    def test_equal_document_exact_counts_preserve_signed_page_deltas(self):
        changes = {change.term: change for change in fts_prefix_changes(
            ["word", "bare—word"], ["bare—word", "word"],
        )}
        self.assertEqual(changes["word"].baseline_exact, changes["word"].comparison_exact)
        self.assertEqual((changes["word"].gained_pages, changes["word"].lost_pages), (1, 1))

    def test_numeric_signatures_retain_exact_range_and_grouping(self):
        text = "− 10\u2009–\u200920, 1\u00a0000; 12 to 13; 5–7; 012.50; III–IV; xii–xiii; mmmdccclxxxviii–mmmcm; two—three; four to five"
        chars, numbers, ranges, roman, written = numeric_signatures(text)
        self.assertEqual(chars, "1020100012135701250")
        self.assertEqual(numbers, ["− 10\u2009–\u200920", "1\u00a0000", "12 to 13", "5–7", "012.50"])
        self.assertEqual(ranges, ["− 10\u2009–\u200920", "12 to 13", "5–7"])
        self.assertEqual(roman, ["III–IV", "xii–xiii", "mmmdccclxxxviii–mmmcm"])
        self.assertEqual(written, ["two—three", "four to five"])

    def test_document_changes_records_numeric_page_and_unchanged_digits(self):
        terms, numeric = StringIO(), StringIO()
        row = document_changes(
            "x.pdf", ["no change", "read 3\u2009–\u20095 now"],
            ["no change", "read 3 – 5 now"],
            csv.DictWriter(terms, TERM_FIELDS, delimiter="\t"), csv.writer(numeric, delimiter="\t"),
        )
        self.assertEqual(row["changed_pages"], 1)
        self.assertEqual(row["digit_changed_pages"], 0)
        self.assertEqual(row["range_changed_pages"], 1)
        self.assertEqual(numeric.getvalue().strip().split("\t"), ["x.pdf", "2", "0", "1", "1", "0", "0"])
        self.assertEqual(len(NUMERIC_FIELDS), 7)


if __name__ == "__main__":
    unittest.main()
