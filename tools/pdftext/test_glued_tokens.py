"""Focused tests for the PDF glue audit."""

import unittest

from glued_tokens import count_missing, missing_prefixes, scan, verify_fts4


class GlueAuditTests(unittest.TestCase):
    def test_immediate_and_mixed_joiners(self):
        row, _ = scan(["alpha\u00a0beta gamma\u2014\u00a0delta eps\u2014\u2014theta"])
        self.assertEqual(row.runs, 3)
        self.assertEqual(row.hidden, {"beta": 1, "delta": 1, "theta": 1})
        self.assertEqual(row.points["\u00a0"].immediate, 1)
        self.assertEqual(row.points["\u00a0"].in_runs, 2)
        self.assertEqual(row.points["\u2014"].immediate, 0)
        self.assertEqual(row.points["\u2014"].in_runs, 3)
        self.assertEqual(row.points["\u2014"].hidden, {"delta": 1, "theta": 1})

    def test_hidden_suffix_can_be_available_as_other_prefix(self):
        row, tokens = scan(["same\u2014same alpha\u2014Tag alpha\u2014Lost tagger"])
        self.assertEqual(row.runs, 3)
        self.assertEqual(row.hidden, {"tag": 1, "lost": 1})
        missing = missing_prefixes(tokens, row.hidden)
        self.assertEqual(missing, {"lost"})
        self.assertEqual(count_missing(row.hidden, missing), 1)
        self.assertEqual(
            missing_prefixes(tokens | {"lostest"}, row.hidden), set()
        )

    def test_soft_hyphen_wraps_have_their_own_count(self):
        row, _ = scan(["book\u00admark book\u00ad\nmark book\u00ad \n mark end\u00ad\n"])
        self.assertEqual(row.soft_hyphen_wraps, 2)
        self.assertEqual(row.points["\u00ad"].immediate, 1)
        self.assertEqual(row.hidden, {"mark": 1})

    def test_digits_boundaries_and_non_ascii_marks(self):
        row, _ = scan(["x:wise x-y x2\u00a0word \u00a0word x\u0301y x\u2212y"])
        self.assertEqual(row.hidden, {"y": 2})
        self.assertEqual(row.runs, 2)
        self.assertEqual(set(row.points), {"\u0301", "\u2212"})

    def test_host_sqlite_fts4_matches_estimate(self):
        chars = "\u00a0\u00ad\u0301\u2009\u2010\u2011\u2013\u2014\u2019\u202f\u2212\ufffd\U0001F642"
        self.assertEqual(verify_fts4(chars), len(chars))


if __name__ == "__main__":
    unittest.main()
