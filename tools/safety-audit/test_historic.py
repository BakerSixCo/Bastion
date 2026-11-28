"""Tests for historic scope, matching and chronology."""

import unittest

from audit_core import Evidence, Measure
from corpus import Source, _source_edition
from historic import classify, edition_key, historic, is_older, newest_candidates


def fixture(name, date, low, high=None, *, profile="same", compare=True, flags=()):
    source = Source(name, date, "own", flags, "fixture")
    measure = Measure("min", low, low if high is None else high)
    return Evidence(source, 1, 1, 0, "Synthetic reading", "example",
                    (("profile", profile),), measure, compare)


class HistoricTest(unittest.TestCase):
    def test_history_scope_uses_flags_and_full_manifest_dates(self):
        self.assertTrue(historic(fixture("old", "1791", 1).source))
        self.assertTrue(historic(fixture("flagged", "2025", 1, flags=("historic",)).source))
        self.assertFalse(historic(fixture("current", "2010", 1).source))
        self.assertTrue(edition_key("1791-09"))
        self.assertFalse(edition_key("unspecified"))

    def test_opening_title_imprint_is_not_limited_to_first_three_pages(self):
        pages = ["No recognized publisher date"] * 6 + ["First Edition\n1 June 2001"]
        self.assertEqual(_source_edition("example.pdf", {}, pages), ("2001", "opening title imprint"))

    def test_chronology_orders_only_at_common_precision(self):
        self.assertTrue(is_older("2010-07", "2011"))
        self.assertTrue(is_older("2026-03", "2026-04"))
        self.assertFalse(is_older("2026", "2026-04"))
        peers = [fixture("a", "2026-01", 3), fixture("b", "2026-07", 3),
                 fixture("c", "2026", 3), fixture("d", "2024", 3)]
        self.assertEqual([item.source.document for item in newest_candidates(peers)], ["b", "c"])

    def test_compare_newest_with_exact_condition(self):
        rows = [fixture("historical", "2000", 4), fixture("older_peer", "2011", 4),
                fixture("latest_peer", "2022", 9), fixture("unlike", "2026", 4, profile="other")]
        item, status, peers, _ = list(classify(rows))[0]
        self.assertEqual((item.source.document, status), ("historical", "contradicted"))
        self.assertEqual([peer.source.document for peer in peers], ["latest_peer"])

    def test_missing_same_and_unresolved(self):
        old = fixture("historical", "2000", 3)
        later = fixture("later", "2020", 3)
        self.assertEqual(list(classify([old, later]))[0][1], "superseded wording")
        self.assertEqual(list(classify([old]))[0][1], "no newer source")
        self.assertEqual(list(classify([old, fixture("unknown", None, 3)]))[0][1], "unresolved")
        self.assertEqual(list(classify([fixture("ambiguity", "1998", 3, compare=False)]))[0][1], "unresolved")
        self.assertEqual(list(classify([old, fixture("range", "2020", 2, 4)]))[0][1], "unresolved")


if __name__ == "__main__":
    unittest.main()
