from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from build_index import (
    add_document, build_index, chunk, connect, normalize_pdf, normalize_pdf_with_notes,
    slice_utf16, utf16_length,
)


class ScreenIndexTest(unittest.TestCase):
    def test_notes_track_utf16_boundaries_after_blank_pages_and_whitespace_collapse(self):
        paged = "\r\n  😀 First sheet  \r\n\f\n\t\f \tSecond\uFFFDsheet\n\n\nEnd of sheet  \f"
        notes = {1: "first", 2: "blank", 3: "second"}
        for replace in (False, True):
            text, spans = normalize_pdf_with_notes(paged, notes, replace_replacement_chars=replace)
            self.assertEqual(text, normalize_pdf(paged.replace("\f", "\n\n"), replace_replacement_chars=replace))
            extracted = [(slice_utf16(text, start, end), note) for start, end, note in spans]
            expected = "Second sheet" if replace else "Second\uFFFDsheet"
            self.assertEqual(extracted, [("😀 First sheet", "first"), (f"{expected}\n\nEnd of sheet", "second")])

    def test_notes_are_searchable_but_preserve_verbatim_text_and_length(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            docs = root / "docs"
            docs.mkdir()
            cache = root / ".textcache"
            cache.mkdir()
            (docs / "guide.pdf").write_bytes(b"%PDF-1.4 test")
            (docs / "field.txt").write_text("Other\uFFFDword", encoding="utf-8")
            body = "😀 The red mountain has a wooded slope and a long ridge."
            (cache / "guide.pdf.txt").write_text(body + "\f", encoding="utf-8")
            notes = root / "notes.jsonl"
            notes.write_text(
                json.dumps({"doc": "guide.pdf", "page": 1, "summary": "Zigzag", "terms": ["trailmark"],
                            "raw": "discardme"}) + "\n",
                encoding="utf-8",
            )
            db_path = root / "mirror.sqlite3"
            result = build_index(root, db_path, page_notes=notes, replace_replacement_chars=True)
            self.assertEqual(result.enriched_chunks, 1)
            with closing(sqlite3.connect(db_path)) as db:
                rows = list(db.execute(
                    "SELECT v.content, c.len FROM chunk_fts f JOIN chunk_verbatim v ON v.chunk_id=f.docid "
                    "JOIN chunks c ON c.id=f.docid WHERE chunk_fts MATCH 'zigzag OR trailmark'"
                ))
                self.assertEqual(rows, [(body, utf16_length(body))])
                self.assertIsNone(db.execute(
                    "SELECT docid FROM chunk_fts WHERE chunk_fts MATCH 'discardme'"
                ).fetchone())
                self.assertIn(("Other\uFFFDword",), list(db.execute("SELECT content FROM chunk_fts")))

    def test_chunk_targets_change_layout_without_changing_default(self):
        text = "\n\n".join(word * 260 for word in ("a", "b", "c", "d"))
        counts = {}
        for target in (None, 500, 700, 900):
            with closing(connect()) as db:
                add_document(db, "source.txt", text, **({"chunk_target": target} if target else {}))
                counts[target] = [row[0] for row in db.execute("SELECT len FROM chunks ORDER BY ord")]
                self.assertEqual(len(counts[target]), len(chunk(text, target or 700)))
        self.assertEqual(counts[None], counts[700])
        self.assertNotEqual(counts[500], counts[700])
        self.assertNotEqual(counts[900], counts[700])

    def test_default_omits_experimental_storage(self):
        with closing(connect()) as db:
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE name='chunk_verbatim'"
            ).fetchone())
        self.assertEqual(normalize_pdf("Map\uFFFDlegend"), "Map\uFFFDlegend")
        self.assertEqual(normalize_pdf("Map\uFFFDlegend", replace_replacement_chars=True), "Map legend")


if __name__ == "__main__":
    unittest.main()
