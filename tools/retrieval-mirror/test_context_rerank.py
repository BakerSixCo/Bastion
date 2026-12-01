"""Contract tests for the context filter and its phone regressions."""
import unittest

from context_fixture import CASES, evaluate_case
from context_rerank import ContextRetriever, rank_passages
from ranking import SourceTier
from retrieve import Passage


def passage(title, *, file="medlineplus.zim", tier=SourceTier.OFFICIAL):
    return Passage(file, 0, 1, title, "Passage text", None, tier, zim_path=title)


class ContextFilterTest(unittest.TestCase):
    def setUp(self):
        self.medical = passage("How to make a splint")
        self.repair = passage("How to Use the Soldering Splint", file="ifixit_test.zim", tier=SourceTier.REFERENCE)
        self.forum = passage("Good splint", tier=SourceTier.FORUM)
        self.candidates = [self.repair, self.forum, self.medical]

    def test_fixture_requires_relevant_source_and_no_wrong_sense(self):
        self.assertEqual(evaluate_case(CASES[0], [self.medical]), (True, []))
        self.assertEqual(evaluate_case(CASES[0], [self.repair, self.medical]), (False, [self.repair]))
        self.assertFalse(evaluate_case(CASES[0], [])[0])

    def test_source_gate_is_question_aware_and_tier_filter_is_unconditional(self):
        answer = rank_passages(CASES[0].question, self.candidates, source_scope=True)
        self.assertEqual([p.title for p in answer], [self.medical.title])
        answer = rank_passages("which iPhone soldering splint", self.candidates, source_scope=True)
        self.assertEqual([p.title for p in answer], [self.repair.title, self.medical.title])

    def test_semantic_threshold_filters_and_orders_the_passage_list(self):
        class Scorer:
            def score(self, question, candidates):
                self.question = question
                return [-.25, .9]

        class Source:
            def retrieve(self, question, k, **kwargs):
                self.request = (question, k, kwargs)
                return [passage("Wrong sense"), passage("Right sense")]

        source = Source()
        scorer = Scorer()
        stages = ContextRetriever(source, scorer, threshold=0.0, source_scope=False)
        result = stages.retrieve("question", context="previous")
        self.assertEqual([(p.title, p.index) for p in result], [("Right sense", 1)])
        self.assertEqual(scorer.question, "previous\nquestion")
        self.assertEqual(source.request, ("question", 30, {"scope": "ask", "context": "previous", "wide": 30}))

    def test_threshold_requires_model(self):
        with self.assertRaises(ValueError):
            rank_passages("splint", self.candidates, threshold=0.1)


if __name__ == "__main__":
    unittest.main()


MINILM = __import__("pathlib").Path(__file__).resolve().parents[1] / "kit" / "pc-eval" / "models" / "ms-marco-MiniLM-L6-v2"


@unittest.skipUnless((MINILM / "onnx" / "model.onnx").is_file(), "needs the pinned MiniLM model in tools/kit/pc-eval")
class OpenVinoScorerTest(unittest.TestCase):
    """12-01: the OpenVINO path pads every input to 512 tokens, and the overlength check counted the padding, so the
    NPU job saved -inf for every question. A short question must score finite, the same as on the CPU."""

    def test_padded_path_scores_a_short_question(self):
        from context_models import OnnxScorer
        scorer = OnnxScorer(MINILM, "minilm", device="OV:CPU")
        scores = scorer.score("how do I stop severe bleeding", [passage("Bleeding: apply firm direct pressure")])
        self.assertEqual(len(scores), 1)
        self.assertTrue(-100 < scores[0] < 100, scores)
