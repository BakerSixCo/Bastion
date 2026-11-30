import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import readability_gate as g6
import run


VERSION = "0123456789abcdef"
REFERENCES = {
    "cdc-ccindex": {"title": "CDC fixture reference", "sha256": "a" * 64},
    "ahrq-pemat": {"title": "PEMAT fixture reference", "sha256": "b" * 64},
}


def fixture():
    return {
        "id": "fixture",
        "kind": "protocol",
        "title": "Dial check",
        "status": "draft",
        "answer": ["Read the dial.", "Check 7 marks."],
        "warnings": ["Keep the cover in place."],
    }


def review(raw):
    return {
        "actionable": True,
        "card_sha256": run.tracked_digest(raw),
        "checks": {key: {"score": 1, "line": "A1", "reason": "Fixture criterion passed."}
                   for key in g6.ITEMS},
    }


class ReadabilityTest(unittest.TestCase):
    def score(self, card=None, checked=None, grade=lambda x: 3.0, refs=REFERENCES, version=VERSION):
        card = card or fixture()
        raw = json.dumps(card).encode("utf-8")
        return g6.score_card(raw, card, version, checked if checked is not None else review(raw),
                             refs, grade, "fixture textstat")

    def test_supported_checks_and_each_exact_body_line(self):
        receipt = self.score()
        self.assertTrue(receipt["pass"])
        self.assertEqual(set(receipt["lines"]), {"T", "A1", "A2", "W1"})
        self.assertEqual(receipt["rubric"]["CDC"], {"passed": 6, "applicable": 6})
        self.assertEqual(receipt["rubric"]["PEMAT"], {"passed": 7, "applicable": 7})
        self.assertRegex(receipt["gate_version"], r" sha256:[0-9a-f]{64}$")

    def test_grade_and_word_limits_reject_only_exact_problem_lines(self):
        card = fixture()
        card["answer"][0] = " ".join(["word"] * (g6.MAX_WORDS + 1))
        receipt = self.score(card, grade=lambda text: 8.01 if text == card["warnings"][0] else 8.0)
        self.assertFalse(receipt["pass"])
        self.assertEqual(receipt["reasons"], [
            "A1 has 36 words, above the 35-word line limit",
            "W1 reading grade 8.01 exceeds 8",
        ])

    def test_incomplete_stale_or_unscored_rubric_fails_closed(self):
        card = fixture()
        raw = json.dumps(card).encode("utf-8")
        old = review(raw + b"\n")
        self.assertIn("different card bytes", self.score(card, old)["reasons"][0])
        partial = review(raw)
        del partial["checks"]["start"]
        self.assertIn("incomplete", self.score(card, partial)["reasons"][0])
        invalid = review(raw)
        invalid["checks"]["start"]["score"] = None
        self.assertIn("score of 0 or 1", self.score(card, invalid)["reasons"][0])

    def test_reference_gate_and_bad_engine_or_card_fail_closed(self):
        receipt = self.score(refs={"cdc-ccindex": REFERENCES["cdc-ccindex"]})
        self.assertFalse(receipt["pass"])
        self.assertIn("Checklist reference is unavailable: ahrq-pemat", receipt["reasons"])
        self.assertFalse(self.score(grade=lambda _: float("nan"))["pass"])
        self.assertFalse(self.score({**fixture(), "answer": []})["pass"])
        self.assertFalse(self.score(version=None)["pass"])

    def test_rubric_reasons_are_bound_to_positions_and_fact_applicability(self):
        card = {**fixture(), "kind": "fact", "answer": ["The dial has marks."], "warnings": []}
        raw = json.dumps(card).encode("utf-8")
        checked = review(raw)
        checked["actionable"] = False
        for key in ("action_steps", "clear_numbers", "no_calculation"):
            checked["checks"][key]["score"] = None
        checked["checks"]["plain_language"] = {"score": 0, "line": "T", "reason": "Fixture term is unexplained."}
        result = self.score(card, checked)
        self.assertEqual(result["rubric"]["CDC"], {"passed": 2, "applicable": 3})
        self.assertTrue(result["reasons"][0].startswith("T "))
        checked["checks"]["plain_language"]["line"] = "A9"
        self.assertIn("needs a line", self.score(card, checked)["reasons"][0])

    def test_published_gate_reader_requires_exact_bytes(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as directory:
            path = Path(directory) / "g6.json"
            receipt = self.score()
            run.write_json(path, receipt)
            digest = receipt["card_sha256"]
            self.assertTrue(run.read_gate(path, VERSION, card_digest=digest)["pass"])
            self.assertEqual(run.read_gate(path, VERSION, card_digest="c" * 64)["state"], "stale")
            del receipt["card_sha256"]
            run.write_json(path, receipt)
            self.assertEqual(run.read_gate(path, VERSION, card_digest=digest)["state"], "stale")

    def test_reference_bytes_and_cli_output(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as directory:
            root = Path(directory)
            path = root / "fixture.json"
            raw = json.dumps(fixture()).encode("utf-8")
            path.write_bytes(raw)
            references = {}
            for name in REFERENCES:
                f = root / f"{name}.pdf"
                f.write_bytes(name.encode("ascii"))
                references[name] = {"file": f.name, "title": name, "sha256": run.tracked_digest(f.read_bytes())}
            index = root / "review.json"
            run.write_json(index, {"schema": 1, "references": references, "cards": {"fixture": review(raw)}})
            with mock.patch.object(g6, "read_textstat", return_value=(lambda _: 3.0, "test")), \
                 mock.patch.object(run, "find_versions", return_value=({"fixture": VERSION}, None)):
                self.assertEqual(g6.main(["--results", str(root / "results"), "--review", str(index), str(path)]), 0)
            receipt = run.json_object((root / "results/G6/fixture.json").read_bytes())
            self.assertTrue(receipt["pass"])
            self.assertEqual(path.read_bytes(), raw)
            self.assertNotIn("file", receipt["references"]["ahrq-pemat"])
            (root / "ahrq-pemat.pdf").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "digest changed"):
                g6.verified_references(references, root)
