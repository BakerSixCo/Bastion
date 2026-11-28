from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from historic_scoring import load_reviewed_evidence, matching_passages, reviewed_evidence_hits


def passage(file, text, zim_path=None):
    return SimpleNamespace(file=file, plain_text=text, zim_path=zim_path)


class HistoricScoringTest(unittest.TestCase):
    def test_kit_pass_requires_source_and_complete_phrase_in_one_passage(self):
        case = {"id": "k", "expected_file": "guide.pdf", "expected_phrase": "red mountain"}
        body = passage("guide.pdf", "A RED\n mountain.")
        false_positives = [
            passage("wrong.pdf", "red mountain"),
            passage("guide.pdf", "red mountain", zim_path="articles/guide"),
            passage("guide.pdf", "red"),
            passage("guide.pdf", "mountain"),
        ]
        self.assertEqual(matching_passages(case, [body] + false_positives), [body])

    def test_v2_uses_case_insensitive_literal_substrings(self):
        case = {"id": "v", "cat": "answerable", "expect": ["TABLE", "red mountain"]}
        substring = passage("guide.pdf", "A stable foothill.")
        only_after_whitespace_fold = passage("guide.pdf", "A red\nmountain.")
        self.assertEqual(matching_passages(case, [substring, only_after_whitespace_fold]), [substring])

    def test_traps_and_unscored_probes_have_no_hit_label(self):
        for case in (
            {"id": "k", "expected_file": None, "expected_phrase": None},
            {"id": "v", "cat": "absent", "expect": []},
            {"id": "probe", "question": "What is the measurement?"},
        ):
            self.assertIsNone(matching_passages(case, [passage("guide.pdf", "A passage.")]))

    def test_reviewed_excerpt_must_match_source_and_complete_text(self):
        fence = chr(96) * 3
        report = (
            "### Evidence 1 — Map printing\n\n"
            "**guide.pdf** · PDF p. 24 · edition 2000\n\n"
            f"{fence}text\nCheck the\n map legend.\n{fence}\n\n"
            "## Layout notes\n\n"
            "**guide.pdf** · PDF p. 50 · edition 2000\n\n"
            f"{fence}text\nA separate issue.\n{fence}\n"
        )
        with TemporaryDirectory() as temp:
            path = Path(temp, "review.md")
            path.write_text(report, encoding="utf-8")
            records = load_reviewed_evidence(path)
        self.assertEqual([(r.section, r.quantity, r.page) for r in records], [(1, "Map printing", 24)])
        self.assertEqual(reviewed_evidence_hits(passage("guide.pdf", "Check the map legend."), records), records)
        self.assertEqual(reviewed_evidence_hits(passage("guide.pdf", "map legend."), records), ())
        self.assertEqual(reviewed_evidence_hits(passage("other.pdf", "Check the map legend."), records), ())


if __name__ == "__main__":
    unittest.main()
