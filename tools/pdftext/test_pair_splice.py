"""Focused tests for cross-column proximity screening."""

import unittest

from pair_splice import find_targets, screen_page


LEFT = (
    "the cold injury examples at the workshop",
    "were repeated with seasonal illustrations",
    "and followed by a lengthy equipment discussion",
    "to help readers identify the relevant materials",
    "before moving on to the concluding discussion",
)
RIGHT = (
    "the separate generator illustrations provide",
    "a timeline of 25 minutes for its display cycle",
    "and include additional panels and notes",
    "which several contributors prepared independently",
    "for use alongside the training equipment",
)


def fixture(left=LEFT, right=RIGHT):
    visual = "\n".join(f"{a:<60}{b}" for a, b in zip(left, right))
    true = "\n".join(f"{a} {b}" for a, b in zip(left, right))
    stream = "\n".join(left + right)
    return visual, true, stream


class PairSpliceTests(unittest.TestCase):
    def test_finds_only_cross_column_pairs_crossing_line_window(self):
        rows = screen_page("fixture.pdf", 1, *fixture())
        self.assertEqual(len(rows), 1)
        cold = next(row for row in rows if row.subject == "cold injury")
        self.assertEqual((cold.subject_side, cold.number_side), ("left", "right"))
        self.assertEqual((cold.true_distance, cold.stream_distance), (1, 6))
        self.assertEqual(cold.numeric_unit, "25 minutes")

    def test_drops_repeated_and_already_close_quantities(self):
        visual, true, stream = fixture()
        self.assertEqual(screen_page("fixture.pdf", 1, visual, true, true), [])
        self.assertEqual(screen_page("fixture.pdf", 1, visual, true + "\n25 minutes", stream), [])

    def test_units_and_model_spacing(self):
        targets = list(find_targets("Heat stress 2\u00a0hours | 3°C | 4 mm Hg | 5 mg/kg | 6mL", 7))
        self.assertEqual([target.kind for target in targets],
                         ["subject", "duration", "temperature", "pressure", "dose", "dose"])
        self.assertEqual([target.line for target in targets], [7] * 6)
        self.assertEqual(list(find_targets("Figure 7 p. 11 revision 1999", 1)), [])
        self.assertEqual([target.text for target in find_targets("1/2 hours | 1’/ 2 hours", 1)],
                         ["1/2 hours"])


if __name__ == "__main__":
    unittest.main()
