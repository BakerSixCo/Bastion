"""Golden query, scoring and chunk boundary tests for the PC retrieval mirror."""

import json
import math
from pathlib import Path
import struct
import unittest

from build_index import chunk, normalize, normalize_pdf
from compare_device import compare_cases, read_device
from ranking import Bm25, SourceTier, key_terms, keyword_query, prefer_truth
from zim_search import extract_html, redirect_target


HERE = Path(__file__).resolve().parent
QUESTIONS = HERE.parent / "model-eval" / "questions-v2.json"


class QueryTest(unittest.TestCase):
    def test_questions_v2_against_kotlin_goldens(self):
        questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))["cases"]
        fixture = json.loads((HERE / "question_goldens.json").read_text(encoding="utf-8"))
        goldens = {case_id: (terms, query) for case_id, terms, query in fixture["cases"]}
        self.assertEqual(set(goldens), {case["id"] for case in questions})
        self.assertEqual(len(goldens), len(questions))
        for case in questions:
            with self.subTest(case=case["id"]):
                terms, query = goldens[case["id"]]
                self.assertEqual(key_terms(case["question"]), terms)
                self.assertEqual(keyword_query(case["question"]), query)

    def test_no_terms_returns_no_match(self):
        self.assertEqual(key_terms("How do I use it?"), [])
        self.assertIsNone(keyword_query("How do I use it?"))

    def test_terms_are_quoted_deduplicated_and_capped_after_stemming(self):
        self.assertEqual(
            key_terms('Batteries "battery" radio radios café æther 2026 2 extra'),
            ["batter", "battery", "radio", "café", "æther", "2026", "extra"],
        )
        self.assertEqual(keyword_query('radio" OR NEAR*'), '"radio*" OR "near*"')
        self.assertEqual(
            key_terms("one two three four five six seven eight nine ten"),
            ["one", "two", "three", "four", "five", "six", "seven", "eight"],
        )


class Bm25Test(unittest.TestCase):
    def test_single_term_at_average_length(self):
        mi = [1, 1, 10, 100, 100, 1, 9, 2]
        # Retrieval.kt:143–159: TF and denominator cancel when tf=1 and len=avg.
        self.assertAlmostEqual(Bm25.score(mi), math.log(4.4), places=14)

    def test_coordination_and_zero_average_length(self):
        mi = [2, 1, 3, 0, 4, 2, 5, 1, 0, 4, 2]
        # avgLen is clamped to 1, so denominator = 2 + 1.2*(.25 + .75*4) = 5.9.
        raw = math.log(8 / 3) * 4.4 / 5.9
        self.assertEqual(tuple(Bm25.decode(struct.pack("=11i", *mi))), tuple(mi))
        self.assertAlmostEqual(Bm25.score(mi), raw, places=14)
        scored = Bm25.scored(5, 6, mi)
        self.assertAlmostEqual(scored.score, raw / 2, places=14)
        self.assertEqual((scored.id, scored.doc_id, scored.rows), (5, 6, 3))
        self.assertEqual(tuple(scored.term_tf), (2, 0))
        self.assertEqual(tuple(scored.term_df), (1, 2))

    def test_two_columns_scores_only_column_zero(self):
        mi = [1, 2, 6, 8, 400, 4, 900, 3, 7, 2, 200, 300, 5]
        # Normalized length is 4/8 and tf=3. The second column is ignored.
        expect = math.log(7 / 2.5) * 6.6 / 3.75
        self.assertAlmostEqual(Bm25.score(mi), expect, places=14)

    def test_empty_phrases_score_zero(self):
        mi = [0, 1, 6, 7, 5]
        self.assertEqual(Bm25.score(mi), 0)
        self.assertEqual(Bm25.scored(1, 2, mi).score, 0)


class ChunkerTest(unittest.TestCase):
    def test_heading_propagates_and_subsection_path_resets(self):
        paragraphs = [
            "Preamble\n", "# Main", "\nIntro\n", "## Section", "\nDetails\n",
            "### Child", "\nNested\n", "## Next", "\nRemainder\n", "# Final", "\nEnd",
        ]
        text = "".join(paragraphs)
        expected = [
            (0, 9, None), (15, 22, "Main"), (32, 41, "Section"),
            (50, 58, "Section › Child"), (65, 76, "Next"), (83, 87, "Final"),
        ]
        self.assertEqual([(c.start, c.end, c.heading) for c in chunk(text)], expected)
        self.assertEqual([text[s:e] for s, e, _ in expected], paragraphs[::2])

    def test_target_includes_blank_lines_and_accepts_equal_length(self):
        text = "alpha beta\n\nzeta eta\n\nomega"
        self.assertEqual(
            [(c.start, c.end) for c in chunk(text, target=20, max_size=30)],
            [(0, 20), (22, 27)],
        )

    def test_long_paragraph_splits_at_sentence_then_at_space(self):
        text = "aaaaa bbbbb. ccccc ddddd eeeee fffff ggggg hhhhh"
        self.assertEqual(
            [(c.start, c.end) for c in chunk(text, target=20, max_size=24)],
            [(0, 13), (13, 37), (37, 48)],
        )
        self.assertEqual([text[:13], text[13:37], text[37:]],
                         ["aaaaa bbbbb. ", "ccccc ddddd eeeee fffff ", "ggggg hhhhh"])

    def test_hard_max_and_utf16_offsets(self):
        self.assertEqual(
            [(c.start, c.end) for c in chunk("z" * 75, target=20, max_size=30)],
            [(0, 30), (30, 60), (60, 75)],
        )
        self.assertEqual([(c.start, c.end) for c in chunk("# A\n😀")], [(3, 6)])

    def test_blank_text_has_no_chunks(self):
        self.assertEqual(chunk(" \n  \n"), [])

    def test_document_cleaning_preserves_content_boundaries(self):
        self.assertEqual(normalize("/EPUB/./text/../image//file"), "EPUB/image/file")
        self.assertEqual(
            normalize_pdf("   weath-\r\ner\t reports\n\n\nOne\n line  "),
            "weather reports\n\nOne\n line",
        )




class SourcePolicyTest(unittest.TestCase):
    def test_strong_trusted_subject_match_displaces_reference(self):
        items = [
            (SourceTier.OWN, "oak bench wood"),
            (SourceTier.REFERENCE, "The oak bench in our garden"),
            (SourceTier.FORUM, "An oak bench in France"),
            (SourceTier.UNRATED, "Oak bench details"),
        ]
        self.assertEqual(prefer_truth(items, ["oak", "bench"], [0.5, 1, 1, 1]), {0})
        self.assertEqual(prefer_truth(items, ["oak", "bench"], [0.4, 1, 1, 1]), {0, 1})
        self.assertEqual(prefer_truth(items, ["oak", "legs"]), {0, 1})

    def test_duplicate_keeps_most_trusted_then_highest_scored_copy(self):
        text = "the green oak bench rests on four sturdy wooden legs"
        items = [(SourceTier.REFERENCE, text), (SourceTier.OWN, text), (SourceTier.OWN, text)]
        self.assertEqual(prefer_truth(items, [], [1, 0.1, 0.2]), {2})
        self.assertEqual(prefer_truth(items, []), {1})


class ZimHtmlTest(unittest.TestCase):
    def test_extracts_heading_body_and_list_while_dropping_site_furniture(self):
        html = (
            '<head>Ignored head</head><nav>Ignored nav</nav><h1>Garden &amp; shed</h1>'
            '<p>Fence&nbsp;posts<sup class="reference">[1]</sup>.<br>Blue paint.</p>'
            '<ul><li>One</li><li>Two &#x2605;</li></ul>'
            '<h2>References</h2><p>Ignored citations</p>'
            '<h2>More details</h2><p>Retained body.</p>'
        )
        self.assertEqual(
            extract_html(html),
            "## Garden & shed\n\nFence posts.\nBlue paint.\n\n- One\n- Two ★"
            "\n\n## More details\n\nRetained body.",
        )

    def test_relative_refresh_resolves_and_external_targets_are_ignored(self):
        self.assertEqual(
            redirect_target('<meta http-equiv="refresh" content="0; url=../Oak%20bench#Build">'),
            "Oak bench",
        )
        self.assertIsNone(
            redirect_target('<meta http-equiv="refresh" content="0; url=https://example.com">')
        )
        self.assertIsNone(redirect_target("<p>ordinary text</p>"))


class DeviceComparisonTest(unittest.TestCase):
    def test_answerable_and_negative_rows_compare_set_and_order_independently(self):
        log = (
            "I/KitRetrievalEval( 7469): HIT rr01 | topic | expected=a | top3=[a, b, c]\n"
            "11-28 00:00:00.000 7469 7469 I KitRetrievalEval: "
            "UNANSWERABLE un01 | passages=5 | files=[one, two, three, four]\n"
            "I/KitRetrievalEval( 7469): SUMMARY hits=1/1 unanswerable=1 withResults=1\n"
        )
        mirror = {"cases": [
            {"id": "rr01", "topic": "topic", "hit": False, "top3": ["b", "c", "a"]},
            {"id": "un01", "topic": "unanswerable", "hit": None, "top3": ["one", "two", "new"]},
        ]}
        comparison = compare_cases(mirror, read_device(log))
        self.assertEqual((comparison["matches"], comparison["ordered_matches"]), (1, 0))
        self.assertEqual(comparison["agreement"], 0.5)
        self.assertEqual(comparison["cases"][1]["device_only"], ["three"])
        self.assertEqual(comparison["cases"][1]["mirror_only"], ["new"])

    def test_duplicate_device_rows_are_rejected(self):
        line = "I/KitRetrievalEval( 7469): MISS rr01 | topic | expected=a | top3=[]\n"
        with self.assertRaisesRegex(ValueError, "Multiple device rows for rr01"):
            read_device(line + line)


class CandidateLimitTest(unittest.TestCase):
    def test_cap_limits_candidates_before_scoring(self):
        from contextlib import closing
        from build_index import add_document, connect
        from retrieve import Retriever

        with closing(connect()) as db:
            add_document(db, "older.md", "rareword with a long paragraph of assorted kit words.")
            add_document(db, "newer.md", "rareword rareword rareword rareword")
            limited = Retriever(db, candidate_cap=1).retrieve_library("rareword")
            unlimited = Retriever(db, candidate_cap=None).retrieve_library("rareword")
        self.assertEqual([p.file for p in limited], ["older.md"])
        self.assertEqual([p.file for p in unlimited], ["newer.md", "older.md"])


class HistoricPolicyTest(unittest.TestCase):
    def test_ask_exclusion_runs_after_library_selection(self):
        from contextlib import closing
        from build_index import add_document, connect
        from retrieve import Retriever

        with closing(connect()) as db:
            add_document(db, "historic.md", "rareword historic fixture")
            add_document(db, "current.md", "rareword current fixture")
            retriever = Retriever(db, candidate_cap=1, excluded_filenames={"historic.md"})
            self.assertEqual([p.file for p in retriever.retrieve_library("rareword")], ["historic.md"])
            self.assertEqual(retriever.retrieve("rareword"), [])


if __name__ == "__main__":
    unittest.main()
