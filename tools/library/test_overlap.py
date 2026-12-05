"""Regression tests for library overlap decisions and source evidence."""
from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from overlap import audit, classify_group, complete_groups, lexical_edges


class Dot:
    def __matmul__(self, other):
        return 0.91


class GroupTests(unittest.TestCase):
    def test_common_section_cannot_bridge_different_questions(self):
        edges = [("a","b",.92,["first","second"]), ("b","c",.89,["third","fourth"])]
        self.assertEqual(complete_groups({"a","b","c"}, edges), [["a","b"]])

    def test_candidates_need_two_terms_and_distinct_sources(self):
        records = {
            "a":{"doc":"docs/a.pdf","sha256":"a","path":[],"text":"junction insulation ferrule"},
            "b":{"doc":"docs/b.pdf","sha256":"b","path":[],"text":"junction insulation solder"},
            "c":{"doc":"docs/c.pdf","sha256":"c","path":[],"text":"junction crimp tool"},
            "d":{"doc":"docs/d.pdf","sha256":"a","path":[],"text":"junction insulation ferrule"},
        }
        edges = list(lexical_edges(records, {k:Dot() for k in records}, .83))
        self.assertEqual({(a,b) for a,b,_,_ in edges}, {("a","b"),("b","d")})


class CurrencyTests(unittest.TestCase):
    def setup_group(self, subject="first-aid", audience_b="clinician", *, age=2016, class_b=1):
        records = {
            "a":{"doc":"docs/a.pdf","sha256":"a","subject":subject,"setting":"field"},
            "b":{"doc":"docs/b.pdf","sha256":"b","subject":subject,"setting":"field"},
        }
        entries = {
            ("a.pdf","a"):{"audience":"clinician","edition":"2025","flags":[],
                           "subjects":[{"area":subject,"class":2}]},
            ("b.pdf","b"):{"audience":audience_b,"edition":str(age),"flags":[],
                           "subjects":[{"area":subject,"class":class_b}]},
        }
        return records, entries

    def classify(self, records, entries):
        return classify_group(["a","b"],records,entries,{},date(2026,12,4))

    def test_old_clinical_class_one_does_not_win(self):
        labels, pending = self.classify(*self.setup_group())
        self.assertEqual(labels, {"a":"current","b":"see-also"})
        self.assertEqual(pending["reason"], "medical_currency_review")

    def test_audience_mismatch_keeps_neutral(self):
        labels, pending = self.classify(*self.setup_group(audience_b="lay"))
        self.assertEqual(labels, {"a":"see-also","b":"see-also"})
        self.assertEqual(pending["reason"], "audience_setting_or_subject_unresolved")

    def test_two_current_dedicated_sources_do_not_get_a_silent_winner(self):
        records, entries = self.setup_group(age=2024)
        entries["a.pdf","a"]["subjects"][0]["class"] = 1
        labels, pending = self.classify(records,entries)
        self.assertEqual(set(labels.values()), {"see-also"})
        self.assertEqual(pending["reason"], "authority_unresolved")

    def test_only_explicit_outdating_gets_older_guidance_for_nonmedical(self):
        records, entries = self.setup_group(subject="land-navigation")
        entries["b.pdf","b"]["subjects"][0]["outdated"] = {"evidence":"Issuer named the replacement."}
        labels, pending = self.classify(records,entries)
        self.assertEqual(labels, {"a":"current","b":"older-guidance"})
        self.assertIsNone(pending)


class EvidenceTests(unittest.TestCase):
    def test_needs_both_passages_in_one_group(self):
        cases = {"cases":[{"card":"example","issue":"probe","sides":[
            {"phone":"docs/a.pdf","sha256":"a","anchor":"first evidence"},
            {"phone":"docs/b.pdf","sha256":"b","anchor":"second evidence"},
        ]}]}
        records = {
            "x":{"doc":"docs/a.pdf","sha256":"a","text":"First evidence appears."},
            "y":{"doc":"docs/b.pdf","sha256":"b","text":"Second evidence appears."}
        }
        self.assertEqual(audit(cases, records, [])[0]["result"], "different_groups")
        self.assertEqual(audit(cases, records, [["x","y"]])[0]["result"], "grouped")
        records["y"]["text"] = "Other evidence appears."
        self.assertEqual(audit(cases, records, [["x","y"]])[0]["result"], "passage_missing")


if __name__ == "__main__":
    unittest.main()
