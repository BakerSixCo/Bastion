"""Tests for SHA-first lookup and register-only medical nominations."""
from datetime import date
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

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

    def test_month_precision_and_invalid_dates(self):
        self.assertEqual(edition_interval({"edition": "2024-02"}), (date(2024, 2, 1), date(2024, 2, 29)))
        self.assertIsNone(edition_interval({"edition": "2024-13"}))
        self.assertIsNone(edition_interval({"edition": "2023-02-29"}))

    def test_caregiving_lay_candidate_from_register(self):
        path = HERE.parent / "kit" / "sources.json"
        records = json.loads(path.read_text(encoding="utf-8"))["entries"]
        rows = [(source, subject) for source in records if source.get("audience") == "lay"
                for subject in source.get("subjects", []) if subject["area"] == "caregiving"]
        entry, reason = choose_candidate(rows, self.today)
        self.assertEqual(reason, "single")
        self.assertEqual(Path(entry["file"]).name, "VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf")
        self.assertEqual(edition_interval(entry), (date(2024, 1, 1), date(2024, 1, 31)))

    def test_flagged_date_comes_from_printed_evidence(self):
        entry = {"edition": "2026", "flags": ["edition-printed-differs"]}
        for printed, expected in (
            ("25 Jul 2016", (date(2016, 7, 25), date(2016, 7, 25))),
            ("© ICRC, May 2010", (date(2010, 5, 1), date(2010, 5, 31))),
            ("13th Edition April 15, 2019", (date(2019, 4, 15), date(2019, 4, 15))),
            ("© World Health Organization 2020", (date(2020, 1, 1), date(2020, 12, 31))),
            ("Second edition", None),
            ("World Magnetic Model for 2025-2030", None),
            ("31 February 2023", None),
        ):
            with self.subTest(printed=printed):
                self.assertEqual(edition_interval(dict(entry, editionPrinted={"text": printed})), expected)

    def test_numeric_cfr_printed_date(self):
        entry = {"file": "47 CFR Part 15.pdf", "edition": "2026", "flags": ["edition-printed-differs"],
                 "editionPrinted": {"text": "10–1–25 Edition"}}
        self.assertEqual(edition_interval(entry), (date(2025, 10, 1), date(2025, 10, 1)))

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
