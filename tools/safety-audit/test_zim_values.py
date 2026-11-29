"""Checks for bounded article discovery and date-scoped matching."""

import unittest
from types import SimpleNamespace

from audit import RULES
from audit_core import Evidence, Measure, Rule
from corpus import Source
from zim_quantity_queries import QUERIES
from zim_values import archive_candidates, archive_record, article_readings, latest_disagreements


def item(name, date, low, profile="like"):
    source = Source(name, date, "official", (), "fixture")
    return Evidence(source, 1, 1, 0, "Verbatim.", "example", (("setting",profile),),
                    Measure("min", low, low), True)


class ZimAuditTest(unittest.TestCase):
    def test_all_quantities_have_search_plan(self):
        self.assertEqual(set(QUERIES), {rule.quantity for rule in RULES})
        self.assertTrue(all(phrases and all(phrase.strip() for phrase in phrases)
                            for phrases in QUERIES.values()))

    def test_candidate_key_includes_archive_and_deduplicates_titles(self):
        one = SimpleNamespace(file="one.zim", path="Article")
        two = SimpleNamespace(file="two.zim", path="Article")
        mock = SimpleNamespace(
            open={"one.zim": one, "two.zim": two},
            title_lookup=lambda phrases, limit: [one],
            run_search=lambda source, file, phrase, limit: [source],
        )
        self.assertEqual(archive_candidates(mock, ("test","other"), 6), (one, two))

    def test_match_latest_kit_source_under_same_conditions(self):
        archive = item("x.zim::Source",None,3)
        old = item("old.pdf","2017",3)
        newer = item("new.pdf","2026",5)
        unlike = item("unlike.pdf","2026-02",3,"different")
        self.assertEqual(list(latest_disagreements([archive], [old,newer,unlike])),
                         [(archive,[newer])])

    def test_unresolved_or_overlapping_latest_peer_blocks_flag(self):
        archive = item("x.zim::Source",None,3)
        earlier = item("other.pdf","2018",5)
        peer = item("same.pdf","2026",3)
        differing = item("diff.pdf","2026-03",5)
        self.assertEqual(list(latest_disagreements([archive], [earlier,peer,differing])), [])

    def test_exact_decoded_article_extraction_span(self):
        text = "Header\n\nProcessing takes 4\r\n minutes."
        source = Source("archive.zim::Article",None,"official",(),"fixture")
        evidence, = list(article_readings(source,text,(Rule("time","processing",("duration",)),)))
        self.assertEqual(text[evidence.offset:evidence.offset+len(evidence.quote)], evidence.quote)
        self.assertEqual(evidence.measure.low,4)


    def test_pdf_record_keeps_page_and_html_record_uses_article_offset(self):
        text = "Processing takes 4 minutes."
        source = Source("archive.zim::path", None, "official", (), "fixture")
        evidence, = article_readings(
            source, text, (Rule("time", "processing", ("duration",)),), page=20,
        )
        locators = {source.document: {"format": "pdf", "path": "path"}}
        self.assertEqual(archive_record(evidence, locators)["page"], 20)
        locators[source.document]["format"] = "html"
        result = archive_record(evidence, locators)
        self.assertIsNone(result["page"])
        self.assertEqual(result["quote"], text)


if __name__ == "__main__":
    unittest.main()
