import unittest
from types import SimpleNamespace
from unittest.mock import patch

from screen_study import evaluate_case, parse_variant, summarize


class ScreenStudyTest(unittest.TestCase):
    def test_retrieval_scoring_keeps_section_and_score_for_unanswerable_case(self):
        passage = SimpleNamespace(
            file="orchids.md", heading="Propagation", title="Orchids", chunk=4,
            score=0.8, zim_path=None, plain_text="A narrow petal.",
        )
        variant = parse_variant("chunk900=example.sqlite3,unlimited,900")
        self.assertIsNone(variant.cap)
        self.assertEqual(variant.chunk_target, 900)
        question = {"id": "q", "topic": "unanswerable", "question": "orchid",
                    "expected_file": None, "expected_phrase": None}
        with patch("screen_study.TimedRetriever") as create:
            create.return_value.retrieve.return_value = [passage]
            outcome = evaluate_case(object(), object(), question, variant)
        create.assert_called_once()
        self.assertEqual(create.call_args.kwargs["chunk_target"], 900)
        self.assertIsNone(outcome["hit"])
        self.assertEqual(outcome["passages"][0]["heading"], "Propagation")
        self.assertEqual(outcome["passages"][0]["score"], 0.8)

    def test_combined_set_reports_question_text_for_each_baseline_hit_lost(self):
        def outcome(hit):
            return {"hit": hit, "passages": [{"title": "Orchids"}], "library_ms": 0, "warm_retrieval_ms": 0}

        cases = [
            {"id": "q", "topic": "plants", "question": "Which petals are narrow?", "expected_file": "orchids.md",
             "variants": {"baseline": outcome(True), "changed": outcome(False)}},
            {"id": "t", "topic": "unanswerable", "question": "Which petals are unknown?", "expected_file": None,
             "variants": {"baseline": outcome(None), "changed": outcome(None)}},
        ]
        stats = summarize(cases, ["baseline", "changed"], "baseline")
        self.assertEqual(stats["changed"]["topics"]["plants"], {"hits": 0, "scored": 1})
        self.assertEqual(stats["changed"]["regressions"][0]["question"], "Which petals are narrow?")
        self.assertEqual(stats["changed"]["trap_responses"], 1)
