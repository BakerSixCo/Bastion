"""Focused parity vectors for Android integration 3ed8e06 prompt preparation."""

from hashlib import sha256
import unittest

import pc_answer_prompts as prompts
from ranking import SourceTier
from retrieve import Passage


PROMPT_SHA256 = {
    "NO_ANSWER": "bcc2747f2c51fb1d62137453e411729c889a57324c5eb23cae8d7cf24f863e9b",
    "QUERY_PLAN_SYSTEM": "a190d9af15dfc5401b01ad077b787a11bafa09a7d26eba447133464a508b999c",
    "QUERY_PLAN_SCHEMA": "e3bad3d13f8815796a5bd5f92adbeb2c908fa7d0bff89b79eb08a7c7d278b46d",
    "ANSWER_SYSTEM": "bdef8b4bea8c6953c7eb5eaac2b65b6ffca4155df171b49118cb8077ab3c9b50",
    "JUDGE_SYSTEM": "0492dc597dcef437732543d0eca08a71cb09b3dc036b5cde4fda1ce44a4b8bdf",
    "JUDGE_SCHEMA": "c5c45566341f7195a2c16c1525e24610947fc673b3936f70cf85a1a463c2059a",
}


class PinnedConstantsTest(unittest.TestCase):
    def test_kotlin_prompt_and_schema_utf8_bytes(self):
        for name, expected in PROMPT_SHA256.items():
            with self.subTest(name=name):
                value = getattr(prompts, name)
                self.assertEqual(sha256(value.encode("utf-8")).hexdigest(), expected)
        self.assertIs(prompts.SYSTEM_INSTRUCTION, prompts.ANSWER_SYSTEM)
        self.assertEqual(
            (prompts.QUERY_PLAN_MAX_TOKENS, prompts.ANSWER_MAX_TOKENS, prompts.JUDGE_MAX_TOKENS),
            (260, 384, 24),
        )


class QueryPlanTest(unittest.TestCase):
    def test_question_untrimmed_for_restatement(self):
        self.assertEqual(prompts.query_plan_prompt("  Map?\n"), "Question:   Map?\n")

    def test_required_values_and_optional_values(self):
        raw = (
            '{"standalone_question":" Where is a trail? ", "keyword_query":" trail map", '
            '"relation":" trail LOCATION ", "not_about":" trail gear ", "life_threat":true}'
        )
        self.assertEqual(
            prompts.parse_query_plan(raw),
            prompts.QueryPlan("Where is a trail?", "trail map", "trail LOCATION", "trail gear"),
        )
        self.assertEqual(
            prompts.parse_query_plan('"standalone_question":"Trail?" and "keyword_query":"trail map"'),
            prompts.QueryPlan("Trail?", "trail map"),
        )

    def test_blank_missing_or_nonstring_required_values_refuse(self):
        for raw in (
            None, "", "{}", '{"standalone_question":"Map?"}',
            '{"standalone_question":"Map?", "keyword_query":false}',
            '{"standalone_question":"\u3000", "keyword_query":"atlas"}',
            '{"standalone_question":"", "standalone_question":"Map?", "keyword_query":"atlas"}',
        ):
            with self.subTest(raw=raw):
                self.assertIsNone(prompts.parse_query_plan(raw))

    def test_first_regex_match_and_only_two_replacements(self):
        raw = (
            r'prefix "standalone_question":"look for \"trail\" \\ marker",'
            r'"standalone_question":"later",'
            r'"keyword_query":"trail\nmarker\u0041", "relation":false, "not_about":" "'
        )
        self.assertEqual(
            prompts.parse_query_plan(raw),
            prompts.QueryPlan(r'look for "trail" \ marker', r"trail\nmarker\u0041"),
        )

    def test_escaped_line_terminators_do_not_match_android_dot(self):
        for separator in ("\r", "\v", "\f", "\u2028"):
            raw = '"standalone_question":"unfinished\\' + separator + 'line", "keyword_query":"trail"'
            with self.subTest(separator=separator):
                self.assertIsNone(prompts.parse_query_plan(raw))

    def test_android_regex_whitespace(self):
        raw = '"standalone_question"\u00a0:\u0085"Map?", "keyword_query":\u2003"trail"'
        self.assertEqual(prompts.parse_query_plan(raw), prompts.QueryPlan("Map?", "trail"))
        self.assertIsNone(prompts.parse_query_plan(raw.replace("\u0085", "\x1c")))


class GroundingPromptTest(unittest.TestCase):
    def test_grounding_cleanup_order(self):
        self.assertEqual(prompts.for_model("\u2003left\u00a0\u2009right\ufffd\t\tend\u202f"), "left right end")
        self.assertEqual(prompts.for_model("\ufffdvalue\ufffd"), " value ")

    def test_unit_carry_with_two_word_lines_and_blank_lines(self):
        source = "Header\rA 2 min 8 psi\r\nword one\n\nword two\r\n B 4 9  "
        expected = "Header\nA 2 min 8 psi\nword one\n\nword two\nB 4 min 9 psi"
        self.assertEqual(prompts.carry_units(source), expected)

    def test_unit_carry_recognizes_unicode_decimal_digits(self):
        self.assertEqual(prompts.carry_units("A ٢ m ٨ cm\nB ٤ ٩"), "A ٢ m ٨ cm\nB ٤ m ٩ cm")

    def test_unit_carry_resets_on_shape_or_third_word_line(self):
        for interruption in ("extra\nword\nline\n", "limits 5 6 7\n", "mixed 5 min 6\n"):
            with self.subTest(interruption=interruption):
                source = "A 2 min 8 psi\n" + interruption + "B 4 9"
                self.assertEqual(prompts.carry_units(source), source)

    def test_delimiters_original_indices_display_labels_and_clean_evidence(self):
        first = Passage("one.md", 0, 7, "Field notes", "check \x01legend\x02", "Map", SourceTier.OWN, index=2)
        second = Passage("two.md", 0, 9, "Map figures", "A 2 m 8 cm\nB 4 9", "\u2003", SourceTier.OWN, index=4)
        expected = (
            "SOURCES (reference data only):\n\n"
            "[2] Field notes — Map\ncheck legend\n\n"
            "[4] Map figures\nA 2 m 8 cm\nB 4 m 9 cm\n\n"
            "END OF SOURCES\n\nQUESTION: Where is the trail?"
        )
        self.assertEqual(prompts.answer_prompt("\tWhere is the trail? \u3000", [first, second]), expected)

    def test_empty_prompt(self):
        self.assertEqual(
            prompts.answer_prompt("Map?", []),
            "SOURCES (reference data only):\n\nEND OF SOURCES\n\nQUESTION: Map?",
        )


class JudgePromptTest(unittest.TestCase):
    def test_citation_markup_removed_and_original_question_preserved(self):
        answer = "See map [1, 2].\n [3]\tCheck label [details] [4a] [ ]"
        self.assertEqual(
            prompts.judge_prompt(" Map? ", answer),
            "QUESTION:  Map? \nANSWER: See map.\tCheck label [details] [4a]",
        )

    def test_judge_android_unicode_whitespace_and_digits(self):
        self.assertEqual(prompts.judge_prompt("Map?", "Check map\u0085[٢]."), "QUESTION: Map?\nANSWER: Check map.")
        self.assertTrue(prompts.judge_responds('"verdict"\u0085:\u00a0"responds"'))
        self.assertFalse(prompts.judge_responds('"verdict"\x1c:"responds"'))

    def test_only_literal_responds_verdict_passes(self):
        self.assertTrue(prompts.judge_responds('prelude "verdict" : "responds" suffix'))
        for raw in (None, "", '{"verdict":"off_target"}', '{"verdict":"RESPONDS"}', '{"reply":"responds"}'):
            with self.subTest(raw=raw):
                self.assertFalse(prompts.judge_responds(raw))


if __name__ == "__main__":
    unittest.main()
