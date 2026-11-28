"""Focused checks for the cache audit and the FTS4 prefix-loss estimate."""

import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from audit import (
    CORPORA,
    audit_anchors,
    character_similarity,
    compare_pages,
    inventory,
    read_pages,
    text_counts,
)


class AuditTests(unittest.TestCase):
    def test_page_cache_preserves_empty_final_page(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder) / "doc.pdf.txt"
            cache.write_bytes(b"First\r\n\f\fThird\f\f")
            self.assertEqual(read_pages(cache), ["First\n", "", "Third", ""])

    def test_character_similarity_compares_codepoints_in_order(self):
        self.assertEqual(character_similarity("", ""), 1.0)
        self.assertEqual(character_similarity("abc", ""), 0.0)
        self.assertEqual(character_similarity("abéd", "baéb"), 0.5)
        self.assertEqual(character_similarity("abab", "aaaaa"), 4 / 9)
        compared = compare_pages(["", "line\tone", "only PC"], ["seen", "line\none"])
        self.assertEqual([page.similarity for page in compared], [0, 1, None])
        self.assertEqual(compared[0].pc_length, 0)
        self.assertIsNone(compared[2].pdfbox_length)

    def test_counts_glued_runs_and_word_prefixes(self):
        result = text_counts(
            ["Foo\ufffdprocess\ufffdtime Process file\ufb01 x\u2011y a-b"],
            estimate_prefix_loss=True,
        )
        self.assertEqual(result.replacements, 2)
        self.assertEqual(result.glued_runs, 2)
        self.assertEqual(result.joiners, {"\ufffd": 2, "\u2011": 1})
        self.assertEqual(result.ligatures, 1)
        self.assertEqual(result.hyphens, 1)
        self.assertEqual(result.hidden_occurrences, 3)
        self.assertEqual(result.hidden_terms, 3)
        self.assertEqual(result.without_document_prefix, 2)

    def test_prefix_behavior_against_local_fts4(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE VIRTUAL TABLE chunks USING fts4(content)")
            db.execute("INSERT INTO chunks(content) VALUES (?)", ("Foo\ufffdBar x\u2011y a-b",))
            for term, expected in [("foo", 1), ("bar", 0), ("x", 1), ("y", 0), ("a", 1), ("b", 1)]:
                found = db.execute("SELECT COUNT(*) FROM chunks WHERE chunks MATCH ?", (f'"{term}*"',))
                self.assertEqual(found.fetchone()[0], expected, term)

    def test_generated_cache_decoding_is_strict(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder) / "doc.pdf.txt"
            cache.write_bytes(b"invalid byte \x81\f")
            with self.assertRaises(UnicodeDecodeError):
                read_pages(cache)
            self.assertEqual(read_pages(cache, strict=False), ["invalid byte \ufffd"])

    def test_replacement_prefix_loss_includes_leading_contamination(self):
        result = text_counts(
            ["Foo\ufffdprocess\ufffdtime \ufffdleading trailing\ufffd \ufffd\ufffd\ufffd\ufffd"],
            estimate_prefix_loss=True,
        )
        self.assertEqual(result.replacements_in_long_runs, 4)
        self.assertEqual(result.replacement_prefix_loss, 3)
        self.assertEqual(result.hidden_occurrences, 2)

    def test_anchor_parity_exact_whitespace_file_and_case(self):
        with TemporaryDirectory() as folder:
            kit = Path(folder)
            documents = kit / "docs"
            cache = kit / ".textcache-pdfbox"
            evals = kit / "eval"
            documents.mkdir()
            (documents / "reference").mkdir()
            cache.mkdir()
            evals.mkdir()
            (documents / "reference" / "fixture.pdf").touch()
            (documents / "notes.md").write_text("Prefix mixed\r\ncase", encoding="utf-8")
            (cache / "fixture.pdf.txt").write_text("Part\u00a0ONE\fand more \ufb01sh are here.\f", encoding="utf-8")
            cases = [
                {"id": "casefold", "expected_file": "notes.md", "expected_phrase": "MIXED CASE"},
                {"id": "cross-page", "expected_file": "fixture.pdf", "expected_phrase": "part one and more"},
                {"id": "ligature", "expected_file": "fixture.pdf", "expected_phrase": "and more fish are here",
                 "source_page": 2},
                {"id": "filename", "expected_file": "Fixture.pdf", "expected_phrase": "part one"},
                {"id": "trap", "expected_file": None, "expected_phrase": None},
            ]
            for corpus in CORPORA:
                (evals / corpus).write_text(json.dumps({"cases": cases}), encoding="utf-8")
            totals, failures = audit_anchors(inventory(documents), kit, evals)
            for counts in totals.values():
                self.assertEqual(counts, {"expected": 4, "present": 2, "cross_page": 1, "no_anchor": 1})
            first, second = failures[:2]
            self.assertEqual(first[1]["id"], "filename")
            self.assertEqual(second[1]["id"], "ligature")
            self.assertEqual(second[3], 2)
            self.assertIn("\ufb01sh", second[4])

    def test_duplicate_basenames_are_rejected(self):
        with TemporaryDirectory() as folder:
            docs = Path(folder)
            (docs / "reference").mkdir()
            (docs / "Doc.pdf").touch()
            (docs / "reference" / "doc.PDF").touch()
            with self.assertRaisesRegex(ValueError, "Ambiguous cache basename"):
                inventory(docs)


if __name__ == "__main__":
    unittest.main()
