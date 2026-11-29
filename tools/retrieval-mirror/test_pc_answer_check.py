"""Exercise the deterministic checks pinned by CheckedAnswerTest.kt."""

from dataclasses import dataclass
import unittest

from pc_answer_check import CheckFailure, NO_ANSWER, check, check_citations, is_refusal, numbers


@dataclass(frozen=True)
class Passage:
    index: int
    label: str
    plain_text: str


class CheckedAnswerTest(unittest.TestCase):
    def assert_failed(self, decision, failure, missing=None):
        self.assertEqual(decision.failed, failure)
        self.assertEqual(decision.shown, NO_ANSWER)
        self.assertFalse(decision.is_answer)
        if missing is not None:
            self.assertEqual(decision.missing, missing)

    def test_supported_answer_is_trimmed_but_otherwise_unchanged(self):
        passage = Passage(1, "Widget manual", "The widget has 2 adjustable knobs.")
        answer = "It has 2 adjustable knobs [1]."
        decision = check("how many adjustable knobs does the widget have", f"\u00a0{answer} \n", [passage])
        self.assertTrue(decision.is_answer)
        self.assertEqual(decision.shown, answer)
        self.assertIsNone(decision.failed)
        self.assertEqual(decision.missing, [])

    def test_refusal_uses_opening_and_fixed_no_answer(self):
        passage = Passage(1, "Widget manual", "This describes the widget.")
        for answer in ("", " \t ", NO_ANSWER, NO_ANSWER.upper(), "The sources do not provide an answer."):
            self.assert_failed(check("what is a widget", answer, [passage]), CheckFailure.REFUSAL)
        self.assert_failed(check("any subject", "An answer [1].", []), CheckFailure.REFUSAL)
        self.assertFalse(is_refusal("The widget is adjustable [1]. The sources do not specify its color."))
        self.assertTrue(is_refusal("The documents include examples, but do not specify a color."))

    def test_citation_selection_and_fallback(self):
        wrong = Passage(1, "Garmin eTrex reset", "This is how to reset the Garmin eTrex.")
        right = Passage(2, "Garmin inReach", "This is a guide to the Garmin inReach.")
        question = "how do I reset a Garmin inReach"
        self.assert_failed(check(question, "Read the manual [1].", [wrong, right]), CheckFailure.SUBJECT, ["inreach"])
        self.assertTrue(check(question, "Read the manual.", [wrong, right]).is_answer)
        self.assertTrue(check(question, "Read the manual [900].", [wrong, right]).is_answer)
        citations = check_citations("A [1, 02] [099] [0] [ 2 ] [1000] [2]", 2)
        self.assertEqual(citations.cited, {1, 2})
        self.assertEqual(citations.invalid, {0, 99})
        self.assertFalse(citations.is_no_answer)

    def test_filler_and_restatement(self):
        evidence = Passage(1, "Wound guide", "A limb wound and bleeding are discussed.")
        answer = "Refer to the guide [1]."
        self.assertTrue(check("how do I stop severe bleeding from a leg wound", answer, [evidence]).is_answer)
        slang = "buddy cut his arm bad blood squirting what do i do"
        self.assert_failed(check(slang, answer, [evidence]), CheckFailure.SUBJECT)
        self.assertTrue(check(slang, answer, [evidence], restated="How do I stop bleeding from an arm wound?").is_answer)

    def test_subject_synonyms_keep_other_requirements(self):
        evidence = [Passage(1, "Reference", "The text covers disinfecting water, bleach and streams.")]
        self.assertTrue(check("How do I purify creek water with Clorox?", "See source [1].", evidence).is_answer)
        self.assert_failed(check("How do I purify creek water with iodine?", "See source [1].", evidence),
                           CheckFailure.SUBJECT, ["iodine"])

    def test_numbers_canonicalize_and_keep_invented_order(self):
        self.assertEqual(numbers("1,000 ml; 02.0; 2.500; 000.000"), ["1000", "2", "2.5", "0"])
        self.assertEqual(numbers("1,000,000"), ["1000", "0"])
        passage = Passage(5, "Water", "A container holds 2.0 litres of water.")
        passages = [Passage(i, passage.label, passage.plain_text) for i in range(1, 6)]
        self.assertTrue(check("how much water", "The capacity is 2 litres [5].", passages).is_answer)
        self.assert_failed(check("how much water", "The capacity is 4.0 or 6, sometimes 4 [5].", passages),
                           CheckFailure.NUMBER, ["4", "6"])
        title_only = Passage(1, "Widget 7", "An adjustable widget.")
        self.assert_failed(check("what is a widget", "Model 7 [1].", [title_only]), CheckFailure.NUMBER, ["7"])

    def test_android_decimal_and_whitespace_classes(self):
        self.assertEqual(numbers("\u0661,\u0660\u0660\u0660 \uff10\uff12.\uff10"), ["1000", "2"])
        cited = check_citations("[\u0661,\u202f\uff12]", 2)
        self.assertEqual(cited.cited, {1, 2})
        self.assertTrue(is_refusal("The sources do\u202fnot\u202fprovide an answer."))
        evidence = [Passage(1, "Widget manual", "A widget opens.")]
        self.assertTrue(check("how do I handle a widget", "\u0661.\u202fOpen the widget.", evidence).is_answer)

    def test_pair_requires_same_window_or_a_matching_label(self):
        question = "what pressure does the orange valve use"
        table = Passage(1, "Pressure table", "orange valve 11\n\nrow break\n\nblue valve 5")
        self.assert_failed(check(question, "Set pressure to 5 [1].", [table]), CheckFailure.PAIR, ["5"])
        self.assertTrue(check(question, "Set pressure to 11 [1].", [table]).is_answer)
        labeled = Passage(1, "Orange valve pressure", table.plain_text)
        self.assertTrue(check(question, "Set pressure to 5 [1].", [labeled]).is_answer)

    def test_pair_can_use_restated_subject_in_uncited_evidence(self):
        cited = Passage(1, "Pressure table", "The orange valve has an adjustable setting.")
        uncited = Passage(2, "Adjustment table", "The amber regulator uses setting 5.")
        question = "what pressure does the orange valve use"
        answer = "Use setting 5 [1]."
        self.assert_failed(check(question, answer, [cited, uncited]), CheckFailure.PAIR, ["5"])
        self.assertTrue(check(question, answer, [cited, uncited],
                              restated="what setting does the amber regulator use").is_answer)

    def test_numbered_layout_and_actual_quantities(self):
        evidence = [Passage(1, "Widget manual", "The widget latch opens.")]
        steps = "1. Study the widget. 2) Open the latch.\nStep 3: Close the latch.\r4) Review the widget."
        self.assertTrue(check("how do I handle a widget", steps, evidence).is_answer)
        self.assert_failed(check("how do I handle a widget", "1. Move the widget 4 units.", evidence),
                           CheckFailure.NUMBER, ["4"])


if __name__ == "__main__":
    unittest.main()
