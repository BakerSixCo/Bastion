"""Historic triage, local coverage, and source-anchor cases."""

import unittest

from corpus import Source
from dosing import comparison_key, drug_pattern, scan_medications
from historic_followup import (
    DUPLICATE, MEDICATION, MEDICINE_AMOUNT, NON_OPERATIVE,
    clinical_gap, compare_medication, guard_decision, numeric_medications, out_of_scope,
)
from historic_source_checks import locate


ALIASES = {"testamine": "testamine"}
NAMES = drug_pattern(ALIASES)


def dose(document, edition, amount):
    source = Source(document, edition, "official", (), "fixture")
    text = f"For anaphylaxis, give the initial adult dose of {amount} IM testamine."
    return next(scan_medications(source, 1, text, ALIASES, NAMES))


class HistoricFollowupTest(unittest.TestCase):
    def test_sources_group_by_condition_and_normalized_unit(self):
        old = dose("old.pdf", "1990", "250 mcg")
        matching = dose("new.pdf", "2020", "0.25 mg")
        newer = dose("latest.pdf", "2024", "250 mg")
        peers = {comparison_key(old): [matching, newer]}
        status, evidence = compare_medication(old, peers)
        self.assertEqual(status, "contradicted")
        self.assertEqual(evidence, [newer])
        status, _ = compare_medication(old, {comparison_key(old): [matching]})
        self.assertEqual(status, "superseded wording")

    def test_numeric_resolution_distinguishes_concentration_from_dose(self):
        item = {"measure": {"unit": "g", "low": .00025, "high": .00025}}
        expect = dose("old.pdf", "1990", "250 mcg")
        other = dose("old.pdf", "1990", "25 mcg")
        self.assertEqual(numeric_medications(item, [expect, other]), [expect])

    def test_gaps_require_no_newer_or_undated_document_covering_both_subjects(self):
        documents = [
            {"document": "old.pdf", "edition": "1990", "readable": True, "topics": {"scabies"},
             "drugs": {"testamine"}},
            {"document": "dated.pdf", "edition": "2020", "readable": True, "topics": {"scabies"},
             "drugs": {"other"}},
        ]
        args = ("treat scabies with testamine", {"scabies"}, {"testamine"}, documents, "old.pdf", "1990")
        self.assertEqual(clinical_gap(*args)["related_peer_documents"], ["dated.pdf"])
        documents.append({"document": "undated.pdf", "edition": None, "readable": True,
                          "topics": {"scabies"}, "drugs": {"testamine"}})
        self.assertIsNone(clinical_gap(*args))

    def test_non_drinking_and_non_instruction_scope_is_explicit(self):
        self.assertTrue(out_of_scope({"quantity": "water-boil-duration"},
                                     "Dip in boiling water for 15 seconds."))
        self.assertFalse(out_of_scope({"quantity": "water-boil-duration"},
                                      "Boil drinking water for a minute."))
        self.assertFalse(out_of_scope({"quantity": MEDICATION},
                                      "Take this named medicine by mouth in the directed dose."))
        self.assertTrue(out_of_scope({"quantity": MEDICINE_AMOUNT}, "catalogue entry", True))

    def test_precision_guards_preserve_mixed_or_misattributed_claims(self):
        cases = (
            (NON_OPERATIVE, MEDICATION, "Training candidate confirms the medicine order."),
            (DUPLICATE, MEDICATION, "Drug A 1 MU/day and Testamine 2 mg."),
            ("no newer source", "cooking-safe-internal-temp", "Fresh pork and smoked products"),
            ("no newer source", "nuclear-sheltering-duration", "Readings prove there is no dangerous fallout."),
        )
        for status, quantity, quote in cases:
            with self.subTest(status=status, quantity=quantity):
                row = {"status": status, "historical": {"quantity": quantity, "quote": quote}}
                self.assertEqual(guard_decision(row)["status"], "unresolved")
                self.assertEqual(row["status"], status)

    def test_verified_quote_retains_original_layout(self):
        original = "Heading\r\nExact  source\r\nwords recorded."
        source = Source("old.pdf", "1990", "official", (), "fixture")
        record = locate({"old.pdf": (source, [original])}, ("old.pdf", 1, "Exact source words"))
        expected = "Exact  source\r\nwords"
        self.assertEqual(record["quote"], expected)
        self.assertEqual(original[record["offset"]:record["offset"] + len(expected)], expected)


if __name__ == "__main__":
    unittest.main()
