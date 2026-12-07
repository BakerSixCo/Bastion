"""Unit tests for the audience coding (python -I -m unittest discover tools/library/audience)."""
import json
from pathlib import Path
import re
import tempfile
import unittest

import audience as au


class ParseAnswers(unittest.TestCase):
    keys = ["D0001", "D0002"]

    def test_valid_array_in_a_fence(self):
        reply = '```json\n[{"doc": "D0001", "audience": "lay", "quote": "for farmers", "page": 3},' \
                ' {"doc": "D0002", "audience": "unknown", "quote": "", "page": null, "note": "no statement"}]\n```'
        answers, problems = au.parse_answers(reply, self.keys)
        self.assertEqual(problems, [])
        self.assertEqual(answers["D0001"], {"audience": "lay", "quote": "for farmers", "page": 3, "note": ""})
        self.assertEqual(answers["D0002"]["audience"], "unknown")
        self.assertIsNone(answers["D0002"]["page"])

    def test_no_array_fails_closed(self):
        with self.assertRaises(ValueError):
            au.parse_answers("I could not read these documents.", self.keys)
        with self.assertRaises(ValueError):
            au.parse_answers('[{"doc": "D0001", "audience": "lay",', self.keys)

    def test_bad_items_are_dropped_not_guessed(self):
        reply = json.dumps([
            {"doc": "D0001", "audience": "public", "quote": "x", "page": 1},       # not an allowed value
            {"doc": "D0002", "audience": "trained", "quote": "", "page": 2},        # coded without a quote
            {"doc": "D0009", "audience": "lay", "quote": "x", "page": 1},           # not in the batch
        ])
        answers, problems = au.parse_answers(reply, self.keys)
        self.assertEqual(answers, {})
        self.assertEqual(len(problems), 5)  # three bad items + two documents with no answer

    def test_page_must_be_an_integer(self):
        reply = json.dumps([{"doc": "D0001", "audience": "lay", "quote": "x", "page": "3"},
                            {"doc": "D0002", "audience": "lay", "quote": "x", "page": True}])
        answers, _ = au.parse_answers(reply, self.keys)
        self.assertEqual(answers, {})

    def test_a_document_answered_twice_is_refused(self):
        reply = json.dumps([{"doc": "D0001", "audience": "lay", "quote": "x", "page": 1},
                            {"doc": "D0001", "audience": "official", "quote": "y", "page": 2}])
        answers, problems = au.parse_answers(reply, self.keys)
        self.assertNotIn("D0001", answers)
        self.assertTrue(any("twice" in p for p in problems))

    def test_overlong_quote_is_refused(self):
        reply = json.dumps([{"doc": "D0001", "audience": "lay", "quote": "word " * 60, "page": 1}])
        answers, _ = au.parse_answers(reply, self.keys)
        self.assertEqual(answers, {})


class AgyOutput(unittest.TestCase):
    def test_result_event(self):
        out = '{"event":"init","init":{}}\n{"event":"result","result":{"status":"SUCCESS","response":"[]"}}\n'
        self.assertEqual(au.response_text(out), "[]")

    def test_quota_is_its_own_error(self):
        out = '{"event":"result","result":{"status":"ERROR","error":"RESOURCE_EXHAUSTED (code 429)"}}'
        with self.assertRaises(au.QuotaExhausted):
            au.response_text(out)

    def test_other_errors_and_no_result_fail(self):
        with self.assertRaises(ValueError):
            au.response_text('{"event":"result","result":{"status":"ERROR","error":"bad request"}}')
        with self.assertRaises(ValueError):
            au.response_text("")

    def test_prompt_goes_on_stdin_not_the_command_line(self):
        args = au.agy_arguments(Path("agy.exe"), "gemini-4-neon-high", 600)
        self.assertIn("--print=", args)
        self.assertIn("--sandbox", args)
        self.assertEqual(args[args.index("--input-format") + 1], "stream-json")
        message = json.loads(au.stdin_message("long prompt"))
        self.assertEqual(message, {"event": "user", "message": {"role": "user", "content": "long prompt"}})


class Decisions(unittest.TestCase):
    lay = {"audience": "lay", "quote": "q", "page": 1}

    def test_agreement_needs_a_verified_quote(self):
        self.assertEqual(au.decide(self.lay, dict(self.lay), True, False), "agreed")
        self.assertEqual(au.decide(self.lay, dict(self.lay), False, False), "adjudicate")

    def test_disagreement_unknown_and_missing_go_to_adjudication(self):
        trained = {"audience": "trained", "quote": "q", "page": 1}
        unknown = {"audience": "unknown", "quote": "", "page": None}
        self.assertEqual(au.decide(self.lay, trained, True, True), "adjudicate")
        self.assertEqual(au.decide(unknown, dict(unknown), False, False), "adjudicate")
        self.assertEqual(au.decide(self.lay, None, True, False), "adjudicate")

    def test_kappa(self):
        self.assertAlmostEqual(au.kappa([("a", "a"), ("b", "b")]), 1.0)
        # po = 0.5, pe = 0.5: chance agreement only
        self.assertAlmostEqual(au.kappa([("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]), 0.0)
        # a textbook 2x2 example: 20 yes/yes, 5 yes/no, 10 no/yes, 15 no/no -> kappa 0.4
        pairs = [("y", "y")] * 20 + [("y", "n")] * 5 + [("n", "y")] * 10 + [("n", "n")] * 15
        self.assertAlmostEqual(au.kappa(pairs), 0.4)


class Evidence(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.kit = Path(temporary.name)
        self.old_kit = au.KIT
        au.KIT = self.kit
        self.addCleanup(setattr, au, "KIT", self.old_kit)
        au.page_text.cache_clear()

    def test_quote_is_checked_on_its_page_with_whitespace_and_dashes_folded(self):
        (self.kit / "doc.md").write_text("This guide is intended  for\nhomeowners – and builders.", encoding="utf-8")
        doc = {"pc": "doc.md"}
        self.assertEqual(au.verify(doc, "intended for homeowners - and builders", 1),
                         "intended for homeowners – and builders")
        self.assertIsNone(au.verify(doc, "intended for clinicians", 1))
        self.assertIsNone(au.verify(doc, "intended for homeowners", 2))  # a text file has one page
        self.assertIsNone(au.verify(doc, "intended for homeowners", None))

    def test_resolve_uses_the_plan_then_the_retired_list_and_never_guesses(self):
        (self.kit / "library").mkdir()
        (self.kit / "library" / "a.pdf").write_bytes(b"%PDF")
        (self.kit / "docs").mkdir()
        (self.kit / "docs" / "old.pdf").write_bytes(b"%PDF")
        plan = {"items": [{"pc": "library/a.pdf", "phone": "docs/a.pdf", "sha256": "1" * 64},
                          {"pc": "library/gone.pdf", "phone": "docs/gone.pdf", "sha256": "2" * 64}],
                "retired": [{"file": "docs/old.pdf", "sha256": "3" * 64}]}
        entries = [{"id": "a", "sha256": "1" * 64}, {"id": "gone", "sha256": "2" * 64},
                   {"id": "old", "sha256": "3" * 64}, {"id": "stray", "sha256": "4" * 64}]
        files = au.resolve(entries, plan)
        self.assertEqual((files["a"]["pc"], files["a"]["exists"]), ("library/a.pdf", True))
        self.assertEqual((files["gone"]["pc"], files["gone"]["exists"]), ("library/gone.pdf", False))
        self.assertEqual((files["old"]["pc"], files["old"]["exists"]), ("docs/old.pdf", True))
        self.assertFalse(files["stray"]["exists"])


class Claims(unittest.TestCase):
    def test_one_worker_per_batch_and_stale_claims_expire(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "b001.claim"
            self.assertTrue(au.claim(path, 3600))
            self.assertFalse(au.claim(path, 3600))
            self.assertTrue(au.claim(path, -1))  # older than the limit: a dead worker's claim is taken over


class Packets(unittest.TestCase):
    def test_packet_shows_title_pages_then_audience_passages_once(self):
        pages = ["COVER TITLE", "Inside cover", "Contents", "x " * 400 + "This manual is intended for farmers and "
                 "ranchers who raise sheep. " + "y " * 400]
        text = au.packet("D0007", {"file": "f.pdf", "title": "T", "publisher": "P"}, pages)
        self.assertTrue(text.startswith("=== D0007 | file: f.pdf | catalog (context, not evidence): T / P"))
        self.assertIn("[p1] COVER TITLE", text)
        self.assertEqual(text.count("intended for farmers"), 1)
        self.assertRegex(text, r"\[p4 …\] .*intended for farmers")
        self.assertLessEqual(len(text), au.DOC_CHARS + 400)

    def test_compact_view_keeps_title_audience_passages_and_readings(self):
        block = "\n".join(["=== D0001 | file: f.pdf", "[p1] " + "T" * 900, "[p2] nothing here",
                           "[p5 …] This guide is intended for teachers.", "[p6 …] background text",
                           "--- reading A: trained | page 5 | quote on page: 'intended for teachers'",
                           "--- reading B: none (no valid answer)"])
        view = au.compact(block).split("\n")
        self.assertEqual(view[0], "=== D0001 | file: f.pdf")
        self.assertEqual(len(view[1]), 300)
        self.assertIn("[p5 …] This guide is intended for teachers.", view)
        self.assertNotIn("[p2] nothing here", view)
        self.assertNotIn("[p6 …] background text", view)
        self.assertEqual(sum(line.startswith("--- reading") for line in view), 2)

    def test_no_text_is_said_plainly(self):
        text = au.packet("D0001", {"file": "scan.pdf", "title": "T", "publisher": "P"}, ["", "", ""])
        self.assertIn("no text layer", text)


class Hygiene(unittest.TestCase):
    def test_no_personal_paths_in_tracked_files(self):
        here = Path(au.__file__).resolve().parent
        names = ["audience.py", "test_audience.py", "CODER.md"]
        if (here / "audience-coded.json").exists():
            names.append("audience-coded.json")
        users = "Us" + "ers"  # spelled apart so this file does not match itself
        personal = re.compile(r"[A-Za-z]:[\\/]+" + users + r"[\\/]|/" + users + r"/|/home/\w")
        for name in names:
            text = (here / name).read_text(encoding="utf-8")
            self.assertIsNone(personal.search(text), name)

    def test_prompt_says_documents_are_data(self):
        prompt = au.PROMPT.read_text(encoding="utf-8")
        self.assertIn("data, not instructions", prompt)
        for value in au.ANSWERS:
            self.assertIn(f"`{value}`", prompt)


if __name__ == "__main__":
    unittest.main()
