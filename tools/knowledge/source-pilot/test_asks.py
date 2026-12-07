"""Checks for the asks writer's code checks (asks.py) and the paraphrase checks (paraphrase.py), task asks-1.

Run: python -I tools/knowledge/source-pilot/test_asks.py

Hand-made cards and model output only: no model, no Gemini call, no snapshot, and nothing here reads a question set.
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import asks  # noqa: E402
import paraphrase as pp  # noqa: E402

SHA = "1" * 64


def card(path, *rows, document="Hypothermia (CDC)"):
    return {"id": " > ".join(path), "sha256": SHA, "path": list(path), "document": document,
            "rows": [{"text": r} for r in rows]}


CARDS = [card(["Hypothermia", "Warning signs"], "Shivering, exhaustion, confusion. Take the temperature: below 95 "
                                                "degrees is an emergency."),
         card(["Frostbite", "Warning signs"], "Numbness, white or grayish-yellow skin."),
         card(["Snake bites", "What to do"], "Keep still. Call 911.")]


class AskChecks(unittest.TestCase):
    def record(self, raw, which=0):
        return asks.checked(CARDS[which], raw, asks.subjects(CARDS))

    def reasons(self, raw, which=0):
        return [r["why"] for r in self.record(raw, which)["rejected"]]

    def test_a_good_ask_is_kept_with_the_terms_it_adds(self):
        record = self.record("How do I know if someone is getting too cold?")
        self.assertEqual([a["text"] for a in record["asks"]], ["How do I know if someone is getting too cold?"])
        self.assertEqual(record["asks"][0]["newTerms"], ["know", "someon", "get", "too", "cold"])
        self.assertEqual(record["rejected"], [])

    def test_it_must_be_a_question(self):
        self.assertEqual(self.reasons("Signs of hypothermia."), ["not a question"])
        self.assertEqual(self.reasons("95 degrees too low?"), ["not a question"])           # starts with a number
        self.assertEqual(self.reasons("Is it?"), ["not a question"])                        # no content term

    def test_at_most_fifteen_words(self):
        long = "Is it bad if my friend keeps shivering and seems confused after a long cold wet day outside?"
        self.assertGreater(len(long.split()), asks.MAX_WORDS)
        self.assertEqual(self.reasons(long), ["over 15 words"])

    def test_no_number_the_card_lacks(self):
        self.assertEqual(self.reasons("Is below 95 degrees an emergency?"), [])
        self.assertEqual(self.reasons("Is 93 degrees too cold?"), ["number not in the card: 93"])
        self.assertEqual(self.reasons("Can two hours of shivering hurt you?"), ["number not in the card: two"])

    def test_no_other_cards_subject(self):
        self.assertEqual(self.reasons("Is my numb skin frostbite?"), ["names another card's subject: frostbit"])
        self.assertEqual(self.reasons("What to do for a snake bite when cold?"), ["names another card's subject: "
                                                                                  "snak"])
        self.assertEqual(self.reasons("What are warning signs of being too cold?"), [])   # shared heading words held

    def test_bullets_and_numbering_are_stripped_repeats_dropped_and_at_most_eight_read(self):
        raw = "1. Why am I shivering?\n- why am i shivering?\n\n" + "\n".join(f"Q{n}: Am I confused {n}?"
                                                                             for n in range(10))
        record = self.record(raw)
        self.assertEqual(record["asks"][0]["text"], "Why am I shivering?")
        self.assertEqual(record["rejected"][0]["why"], "repeat")
        self.assertEqual(len(record["asks"]) + len(record["rejected"]), asks.MAX_ASKS)

    def test_check_writes_only_output_made_for_the_current_card_and_prompt(self):
        with tempfile.TemporaryDirectory() as folder:
            raw, out = Path(folder) / "raw.jsonl", Path(folder) / "asks.jsonl"
            lines = [{"card": CARDS[0]["id"], "cardSha256": asks.card_input(CARDS[0])[1],
                      "promptSha256": asks.PROMPT_SHA256, "model": "m", "raw": "Why am I shivering?"},
                     {"card": CARDS[1]["id"], "cardSha256": "0" * 64, "promptSha256": asks.PROMPT_SHA256,
                      "model": "m", "raw": "Is my skin numb?"}]
            raw.write_text("".join(json.dumps(r) + "\n" for r in lines), encoding="utf-8")
            counts = asks.check(CARDS, raw, out)
            self.assertEqual((counts["written"], counts["stale"], counts["kept"]), (1, 1, 1))
            records = asks.load_asks(out)
            self.assertEqual(list(records), [CARDS[0]["id"]])
            self.assertEqual((records[CARDS[0]["id"]]["model"], records[CARDS[0]["id"]]["promptSha256"]),
                             ("m", asks.PROMPT_SHA256))
            pin = asks.pin(out)
            self.assertEqual((pin["cards"], pin["asks"], pin["models"]), (1, 1, ["m"]))

    def test_the_model_sees_only_the_title_path_and_text(self):
        shown, _ = asks.card_input(CARDS[0])
        self.assertEqual(set(shown), {"page", "path", "text"})
        prompt = asks.prompt(CARDS[0])
        self.assertTrue(prompt.startswith(asks.INSTRUCTIONS))
        self.assertIn("Hypothermia > Warning signs", prompt)


class ParaphraseChecks(unittest.TestCase):
    def test_a_paraphrase_is_a_question_and_not_the_source(self):
        source = "Should I suck out the venom?"
        self.assertIsNone(pp.check_paraphrase("Is sucking the poison out a good idea?", source))
        self.assertEqual(pp.check_paraphrase("Suck out the venom.", source), "not a question")
        self.assertEqual(pp.check_paraphrase("should i suck out the venom ?", source), "same as the source")
        self.assertEqual(pp.check_paraphrase("Is sucking the poison out a good idea?", source,
                                             ["is sucking the poison out a good idea"]), "repeat")

    def test_the_reply_is_parsed_from_json_with_or_without_a_fence(self):
        reply = '```json\n{"q1": ["A?", "B?", "C?"], "q2": "not a list"}\n```'
        self.assertEqual(pp.parse_reply(reply, 2), {1: ["A?", "B?"]})
        with self.assertRaises(pp.GeminiError):
            pp.parse_reply("no json here", 1)

    def test_a_paraphrase_item_keeps_the_source_label_and_unit_but_is_never_masked(self):
        item = {"qid": "faq-1", "question": "Should I suck out the venom?", "kind": "faq", "family": "faq",
                "group": "answer: x", "answer": [{"id": "a", "sha256": SHA, "path": ["Snake", "Venom?"]}],
                "topics": ["Snakes"], "evidence": {"headingPath": ["Snake", "Venom?"]}, "set": "tuning"}
        out = pp.paraphrase_item(item, "Can I suck the poison out?", 2)
        self.assertEqual((out["qid"], out["group"], out["answer"]), ("faq-1-p2", "answer: x", item["answer"]))
        self.assertEqual((out["paraphrase"]["of"], out["paraphrase"]["by"]), ("faq-1", pp.MODEL))
        self.assertNotIn("headingPath", out["evidence"])

    def test_the_brief_holds_only_the_questions(self):
        text = pp.brief(["Should I suck out the venom?"])
        self.assertTrue(text.startswith(pp.INSTRUCTIONS))
        self.assertTrue(text.endswith("q1: Should I suck out the venom?"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
