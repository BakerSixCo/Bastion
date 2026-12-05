"""Tests for SHA-first lookup and register-only medical nominations."""
import unittest
from datetime import date

from overlap import CONTENT_DATES, choose_candidate, edition_interval, source_entry


class RegisterTests(unittest.TestCase):
    today = date(2026,12,4)

    @staticmethod
    def candidate(name, year, rank, flags=(), outdated=None):
        row = {"file":name,"edition":str(year),"flags":list(flags)}
        authority = {"class":rank}
        if outdated is not None:
            authority["outdated"] = outdated
        return row,authority

    def test_phone_alias_resolves_by_pdf_digest(self):
        entry = {"id":"lib-a","file":"publisher-title.pdf"}
        self.assertIs(source_entry({"a":[entry]},"docs/current-phone-alias.pdf","a"),entry)
        self.assertIsNone(source_entry({"a":[entry]},"docs/publisher-title.pdf","b"))

    def test_ambiguous_alias_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"ambiguous"):
            source_entry({"a":[{"id":"one","file":"one.pdf"},{"id":"two","file":"two.pdf"}]},
                         "docs/alias.pdf","a")

    def test_two_fresh_class_one_sources_stay_neutral(self):
        rows = [self.candidate("one.pdf",2023,1),self.candidate("two.pdf",2025,1)]
        self.assertEqual(choose_candidate(rows,self.today),(None,"tie"))

    def test_stale_or_mismatched_edition_cannot_win(self):
        rows = [self.candidate("stale.pdf",2019,1),
                self.candidate("contradictory.pdf",2026,1,("edition-printed-differs",)),
                self.candidate("fresh.pdf",2025,2)]
        row, reason = choose_candidate(rows,self.today)
        self.assertEqual((row["file"],reason),("fresh.pdf","single"))

    def test_reprint_content_date_drives_order_and_review_window(self):
        for digest, evidence in CONTENT_DATES.items():
            with self.subTest(file=evidence["file"]):
                entry, authority = self.candidate(evidence["file"],2025,1)
                entry["sha256"] = digest
                expected = date.fromisoformat(evidence["date"])
                self.assertEqual(edition_interval(entry),(expected,expected))
                newer = self.candidate("recent.pdf",2024,2)
                self.assertEqual(choose_candidate([(entry,authority),newer],self.today)[0]["file"],
                                 "recent.pdf")
                entry["sha256"] = "different-copy"
                self.assertEqual(edition_interval(entry)[0],date(2025,1,1))

    def test_date_resolves_equally_ranked_nondedicated_sources(self):
        rows = [self.candidate("older.pdf",2023,2),self.candidate("newer.pdf",2025,2)]
        self.assertEqual(choose_candidate(rows,self.today)[0]["file"],"newer.pdf")


if __name__ == "__main__":
    unittest.main()
