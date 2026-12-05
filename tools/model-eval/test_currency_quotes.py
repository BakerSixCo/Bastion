"""Regression tests for currency evaluation controls."""

import unittest

from check_currency_quotes import banned_terms, normalize_quote, similar_prompts
from currency_bm25 import evaluate_year, scores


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
