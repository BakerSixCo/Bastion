from contextlib import closing
import unittest

from build_index import add_document, connect
from fallback_study import measure_case, safe_excerpt, summarize
from historic_study import BASELINE, describe_passages
from retrieve import Retriever
from zim_search import ZimLibrary


class FallbackStudyTest(unittest.TestCase):
    def test_replays_identical_unaffected_shortlist(self):
        with closing(connect()) as db:
            add_document(db, "current.md", "An orchid has unusual but narrow petals.")
            case = {"id": "q", "question": "orchid", "expected_file": "current.md", "expected_phrase": "narrow petals"}
            old_passages = Retriever(db).retrieve("orchid")
            old = {"topic": "plants", "score_kind": "file_phrase", "shortlist": ["current.md"],
                   "variants": {BASELINE: describe_passages(case, old_passages, set(), ())}}
            result = measure_case(Retriever(db), ZimLibrary(), case, old, {"archive.pdf"}, (), True)

        self.assertEqual(result["method"], "identical-nonhistoric-shortlist")
        self.assertTrue(result["baseline_hit"])
        self.assertTrue(result["fallback_hit"])
        self.assertEqual(result["selected"][0]["file"], "current.md")

    def test_reranks_historic_with_tier_and_counts_its_loss(self):
        with closing(connect()) as db:
            add_document(db, "archive.pdf", "An orchid has delicate pale leaves.")
            add_document(db, "current.md", "The orchid originates in a diverse region.")
            case = {"id": "q", "question": "orchid", "expected_file": "archive.pdf", "expected_phrase": "pale leaves"}
            original = Retriever(db)
            old = {"topic": "plants", "score_kind": "file_phrase",
                   "shortlist": [p.file for p in original.retrieve_library("orchid")],
                   "variants": {BASELINE: describe_passages(case, original.retrieve("orchid"), {"archive.pdf"}, ())}}
            policy = Retriever(db, historic_filenames={"archive.pdf"})
            result = measure_case(policy, ZimLibrary(), case, old, {"archive.pdf"}, (), True)

        self.assertEqual(result["method"], "reranked")
        self.assertTrue(result["baseline_hit"])
        self.assertFalse(result["fallback_hit"])
        self.assertEqual(summarize([result], {"archive.pdf"})["lost"], ["q"])

    def test_excerpt_is_a_short_literal_without_option_setting_instruction(self):
        text = "Push the red control and dial 42. This book is an overview of regional weather and forest conditions."
        excerpt = safe_excerpt(text, "regional weather")
        self.assertIsNotNone(excerpt)
        self.assertIn(excerpt, text)
        self.assertNotIn("42", excerpt)
        self.assertNotIn("Push", excerpt)
