"""Tests for SHA-first lookup and register-only medical nominations."""
from datetime import date
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from overlap import CONTENT_DATES, choose_candidate, date_bounds, edition_interval, is_review_due, source_entry


class RegisterTests(unittest.TestCase):
    today = date(2026,12,4)

    @staticmethod
    def candidate(name, year, rank, flags=(), outdated=None):
        row = {"file":name,"edition":str(year) if year is not None else None,"flags":list(flags)}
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

    def test_undated_peer_blocks_nomination_at_best_eligible_class(self):
        for rank in (1, 2, 3):
            with self.subTest(rank=rank):
                rows = [self.candidate("current.pdf", 2025, rank),
                        self.candidate("undated-20261020.pdf", None, rank)]
                self.assertEqual(choose_candidate(rows, self.today), (None, "undated_peer"))
                self.assertEqual(choose_candidate(rows[::-1], self.today), (None, "undated_peer"))

    def test_excluded_or_lower_rank_undated_sources_do_not_block(self):
        fresh = self.candidate("current.pdf", 2025, 1)
        rows = [
            self.candidate("historic.pdf", None, 1, flags=("historic",)),
            self.candidate("outdated.pdf", None, 1, outdated={"evidence": "Superseded"}),
            self.candidate("lower-rank.pdf", None, 2),
            self.candidate("due.pdf", 2016, 1),
        ]
        self.assertEqual(choose_candidate([fresh, *rows], self.today), (fresh[0], "single"))
        self.assertEqual(choose_candidate(rows, self.today), (None, "no_eligible"))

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
            ("Revised and reprinted, May 2007", (date(2007, 5, 1), date(2007, 5, 31))),
            ("Update: June 2024", (date(2024, 6, 1), date(2024, 6, 30))),
            ("Second edition", None),
            ("World Magnetic Model for 2025-2030", None),
            ("31 February 2023", None),
        ):
            with self.subTest(printed=printed):
                self.assertEqual(edition_interval(dict(entry, editionPrinted={"text": printed})), expected)

    def test_review_operation_and_printing_dates_are_not_editions(self):
        entry = {"edition": "2026", "flags": ["edition-printed-differs"]}
        for line in (
            "FN125 (Reviewed Aug. 2022)",
            "The Code came into operation on 1 September 1989",
            "Effective 2024-02-01",
            "Seventh Printing, December 2023",
            "Reprinted September 1982",
        ):
            with self.subTest(line=line):
                self.assertIsNone(edition_interval(dict(entry, editionPrinted={"text": line})))

    def test_null_printed_edition(self):
        entry = {"edition": "2026", "flags": ["edition-printed-differs"], "editionPrinted": None}
        self.assertIsNone(edition_interval(entry))

    def test_each_volume_uses_its_own_edition(self):
        entry = {"edition": "1989", "flags": ["edition-printed-differs"],
                 "editionPrinted": {"text": "March 2010"}}
        self.assertIsNone(edition_interval(dict(entry, title="Nursery Manual, volumes 1–7")))
        self.assertIsNone(edition_interval(dict(entry, file="Nursery Manual, vols. 1-7.pdf")))
        self.assertEqual(edition_interval(dict(entry, title="Nursery Manual, Volume 7")),
                         (date(2010, 3, 1), date(2010, 3, 31)))
        self.assertEqual(edition_interval(dict(entry, title="Nursery Manual, Volume 4",
                                               editionPrinted={"text": "1989"})),
                         (date(1989, 1, 1), date(1989, 12, 31)))

    def test_review_window_uses_earliest_possible_day(self):
        today = date(2026, 12, 5)
        for edition, due in (("2021", True), ("2022", False),
                             ("2021-12", True), ("2022-01", False),
                             ("2021-12-04", True), ("2021-12-05", False),
                             ("2021-12-06", False), (None, True)):
            with self.subTest(edition=edition):
                self.assertEqual(is_review_due(edition_interval({"edition": edition}), today), due)
        self.assertFalse(is_review_due(edition_interval({"edition": "2019-02-28"}), date(2024, 2, 29)))

    def test_numeric_cfr_printed_date(self):
        entry = {"file": "47 CFR Part 15.pdf", "edition": "2026", "flags": ["edition-printed-differs"],
                 "editionPrinted": {"text": "10–1–25 Edition"}}
        self.assertEqual(edition_interval(entry), (date(2025, 10, 1), date(2025, 10, 1)))

    def test_every_content_date_has_valid_date_or_reason_and_paged_evidence(self):
        self.assertTrue(CONTENT_DATES)
        for digest, record in CONTENT_DATES.items():
            with self.subTest(digest=digest):
                self.assertRegex(digest, r"\A[a-f0-9]{64}\Z")
                self.assertTrue(record["file"].strip())
                self.assertTrue(record["evidence"].strip())
                pages = record["pages"]
                self.assertIsInstance(pages, list)
                self.assertTrue(pages)
                for page in pages:
                    self.assertIs(type(page), int)
                    self.assertGreaterEqual(page, 1)
                value = record["date"]
                expected = None
                if value is None:
                    self.assertTrue(record["reason"].strip())
                else:
                    self.assertRegex(value, r"\A[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?\Z")
                    expected = date_bounds(*value.split("-"))
                    self.assertIsNotNone(expected, "content date is not a calendar date")
                entry = {"file": record["file"], "edition": "2025", "sha256": digest}
                self.assertEqual(edition_interval(entry), expected)
                self.assertEqual(edition_interval(dict(entry, sha256="different-copy")), date_bounds(2025))

    def test_corrected_register_editions(self):
        path = HERE.parent / "kit" / "sources.json"
        entries = {row["id"]: row for row in json.loads(path.read_text(encoding="utf-8"))["entries"]}
        corrections = {
            "lib-f0531-797a29c5605a": ("Wood-Frame House Construction", (1955, 2)),
            "lib-gf-usda-container-tree-nursery-manual-93b6bed4b29c": (
                "The Container Tree Nursery Manual, Volume Seven", (2010, 3)),
            "lib-f0384-802ee309d0e1": ("Flood Fight Handbook", (2022,)),
            "lib-f0732-a3713255715a": ("Rocks and Minerals of Pennsylvania", (2013, 4)),
            "lib-f0072-6743bfcbf6ed": ("Guidelines for the management of snakebites", (2016,)),
            "lib-f0167-a3a711d4fa13": ("Pediatric Surgery and Medicine", (2016,)),
            "lib-f0170-529f45c52452": ("Basic laboratory procedures in clinical bacteriology", (2003,)),
        }
        for key, (title, parts) in corrections.items():
            with self.subTest(entry=key):
                entry = entries[key]
                self.assertTrue(entry["title"].startswith(title))
                self.assertNotIn(entry["sha256"], CONTENT_DATES)
                self.assertEqual(edition_interval(entry), date_bounds(*parts))

    def test_date_resolves_equally_ranked_nondedicated_sources(self):
        rows = [self.candidate("older.pdf",2023,2),self.candidate("newer.pdf",2025,2)]
        self.assertEqual(choose_candidate(rows,self.today)[0]["file"],"newer.pdf")


if __name__ == "__main__":
    unittest.main()
