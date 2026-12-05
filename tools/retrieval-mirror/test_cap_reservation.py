from contextlib import closing
import unittest

from build_index import add_document, connect
from cap_reservation import AlternativeCandidates
from ranking import keyword_query
from retrieve import CANDIDATES


class CandidateReservationTest(unittest.TestCase):
    def test_membership_changes_but_original_matchinfo_and_order_are_preserved(self):
        with closing(connect()) as db:
            for index in range(100):
                terms = "map contour" if index < 70 else "map topo contour"
                add_document(db, f"map-{index}.txt", f"{terms} page fixture sample {index}.")
            match = keyword_query("map topo contour")
            original = list(db.execute(CANDIDATES, (match,)))
            originals = {row[0]: tuple(row) for row in original}
            original_order = {row[0]: place for place, row in enumerate(original, 1)}
            self.assertEqual(len(originals), 100)
            for mode in ("rare", "balanced"):
                probe = AlternativeCandidates(db, mode, ("map", "topo", "contour"))
                rows = probe.candidate_rows(match, 20)
                orders = [original_order[row[0]] for row in rows]
                self.assertEqual(len(rows), 20)
                self.assertEqual(orders, sorted(orders))
                self.assertTrue(any(place > 70 for place in orders))
                self.assertTrue(all(tuple(row) == originals[row[0]] for row in rows))

    def test_unsaturated_window_keeps_the_original_rows(self):
        with closing(connect()) as db:
            add_document(db, "map-a.txt", "A contour map labels each topographic feature.")
            add_document(db, "map-b.txt", "A large map is printed in color.")
            match = keyword_query("map topo contour")
            original = [tuple(row) for row in db.execute(CANDIDATES, (match,))]
            for mode in ("rare", "balanced"):
                probe = AlternativeCandidates(db, mode, ("map", "topo", "contour"))
                self.assertEqual([tuple(row) for row in probe.candidate_rows(match, 20)], original)
                self.assertEqual(probe.last_plan["late_kept"], 0)


if __name__ == "__main__":
    unittest.main()
