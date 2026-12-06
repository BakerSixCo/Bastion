import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_gemini_checklist as gemini


CARD = {"kind": "protocol", "title": "T", "answer": ["a", "b", "c"], "warnings": ["w"], "quotes": [{"doc": "d", "text": "t"}]}


class GeminiChecklistTest(unittest.TestCase):
    def test_schema_fixes_the_checklist_shape(self):
        schema = gemini.schema_for(CARD)
        pairs, lines, unmapped = schema["prefixItems"]
        self.assertEqual((schema["minItems"], schema["maxItems"]), (3, 3))
        self.assertEqual((pairs["minItems"], pairs["maxItems"]), (2, 2))      # A1>A2, A2>A3
        self.assertEqual((lines["minItems"], lines["maxItems"]), (4, 4))      # A1-A3 and W1
        self.assertEqual(unmapped["items"]["type"], "string")

    def test_one_answer_line_has_no_pairs(self):
        pairs = gemini.schema_for({**CARD, "answer": ["only"], "warnings": []})["prefixItems"][0]
        self.assertEqual((pairs["minItems"], pairs["maxItems"]), (0, 0))

    def test_request_is_one_card_with_no_history_and_no_key(self):
        body = gemini.request_body("prompt", CARD)
        self.assertEqual(len(body["contents"]), 1)
        self.assertEqual(body["generationConfig"]["temperature"], 0)
        self.assertNotIn("key", json.dumps(body).lower())


if __name__ == "__main__":
    unittest.main()
