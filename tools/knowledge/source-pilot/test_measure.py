"""Checks for the candidate-list measures (measure.py, task source-questions-1).

Run: python -I tools/knowledge/source-pilot/test_measure.py
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure as m  # noqa: E402

A = {"id": "a", "sha256": "1" * 64, "path": ["Heat illness", "Heat stroke"]}
B = {"id": "a", "sha256": "1" * 64, "path": ["Heat illness", "Heat stroke", "First aid"]}
C = {"id": "c", "sha256": "2" * 64, "path": ["Snake bites"]}


def positive(qid, question, answer, alternatives=None):
    item = {"qid": qid, "kind": "heading", "question": question, "answer": answer}
    if alternatives:
        item["alternatives"] = alternatives
    return item


def negative(qid, question):
    return {"qid": qid, "kind": "neg-topic", "question": question}


def fixed(table):
    """A matcher from a table of question -> ranked labels."""
    return lambda question: [m.section_id(s) for s in table.get(question, [])]


class Recall(unittest.TestCase):
    def test_hit_when_the_answer_section_is_in_the_first_k(self):
        matcher = fixed({"q1": [C, A], "q2": [C, C, C, A]})
        result = m.menu_recall([positive("1", "q1", [A]), positive("2", "q2", [A])], matcher, k=3)
        self.assertEqual([r["hit"] for r in result["items"]], [True, False])
        self.assertEqual((result["hits"], result["n"]), (1, 2))

    def test_a_spanning_answer_needs_every_section(self):
        item = positive("1", "q", [A, B])
        self.assertFalse(m.menu_recall([item], fixed({"q": [A, C]}))["items"][0]["hit"])
        self.assertTrue(m.menu_recall([item], fixed({"q": [B, C, A]}))["items"][0]["hit"])

    def test_an_alternative_page_answer_counts(self):
        item = positive("1", "q", [A], alternatives=[[C]])
        self.assertTrue(m.menu_recall([item], fixed({"q": [C]}))["items"][0]["hit"])

    def test_candidates_from_json_lists_compare_equal(self):
        item = positive("1", "q", [A])
        matcher = lambda q: [[A["id"], A["sha256"], list(A["path"])]]
        self.assertTrue(m.menu_recall([item], matcher)["items"][0]["hit"])


class FalseMatch(unittest.TestCase):
    def test_any_candidate_is_a_false_match(self):
        matcher = fixed({"n1": [C], "n2": []})
        result = m.false_match([negative("1", "n1"), negative("2", "n2")], matcher, k=5)
        self.assertEqual([r["falseMatch"] for r in result["items"]], [True, False])
        self.assertEqual(result["falseMatches"], 1)

    def test_k_zero_lists_nothing(self):
        self.assertEqual(m.false_match([negative("1", "n1")], fixed({"n1": [C]}), k=0)["falseMatches"], 0)


class Bounds(unittest.TestCase):
    def test_zero_of_299_bounds_the_rate_at_one_percent(self):
        self.assertLess(m.upper_bound(0, 299), 0.01)
        self.assertGreater(m.upper_bound(0, 298), 0.00995)
        self.assertAlmostEqual(m.upper_bound(0, 299), 1 - 0.05 ** (1 / 299), places=9)

    def test_lower_bound_mirrors_the_upper(self):
        self.assertAlmostEqual(m.lower_bound(10, 10), 0.05 ** (1 / 10), places=9)
        self.assertEqual(m.upper_bound(5, 5), 1.0)
        self.assertLess(m.lower_bound(7, 10), 0.7)


class Baseline(unittest.TestCase):
    SECTIONS = [dict(A, title="Heat-related Illnesses"), dict(B, title="Heat-related Illnesses"),
                dict(C, title="Venomous Snakes")]

    def test_words_drop_stopwords_and_plural_s(self):
        self.assertEqual(m.words("What are the signs of snake bites?"), {"sign", "snake", "bite"})

    def test_overlap_ranks_by_shared_words_and_lists_nothing_without_one(self):
        matcher = m.OverlapMatcher(self.SECTIONS)
        self.assertEqual(matcher("first aid for heat stroke")[0], m.section_id(B))
        self.assertEqual(matcher("what about a toothache?"), [])
        self.assertEqual(m.OverlapMatcher(self.SECTIONS, min_overlap=3)("snake bite"), [])

    def test_evaluate_splits_positives_and_negatives(self):
        items = [positive("1", "heat stroke first aid", [B]), negative("2", "toothache"),
                 negative("3", "snakes")]
        result = m.evaluate(items, m.OverlapMatcher(self.SECTIONS), 5)
        self.assertEqual((result["recall"]["hits"], result["falseMatch"]["falseMatches"]), (1, 1))
        self.assertEqual(result["byKind"]["neg-topic"], {"n": 2, "falseMatches": 1})


class Holdout(unittest.TestCase):
    def test_a_sealed_file_is_refused_unless_opened_on_purpose(self):
        with tempfile.TemporaryDirectory() as folder:
            sealed = Path(folder) / ".sealed" / "holdout.jsonl"
            sealed.parent.mkdir()
            sealed.write_text(json.dumps(negative("1", "n")) + "\n", encoding="utf-8")
            with self.assertRaises(PermissionError):
                m.load(sealed)
            self.assertEqual(len(m.load(sealed, open_holdout=True)), 1)
            self.assertEqual(m.main(["--set", str(sealed)]), 2)

    def test_stale_labels_are_found(self):
        items = [positive("1", "q", [A, C])]
        self.assertEqual(m.stale_labels(items, [A]), [m.section_id(C)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
