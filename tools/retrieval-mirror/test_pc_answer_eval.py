"""Test checked-answer path boundaries and the local request settings."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from pc_answer_check import CheckFailure
from pc_answer_eval import body_digest, compare, two_paths, write_checkpoint
from pc_answer_llama import LlamaRequestError, LlamaServer, MODEL_FILENAME
from pc_answer_prompts import ANSWER_SYSTEM, JUDGE_SYSTEM, NO_ANSWER, QUERY_PLAN_SYSTEM, parse_query_plan


QUESTION = "what is a compass"
PLAN = json.dumps({"standalone_question": QUESTION, "keyword_query": "compass direction"})
RESPONDS = '{"verdict":"responds"}'
BODY = "A compass indicates direction."
RESTATED = SimpleNamespace(index=1, label="Compass", plain_text=BODY)
RAW = SimpleNamespace(index=1, label="Navigation", plain_text=BODY)


class TextModel:
    def __init__(self, drafts=(), structured=()):
        self.drafts = iter(drafts)
        self.structured = iter(structured)
        self.calls = []

    def generate(self, system, prompt, limit):
        self.calls.append((system, prompt, limit))
        response = next(self.drafts)
        if isinstance(response, Exception):
            raise response
        return response

    def generate_json(self, system, prompt, schema, limit):
        self.calls.append((system, prompt, limit))
        response = next(self.structured)
        if isinstance(response, Exception):
            raise response
        return response


class GateTests(unittest.TestCase):
    def setUp(self):
        self.searches = []

    def search(self, wording, restated):
        self.searches.append((wording, restated))
        return [RESTATED if restated else RAW]

    def test_both_paths_show_the_restated_draft_and_sources(self):
        model = TextModel(["A compass indicates direction. [1]", "A compass helps with direction."],
                          [PLAN, RESPONDS, RESPONDS])
        stages = []
        result = two_paths(model, QUESTION, self.search, stages.append)
        self.assertEqual(result.stage, "both")
        self.assertTrue(result.is_answer)
        self.assertEqual(result.shown, "A compass indicates direction. [1]")
        self.assertEqual(result.passages, (RESTATED,))
        self.assertEqual(self.searches, [("compass direction", True), (QUESTION, False)])
        self.assertEqual([system for system, _, _ in model.calls],
                         [QUERY_PLAN_SYSTEM, ANSWER_SYSTEM, JUDGE_SYSTEM, ANSWER_SYSTEM, JUDGE_SYSTEM])
        self.assertEqual([limit for _, _, limit in model.calls], [260, 384, 24, 384, 24])
        self.assertTrue(all(QUESTION in prompt for _, prompt, _ in model.calls))
        self.assertNotIn("[1]", model.calls[2][1])
        self.assertEqual(len(stages), 4)

    def test_invalid_and_failed_plans_stop_before_search(self):
        for response in ("{}", RuntimeError("model failure")):
            with self.subTest(response=response):
                result = two_paths(TextModel(structured=[response]), QUESTION, self.search)
                self.assertEqual((result.stage, result.failed, result.shown),
                                 ("plan", CheckFailure.REFUSAL, NO_ANSWER))
        self.assertEqual(self.searches, [])

    def test_restated_empty_search_stops_before_answer(self):
        result = two_paths(TextModel(structured=[PLAN]), QUESTION, lambda *_: [])
        self.assertEqual((result.stage, result.failed, result.passages),
                         ("restated-search", CheckFailure.REFUSAL, ()))

    def test_restated_number_failure_stops_before_judge_and_raw(self):
        model = TextModel(["A compass has 17 markings."], [PLAN])
        result = two_paths(model, QUESTION, self.search)
        self.assertEqual((result.stage, result.failed, result.missing),
                         ("restated", CheckFailure.NUMBER, ("17",)))
        self.assertEqual(self.searches, [("compass direction", True)])
        self.assertEqual(len(model.calls), 2)

    def test_valid_plan_can_be_supplied_and_failed_judge_closes_gate(self):
        for response in ('{"verdict":"off_target"}', RuntimeError("judge error")):
            with self.subTest(response=response):
                model = TextModel([BODY], [response])
                result = two_paths(model, QUESTION, self.search, known_plan=parse_query_plan(PLAN))
                self.assertEqual((result.stage, result.failed, result.shown),
                                 ("restated", CheckFailure.OFF_TARGET, NO_ANSWER))
                self.assertEqual(model.calls[0][0], ANSWER_SYSTEM)

    def test_raw_empty_preserves_restated_evidence(self):
        model = TextModel([BODY], [PLAN, RESPONDS])
        result = two_paths(model, QUESTION, lambda _, restated: [RESTATED] if restated else [])
        self.assertEqual((result.stage, result.failed, result.passages),
                         ("raw-search", CheckFailure.REFUSAL, (RESTATED,)))

    def test_raw_failed_judge_cannot_show_restated_draft(self):
        model = TextModel([BODY, BODY], [PLAN, RESPONDS, "unclear"])
        result = two_paths(model, QUESTION, self.search)
        self.assertEqual((result.stage, result.failed, result.passages, result.shown),
                         ("raw", CheckFailure.OFF_TARGET, (RESTATED,), NO_ANSWER))

    def test_write_error_is_not_an_answer(self):
        model = TextModel([RuntimeError("scripted write error")], [PLAN])
        with self.assertRaisesRegex(RuntimeError, "scripted write error"):
            two_paths(model, QUESTION, self.search)


class RecordingServer(LlamaServer):
    def __init__(self):
        super().__init__(8098)
        self.requests = []
        self.context_tokens = 2048
        self.reply = {"content": "valid visible content"}

    def request(self, path, payload=None):
        self.requests.append((path, payload))
        if path == "/props":
            return {"model_path": f"C:/models/{MODEL_FILENAME}",
                    "default_generation_settings": {"n_ctx": self.context_tokens}}
        if path == "/v1/models":
            return {"data": [{"id": "e2b-check"}]}
        return {"choices": [{"message": self.reply}]}


class TransportTests(unittest.TestCase):
    def test_structured_and_unstructured_sampling(self):
        server = RecordingServer()
        self.assertEqual(server.verify()["model_id"], "e2b-check")
        self.assertEqual(server.generate("system", "question", 384), "valid visible content")
        server.generate_json("system", "question", '{"type":"object"}', 24)
        text, structured = (request for _, request in server.requests[-2:])
        self.assertEqual((text["temperature"], text["top_k"], text["top_p"], text["max_tokens"]),
                         (0.2, 20, 0.9, 384))
        self.assertEqual((structured["temperature"], structured["top_k"], structured["top_p"], structured["max_tokens"]),
                         (0.0, 1, 1.0, 24))
        self.assertNotIn("response_format", text)
        self.assertEqual(structured["response_format"]["json_schema"]["schema"], {"type": "object"})
        self.assertFalse(text["cache_prompt"])

    def test_rejects_mismatched_context(self):
        server = RecordingServer()
        server.context_tokens = 4096
        with self.assertRaisesRegex(LlamaRequestError, "2048"):
            server.verify()

    def test_no_hidden_reasoning_used_as_answer(self):
        server = RecordingServer()
        server.reply = {"content": "", "reasoning_content": "not visible"}
        with self.assertRaisesRegex(LlamaRequestError, "no visible text"):
            server.generate("system", "question", 384)


class ComparisonTests(unittest.TestCase):
    def test_comparison_lists_exact_stage_and_reason_disagreements(self):
        phone = [
            {"id": "a", "stage": "both", "failed": "None", "exact_no_answer": False},
            {"id": "b", "stage": "raw", "failed": "PAIR", "exact_no_answer": True},
            {"id": "c", "stage": "both", "failed": None, "exact_no_answer": False},
        ]
        pc = [
            {"id": "a", "stage": "both", "failed": None, "exact_no_answer": False},
            {"id": "b", "stage": "restated", "failed": "NUMBER", "exact_no_answer": True},
        ]
        result = compare({"results": pc}, phone)
        self.assertEqual(result["cohort"], 3)
        self.assertEqual(result["agreement"], {"compared": 2, "shown": 2, "stage": 1,
                                                "reason": 1, "terminal_tuple": 1})
        self.assertEqual(result["disagreements"][0]["earliest_observed_divergence"], "restated")

    def test_disagreement_identifies_saved_citation_absent_from_pc(self):
        phone = [{"id": "a", "stage": "both", "failed": None, "exact_no_answer": False}]
        pc = [{"id": "a", "stage": "restated", "failed": "SUBJECT", "exact_no_answer": True,
               "searches": [{"path": "restated", "passages": [
                   {"index": 3, "normalized_body_sha256": body_digest("same text")},
               ]}]}]
        citations = {"a": [{"index": 2, "text": "Same  text"}, {"index": 4, "text": "absent"}]}
        delta = compare({"results": pc}, phone, citations)["disagreements"][0]
        self.assertEqual(delta["restated_evidence"], {
            "matched_saved_citations": [2], "matched_same_index": [], "absent_saved_citations": [4],
        })

    def test_checkpoint_replaces_existing_payload(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            write_checkpoint(path, {"results": []})
            write_checkpoint(path, {"results": [{"id": "new"}]})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"results": [{"id": "new"}]})
            self.assertEqual(list(Path(directory).iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
