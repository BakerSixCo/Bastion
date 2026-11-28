"""SQLite FTS4 and context-preservation tests for the PDF mapping proposal."""

from contextlib import closing
import sqlite3
import unittest

from extract import normalize_pdf
from glue_vectors import VECTORS, prefix_hit, proposal


class GlueVectorsTests(unittest.TestCase):
    def test_expected_context_and_idempotence(self):
        for vector in VECTORS:
            with self.subTest(vector.name):
                result = proposal(vector.raw)
                self.assertEqual(result, vector.expected)
                self.assertEqual(proposal(result), result)

    def test_actual_sqlite_quoted_prefix_matches(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE VIRTUAL TABLE idx USING fts4(content)")
            for vector in VECTORS:
                with self.subTest(vector.name):
                    self.assertEqual(
                        prefix_hit(db, normalize_pdf(vector.raw), vector.prefix),
                        vector.current_hit,
                    )
                    self.assertEqual(
                        prefix_hit(db, proposal(vector.raw), vector.prefix),
                        vector.proposal_hit,
                    )


if __name__ == "__main__":
    unittest.main()
