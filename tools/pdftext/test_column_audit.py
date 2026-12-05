"""Regression checks for column layout, matching, and switch classification."""

import unittest

from column_audit import prepare, score


LEFT = [
    "The freight office stores empty shipping boxes",
    "behind the recorded shipment counter where visitors",
    "can request replacement paper forms and labels",
    "before the reception area closes each evening.",
    "Separate instructions apply to oversized deliveries.",
]
RIGHT = [
    "A gardening club shares bright yellow flowers",
    "with neighbors down the street and volunteers",
    "who tend the community plots in the park",
    "on weekends throughout the warm summer months.",
    "The greenhouse opens on the first Saturday.",
]
LAYOUT = "\n".join(f"{left:58} {right}" for left, right in zip(LEFT, RIGHT))
VISUAL_ORDER = "\n".join(line for row in zip(LEFT, RIGHT) for line in row)
COLUMN_ORDER = "\n".join(LEFT + RIGHT)


class ColumnAuditTests(unittest.TestCase):
    def test_interruption_vs_column_reading_order(self):
        layout = prepare(LAYOUT)
        self.assertEqual(layout.dual_rows, 5)
        self.assertGreaterEqual(len(layout.joins), 4)
        visual = score(layout, VISUAL_ORDER)
        self.assertTrue(visual.flagged)
        self.assertGreaterEqual(visual.interleaved, 4)
        column = score(layout, COLUMN_ORDER)
        self.assertEqual(column.interleaved, 0)
        self.assertEqual(column.resolved, visual.resolved)

    def test_unbroken_single_column_does_not_propose_a_gutter(self):
        self.assertIsNone(prepare("\n".join(LEFT)))

    def test_short_table_cells_do_not_propose_a_gutter(self):
        table = "\n".join(f"dry item {i:3}     size {i:3}           price {i:3}"
                          for i in range(15))
        self.assertIsNone(prepare(table))

    def test_variable_midline_padding_does_not_establish_a_margin(self):
        padded = "\n".join(f"{left:58}{' ' * (index * 7 + 1)}{right}"
                           for index, (left, right) in enumerate(zip(LEFT, RIGHT)))
        self.assertIsNone(prepare(padded))

    def test_only_one_column_can_match(self):
        result = score(prepare(LAYOUT), "\n".join(LEFT))
        self.assertEqual(result.resolved, 0)
        self.assertFalse(result.flagged)

    def test_repeated_matches_do_not_label_duplicate_ranges(self):
        result = score(prepare(LAYOUT), VISUAL_ORDER + "\n" + VISUAL_ORDER)
        self.assertEqual(result.resolved, 0)
        self.assertFalse(result.flagged)

    def test_reversed_lines_are_recorded_separately(self):
        result = score(prepare(LAYOUT), "\n".join(list(reversed(LEFT)) + RIGHT))
        self.assertGreater(result.reversed, 0)
        self.assertFalse(result.flagged)


if __name__ == "__main__":
    unittest.main()
