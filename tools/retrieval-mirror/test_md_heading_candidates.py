from contextlib import closing
import unittest

from build_index import add_document, connect
from md_heading_candidates import add_heading_index, promote_heading_candidates
from ranking import Bm25, key_terms, keyword_query
from retrieve import CANDIDATES


def add_fillers(db):
    for serial in range(60):
        add_document(db, f"general-{serial}.md", f"General publication material with unique serial {serial}.")


def scores(db, question):
    return [Bm25.scored(chunk_id, doc_id, Bm25.decode(blob))
            for chunk_id, doc_id, _, blob in db.execute(CANDIDATES, (keyword_query(question),))]


class MdHeadingCandidatesTest(unittest.TestCase):
    def test_noaa_like_markdown_gets_score_credit_without_body_drift_or_slot_growth(self):
        with closing(connect()) as db:
            text = "# NOAA Weather Radio stations in AK\n\n## Anchorage, AK weather radio KEC43\n\nAnchorage, AK: transmitter KEC43."
            markdown = add_document(db, "stations.md", text)
            # Digests distinguish file bytes, so use a second similar fixture body.
            pdf = add_document(db, "stations.pdf", text + " Archive copy.")
            add_document(db, "header-only.md", "# Anchorage Weather Radio\n\nMetadata only.")
            add_fillers(db)
            add_heading_index(db)
            add_heading_index(db)
            before = scores(db, "Anchorage weather radio")
            after = promote_heading_candidates(db, key_terms("Anchorage weather radio"), before)

        self.assertEqual([r.id for r in before], [r.id for r in after])
        old = {row.doc_id: row for row in before}
        new = {row.doc_id: row for row in after}
        self.assertGreater(new[markdown].score, old[markdown].score)
        self.assertEqual(new[markdown].term_tf, old[markdown].term_tf)
        self.assertEqual(new[markdown].term_df, old[markdown].term_df)
        self.assertEqual(new[markdown].rows, old[markdown].rows)
        self.assertEqual(new[pdf], old[pdf])

    def test_broad_or_number_only_body_hits_do_not_unlock_heading_weight(self):
        with closing(connect()) as db:
            add_document(db, "stations.md", "# Weather Radio\n\nFrequency 162.")
            for serial in range(60):
                add_document(db, f"general-{serial}.md", f"Common frequency commentary for item {serial}.")
            add_heading_index(db)
            for question in ("frequency weather radio", "162 weather radio"):
                with self.subTest(question=question):
                    before = scores(db, question)
                    self.assertTrue(before)
                    self.assertEqual(before, promote_heading_candidates(db, key_terms(question), before))

    def test_call_sign_can_anchor_and_existing_body_coverage_is_not_counted_twice(self):
        with closing(connect()) as db:
            code = add_document(db, "callsign.md", "# Weather Radio\n\nKEC43 transmitter.")
            complete = add_document(db, "complete.md", "# Weather Radio\n\nKEC43 weather radio station.")
            add_fillers(db)
            add_heading_index(db)
            q = "KEC43 weather radio"
            before = {row.doc_id: row for row in scores(db, q)}
            after = {row.doc_id: row for row in promote_heading_candidates(db, key_terms(q), list(before.values()))}

        self.assertGreater(after[code].score, before[code].score)
        self.assertEqual(after[complete], before[complete])
