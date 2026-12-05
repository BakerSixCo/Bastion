"""Gated comparisons only use dated peers with matching conditions."""

import unittest

from audit_core import Evidence, Measure
from corpus import Source
from gated_compare import compare_gates, scope


def finding(name, date, amount, setting="same", viable=True, flags=()):
    source = Source(name, date, "own", flags, "fixture")
    return Evidence(source, 1, 1, 0, "fixture", "example",
                    (("setting", setting),), Measure("min", amount, amount), viable)


class Gates(unittest.TestCase):
    def test_selects_gated_metadata(self):
        self.assertTrue(scope(finding("other.pdf", "2000", 1, flags=("owner-gated",)).source))
        self.assertFalse(scope(finding("other.pdf", "2000", 1).source))

    def test_latest_like_condition_used(self):
        observed = finding("gated.pdf", "2001", 1)
        older = finding("peer-old.pdf", "2012", 1)
        later = finding("peer-new.pdf", "2025", 3)
        unrelated = finding("peer-unrelated.pdf", "2026", 1, "different")
        hits = list(compare_gates([observed], [older, later, unrelated]))
        self.assertEqual(hits, [(observed, [later])])

    def test_does_not_flatten_contemporaneous_disagreement(self):
        observed = finding("gated.pdf", "2001", 1)
        peers = [finding("a.pdf", "2025", 3), finding("b.pdf", "2025-06", 1)]
        self.assertEqual(list(compare_gates([observed], peers)), [])

    def test_unknown_date_and_unresolved_measurement(self):
        observed = finding("gated.pdf", "2001", 1)
        peers = [finding("a.pdf", None, 3), finding("b.pdf", "2025", 3, viable=False)]
        self.assertEqual(list(compare_gates([observed], peers)), [])


if __name__ == "__main__":
    unittest.main()
