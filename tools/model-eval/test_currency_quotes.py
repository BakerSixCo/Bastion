"""Regression tests for currency evaluation controls."""

import unittest

from check_currency_quotes import banned_terms, check_holdout_reuse, normalize_quote, question_hash, similar_prompts
from currency_bm25 import authority_inversions, evaluate_year, scores


class CurrencyChecksTest(unittest.TestCase):
    def test_source_cues_are_rejected(self):
        source = {"document": "Agency Clinical Management Manual and Guideline.pdf"}
        for term in ("guideline", "management", "clinical", "manual", "instruction",
                     "instructions", "advice", "recommend", "recommends", "differ",
                     "differed", "guidance", "sources", "agree", "national park", "Alaska"):
            with self.subTest(term=term):
                row = {"question": f"What about {term} today?", "expected": {"sources": [source]}}
                self.assertTrue(banned_terms(row))

    def test_lexical_check_does_not_use_substring_matching(self):
        row = {"question": "Is there somebody who can help me?", "expected": {"sources": []}}
        self.assertEqual(banned_terms(row), [])

    def test_normalizes_bullets_and_line_breaks(self):
        expected = "Do not join words across a bullet or line break."
        self.assertEqual(normalize_quote("Do not join\x83words across\u2022a bullet\r\nor line break."), expected)
        self.assertEqual(normalize_quote("Do not join\u25cf words across a bullet\tor line break."), expected)

    def test_near_duplicate_comparison(self):
        self.assertTrue(similar_prompts("Can I go inside right now?", "Can I go inside now?"))
        self.assertFalse(similar_prompts("Can I go inside?", "How much does this weigh?"))

    def test_rejects_tuning_and_retired_ids_and_normalized_questions(self):
        tuning = [{"id": "tuning", "question": "Is this safe?"}]
        retired = {"schema": 1, "holdouts": [{"sha256": "a" * 64, "cases": [
            {"id": "retired", "question_sha256": question_hash("How much is enough?")}
        ]}]}
        base = {"id": "fresh", "question": "Can I wait here?", "holdout_eligible": True}
        check_holdout_reuse(tuning, [base], retired)
        for update in (
            {"id": "tuning"}, {"id": "retired"},
            {"question": "IS this   safe!"}, {"question": "How much, is enough"},
        ):
            with self.subTest(update=update), self.assertRaisesRegex(ValueError, "previously used"):
                check_holdout_reuse(tuning, [base | update], retired)

    def test_authority_inversions_require_both_strict_comparisons(self):
        current = {"edition_year": 2021, "authority_class": 1}
        newer = {"edition_year": 2026, "authority_class": 2}
        row = {"expected": {"sources": [current]}, "must_not_rank_above": [
            newer, newer | {"authority_class": 1}, newer | {"edition_year": 2021},
        ]}
        self.assertEqual(authority_inversions(row), [(current, newer)])

    def test_bm25_can_choose_a_lexically_closer_older_source(self):
        result = scores("warm salt solution", ["administer oral fluids", "offer warm salt solution"])
        self.assertGreater(result[1], result[0])


    def test_edition_baseline_distinguishes_later_sources_and_ties(self):
        row = {"expected": {"sources": [{"edition_year": 2021}]},
               "must_not_rank_above": [{"edition_year": 2026}]}
        self.assertEqual(list(evaluate_year([row])), [(False, True)])
        row["expected"]["sources"][0]["edition_year"] = 2026
        self.assertEqual(list(evaluate_year([row])), [(False, False)])


if __name__ == "__main__":
    unittest.main()
