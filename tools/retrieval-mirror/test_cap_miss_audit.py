from contextlib import closing
import unittest

from build_index import add_document, connect
from cap_miss_audit import audit_cap, classify, find_anchors, matching_rows, rank_maps
from retrieve import Retriever
from zim_search import ZimLibrary


class CapMissAuditTest(unittest.TestCase):
    def test_distinguishes_anchor_starved_at_cap_and_no_fts_match(self):
        with closing(connect()) as db:
            add_document(db, "first.md", "Orchids sometimes have thin stems.")
            add_document(db, "target.md", "An orchid has narrow petals.")
            add_document(db, "other.md", "A rose has colourful petals.")
            allowed = Retriever(db).allowed_docs("ask")
            zims = ZimLibrary()
            for filename, phrase, expected in (
                ("target.md", "narrow petals", "candidate-window"),
                ("other.md", "colourful petals", "anchor-not-an-fts-match"),
            ):
                with self.subTest(filename=filename):
                    case = {"question": "orchid", "expected_file": filename, "expected_phrase": phrase}
                    docs, anchors, boundary, _ = find_anchors(db, case, allowed)
                    _, rows = matching_rows(db, case["question"])
                    lexical, _ = rank_maps(rows, anchors, allowed)
                    keyed = {(a["doc_id"], a["chunk"]) for a in anchors.values()}
                    result = audit_cap(db, zims, case, 1, set(), keyed)
                    self.assertEqual(classify(docs, anchors, boundary, lexical, result, 1), expected)
                    self.assertEqual([p["file"] for p in result["library"]], ["first.md"])

    def test_distinguishes_expected_file_from_absent_body_phrase(self):
        with closing(connect()) as db:
            add_document(db, "target.md", "An orchid has narrow petals.")
            allowed = Retriever(db).allowed_docs("ask")
            for filename, expected in (("target.md", "anchor-not-in-indexed-body"),
                                        ("missing.md", "expected-file-missing")):
                case = {"question": "orchid", "expected_file": filename, "expected_phrase": "wide petals"}
                docs, anchors, boundary, _ = find_anchors(db, case, allowed)
                result = {"hit": False}
                self.assertEqual(classify(docs, anchors, boundary, {}, result, 20000), expected)
