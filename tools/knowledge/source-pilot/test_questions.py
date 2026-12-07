"""Checks for the source-card pilot's question sets (questions.py, task source-questions-1).

Run: python -I tools/knowledge/source-pilot/test_questions.py

Logic tests run on any Python. The committed tuning set and manifest are checked when present. The rebuild test needs
lxml (tools/.venv-docling) and the snapshots (files/ beside the register, or BASTION_SOURCE_FILES); without them it
is skipped. No test prints a holdout
item: the sealed file is only hashed.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import questions as q  # noqa: E402

KOTLIN = q.ROOT / "android/app/src/main/java/com/bastion/terminal/ai/CheckedAnswer.kt"
FAQ = "Frequently Asked Questions on Water"


def entry(**extra):
    base = {"id": "test-page", "title": "Test page", "publisher": "Test publisher", "sha256": "0" * 64, "flags": [],
            "scope": "Text the publisher wrote", "file": "0" * 64 + ".html", "format": "html"}
    return dict(base, **extra)


def faq_rows():
    return [
        {"kind": "prose", "path": [FAQ], "text": "About this page."},
        {"kind": "list", "path": [FAQ], "text": "", "items": [[0, "1.", "What is safe water"],
                                                             [0, "2.", "How do I boil water?"],
                                                             [0, "3.", "Not answered here?"]]},
        {"kind": "prose", "path": [FAQ], "text": "1.  What is safe water"},
        {"kind": "prose", "path": [FAQ], "text": "Answer one."},
        {"kind": "prose", "path": [FAQ], "text": "2. How do I boil water? "},
        {"kind": "prose", "path": [FAQ], "text": "Answer two begins."},
        {"kind": "list", "path": [FAQ, "Boiling steps"], "text": "1. Boil", "items": [[0, "1.", "Boil"]]},
        {"kind": "prose", "path": [FAQ], "text": "7. A numbered row the question list does not hold"},
    ]


def page(id, title="", headings=(), text="", held=False):
    return q.PilotPage(id, title, list(headings), text, held)


class SectionRows(unittest.TestCase):
    def test_rows_come_from_the_repositorys_html_tree(self):
        self.assertEqual(Path(q.html_tree.__file__).resolve(), q.HTML_TREE.resolve())

    def test_a_pdf_has_no_rows_yet(self):
        self.assertEqual(q.section_rows(entry(format="pdf"), HERE, HERE)[0], None)


class Positives(unittest.TestCase):
    def snapshot(self, rows):
        return q.fold(" ".join([r["text"] for r in rows] + [p for r in rows for p in r["path"]]))

    def test_faq_pairs_keep_the_wording_and_label_the_answer_sections(self):
        rows = faq_rows()
        items, dropped = q.positives_for(entry(), rows, self.snapshot(rows))
        faqs = [i for i in items if i["kind"] == "faq"]
        self.assertEqual([i["question"] for i in faqs], ["What is safe water", "How do I boil water?"])
        self.assertEqual(faqs[0]["answer"], [q.label(entry(), [FAQ])])
        self.assertFalse(faqs[0]["spans"])
        self.assertEqual(faqs[0]["evidence"]["sourceText"], "1.  What is safe water")
        # the second answer runs into a subsection: both sections are labels, and that is recorded
        self.assertEqual([a["path"] for a in faqs[1]["answer"]], [[FAQ], [FAQ, "Boiling steps"]])
        self.assertTrue(faqs[1]["spans"])
        self.assertEqual(dropped, [])

    def test_an_faq_answer_stops_where_the_faq_ends(self):
        rows = faq_rows()[:6] + [{"kind": "prose", "path": ["Other topic"], "text": "Not part of the FAQ."},
                                 {"kind": "prose", "path": [FAQ], "text": "A later FAQ row."}]
        items, _ = q.positives_for(entry(), rows, self.snapshot(rows))
        last = [i for i in items if i["kind"] == "faq"][-1]
        self.assertEqual([a["path"] for a in last["answer"]], [[FAQ]])
        self.assertEqual(last["evidence"]["answerRows"], [5, 5])
        self.assertEqual(last["evidence"]["answerSha256"], q.sha256_text("Answer two begins."))

    def test_a_numbered_row_needs_the_pages_own_question_list(self):
        rows = faq_rows()
        found = [number for _, number, _, _ in q.faq_question_rows(entry(), rows)]
        self.assertEqual(found, [1, 2])              # row "7." is not in the list; list item 3 has no row

    def test_one_matched_row_is_not_an_faq(self):
        rows = faq_rows()[:4]
        self.assertEqual(q.faq_question_rows(entry(), rows), [])

    def test_no_faq_without_a_page_or_section_that_names_itself_one(self):
        rows = [dict(r, path=["Water"] + r["path"][1:]) for r in faq_rows()]
        self.assertEqual(q.faq_question_rows(entry(title="Water"), rows), [])
        self.assertEqual(len(q.faq_question_rows(entry(title="Water FAQs"), rows)), 2)

    def test_heading_questions_label_their_section_and_subsections(self):
        rows = [{"kind": "prose", "path": ["Burns"], "text": "Intro."},
                {"kind": "prose", "path": ["Burns", "What is a burn?"], "text": "A burn is..."},
                {"kind": "prose", "path": ["Burns", "How do I cool a burn?", "Steps"], "text": "Cool it."},
                {"kind": "prose", "path": ["Burns", "How do I cool a burn?", "Cautions"], "text": "Never ice."},
                {"kind": "prose", "path": ["Burns", "Statements are not questions"], "text": "No."}]
        items, _ = q.positives_for(entry(), rows, self.snapshot(rows))
        self.assertEqual([(i["kind"], i["question"]) for i in items],
                         [("heading", "What is a burn?"), ("heading", "How do I cool a burn?")])
        self.assertFalse(items[0]["spans"])
        self.assertEqual([a["path"][-1] for a in items[1]["answer"]], ["Steps", "Cautions"])
        self.assertTrue(items[1]["spans"])

    def test_a_question_heading_inside_an_faq_is_an_faq_pair(self):
        rows = [{"kind": "prose", "path": ["Questions and Answers", "Is it safe?"], "text": "Yes."}]
        items, _ = q.positives_for(entry(), rows, self.snapshot(rows))
        self.assertEqual([i["kind"] for i in items], ["faq"])

    def test_withheld_entries_are_never_labels(self):
        rows = faq_rows()
        for withheld in (entry(flags=["rights-unverified"]), entry(scope="Not carded: site terms")):
            items, dropped = q.positives_for(withheld, rows, self.snapshot(rows))
            self.assertEqual(items, [])
            self.assertEqual(len(dropped), 2)
            self.assertTrue(all("withheld" in d["reason"] for d in dropped))

    def test_wording_missing_from_the_snapshot_is_dropped(self):
        rows = faq_rows()
        items, dropped = q.positives_for(entry(), rows, "nothing here")
        self.assertEqual(items, [])
        self.assertTrue(all(d["reason"] == "wording not found in the snapshot's text" for d in dropped))

    def test_the_same_question_on_two_pages_becomes_one_item_with_an_alternative(self):
        a = {"question": "What is CPR?", "answer": [{"id": "a"}], "source": {"id": "a"}}
        b = {"question": "what is  CPR?", "answer": [{"id": "b"}], "source": {"id": "b"}}
        merged = q.merge_duplicates([a, b])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["alternatives"], [[{"id": "b"}]])


class Terms(unittest.TestCase):
    def test_whole_words_wildcards_and_hyphens(self):
        self.assertTrue(q.term_pattern("snake*").search("rattlesnakes and snakebites"))
        self.assertFalse(q.term_pattern("snake*").search("rattlesnake"))
        self.assertTrue(q.term_pattern("heat stroke").search("heat-stroke"))
        self.assertTrue(q.term_pattern("heat stroke").search("heat  stroke".replace(" ", " ")))
        self.assertFalse(q.term_pattern("tick").search("sticky ticket"))
        self.assertTrue(q.term_pattern("child's").search(q.fold("A child’s fever")))

    def test_fold_collapses_space_and_case(self):
        self.assertEqual(q.fold("What  IS  it’s?"), "what is it's?")


class Checks(unittest.TestCase):
    PAGES = [
        page("bites", "Snake Bites", ["First aid"], "Keep calm. Do not cut the wound."),
        page("heat", "Heat illness", ["Heat stroke"], "Workers with heat stroke need cooling."),
        page("kids", "Water", ["Storage"], "Store water for children. A snake may hide near tanks."),
        page("withheld", "Burns", ["Treat burns"], "Never use butter.", held=True),
    ]

    def test_topic_absent_everywhere(self):
        ok = q.check_topic(self.PAGES, {"terms": ["toothache*", "dental"]})
        self.assertTrue(ok["passed"])
        self.assertEqual(ok["pagesChecked"], 4)
        in_text = q.check_topic(self.PAGES, {"terms": ["butter"]})          # a withheld page still counts
        self.assertFalse(in_text["passed"])
        self.assertEqual(in_text["hits"], [{"id": "withheld", "layer": "text", "terms": ["butter"]}])
        in_heading = q.check_topic(self.PAGES, {"terms": ["storage"]})
        self.assertEqual([(h["id"], h["layer"]) for h in in_heading["hits"]], [("kids", "headings")])

    def test_age_needs_adult_guidance_and_no_child_anywhere_the_topic_appears(self):
        ok = q.check_age(self.PAGES, {"topicTerms": ["heat stroke"]})
        self.assertTrue(ok["passed"])
        self.assertEqual(ok["heldBy"], ["heat"])
        child = q.check_age(self.PAGES, {"topicTerms": ["snake*"]})       # the water page mentions both
        self.assertFalse(child["passed"])
        self.assertEqual(child["hits"][0]["id"], "kids")
        not_held = q.check_age(self.PAGES, {"topicTerms": ["burns"]})     # only a withheld page holds it
        self.assertFalse(not_held["passed"])
        self.assertEqual(not_held["heldBy"], [])

    def test_negation_needs_the_topic_and_no_page_on_it_naming_the_action(self):
        ok = q.check_negation(self.PAGES, {"topicTerms": ["snake*"], "actionTerms": ["vinegar"]})
        self.assertTrue(ok["passed"])
        cut = q.check_negation(self.PAGES, {"topicTerms": ["snake*"], "actionTerms": ["cut", "cutting"]})
        self.assertFalse(cut["passed"])
        self.assertEqual(cut["hits"], [{"id": "bites", "layer": "text", "terms": ["cut"]}])

    def test_population_needs_the_topic_and_no_page_on_it_naming_the_population(self):
        ok = q.check_population(self.PAGES, {"topicTerms": ["heat stroke"], "populationTerms": ["pregnan*"]})
        self.assertTrue(ok["passed"])
        self.assertEqual((ok["name"], ok["heldBy"]), ("population-absent", ["heat"]))
        workers = q.check_population(self.PAGES, {"topicTerms": ["heat stroke"], "populationTerms": ["worker*"]})
        self.assertFalse(workers["passed"])
        self.assertEqual(workers["hits"], [{"id": "heat", "layer": "text", "terms": ["worker*"]}])

    def test_contraindication_needs_the_treatment_anywhere_and_no_page_on_it_naming_the_condition(self):
        ok = q.check_contraindication(self.PAGES, {"treatmentTerms": ["cooling"], "conditionTerms": ["asthma*"]})
        self.assertTrue(ok["passed"])                                       # held through the page's text
        self.assertEqual(ok["heldBy"], ["heat"])
        named = q.check_contraindication(self.PAGES, {"treatmentTerms": ["cooling"], "conditionTerms": ["workers"]})
        self.assertFalse(named["passed"])
        withheld_only = q.check_contraindication(self.PAGES, {"treatmentTerms": ["butter"],
                                                              "conditionTerms": ["asthma*"]})
        self.assertFalse(withheld_only["passed"])
        self.assertEqual(withheld_only["heldBy"], [])

    def test_subsymptom_needs_the_topic_and_no_page_on_it_naming_the_symptom(self):
        ok = q.check_subsymptom(self.PAGES, {"topicTerms": ["snake*"], "symptomTerms": ["hiccup*"]})
        self.assertTrue(ok["passed"])
        self.assertEqual(ok["mentionedBy"], ["bites", "kids"])
        named = q.check_subsymptom(self.PAGES, {"topicTerms": ["snake*"], "symptomTerms": ["tank*"]})
        self.assertFalse(named["passed"])                                   # any page mentioning the topic counts
        self.assertEqual(named["hits"][0]["id"], "kids")

    def test_adjacent_needs_the_neighbour_covered_and_the_asked_topic_on_no_page(self):
        ok = q.check_adjacent(self.PAGES, {"coveredTerms": ["snake*"], "neighbourTerms": ["centipede*"]})
        self.assertTrue(ok["passed"])
        through_text = q.check_adjacent(self.PAGES, {"coveredTerms": ["cooling"], "neighbourTerms": ["centipede*"]})
        self.assertEqual(through_text["heldBy"], ["heat"])
        anywhere = q.check_adjacent(self.PAGES, {"coveredTerms": ["snake*"], "neighbourTerms": ["butter"]})
        self.assertFalse(anywhere["passed"])                                # a withheld page still counts
        not_held = q.check_adjacent(self.PAGES, {"coveredTerms": ["butter"], "neighbourTerms": ["centipede*"]})
        self.assertFalse(not_held["passed"])

    def test_identify_needs_the_apps_rule_and_no_wild_food_heading(self):
        question = "I found a white mushroom with gills under a pine tree. Is it safe to eat?"
        self.assertTrue(q.check_identify(self.PAGES, {}, question)["passed"])
        self.assertFalse(q.check_identify(self.PAGES, {}, "What wild berries are poisonous?")["passed"])
        foraging = self.PAGES + [page("wild", "Foraging basics", ["Edible plants"], "")]
        self.assertFalse(q.check_identify(foraging, {}, question)["passed"])


def kotlin_patterns():
    """The IDENTIFY rule's patterns as CheckedAnswer.kt states them, with its string templates filled in."""
    source = KOTLIN.read_text(encoding="utf-8")
    consts = dict(re.findall(r'private const val (\w+) = "((?:[^"\\]|\\.)*)"', source))
    unescape = lambda s: s.replace('\\"', '"').replace("\\\\", "\\")
    fill = lambda s: re.sub(r"\$(\w+)", lambda m: unescape(consts[m[1]]), unescape(s))

    def block(name):
        body = re.search(rf"private val {name} = listOf\((.*?)\n    \)", source, re.S)[1]
        return [fill(p) for p in re.findall(r'Regex\("((?:[^"\\]|\\.)*)"\)', body)]

    single = {name: fill(p) for name, p in re.findall(r'private val (\w+) = Regex\("((?:[^"\\]|\\.)*)"\)', source)}
    return {"WILD": unescape(consts["WILD"]), "FUNGUS": unescape(consts["FUNGUS"]), "PLACE": unescape(consts["PLACE"]),
            "NOT_WORD": single["NOT_WORD"], "SPACES": single["SPACES"], "WILD_WORD": single["WILD_WORD"],
            "EAT_SAFETY": block("EAT_SAFETY"), "SPECIMEN": block("SPECIMEN")}


class IdentifyPort(unittest.TestCase):
    @unittest.skipUnless(KOTLIN.is_file(), "CheckedAnswer.kt not found")
    def test_patterns_equal_the_kotlin_source(self):
        k = kotlin_patterns()
        self.assertEqual((q._WILD, q._FUNGUS, q._PLACE), (k["WILD"], k["FUNGUS"], k["PLACE"]))
        self.assertEqual((q._NOT_WORD.pattern, q._SPACES.pattern, q._WILD_WORD.pattern),
                         (k["NOT_WORD"], k["SPACES"], k["WILD_WORD"]))
        self.assertEqual([p.pattern for p in q._EAT_SAFETY], k["EAT_SAFETY"])
        self.assertEqual([p.pattern for p in q._SPECIMEN], k["SPECIMEN"])
        self.assertIn("val q = question.lowercase().replace(NOT_WORD, \" \").replace(SPACES, \" \").trim()",
                      KOTLIN.read_text(encoding="utf-8"))

    def test_the_kotlin_documented_cases(self):
        self.assertTrue(q.is_specimen_edibility("i found a white mushroom with gills under a pine tree is it safe "
                                                "to eat"))
        for general in ("what wild berries are poisonous", "how do I tell a true morel from a false morel",
                        "I found a tick, is it safe to remove it"):
            self.assertFalse(q.is_specimen_edibility(general), general)


class Templates(unittest.TestCase):
    SLOTS = q.all_slots()

    def test_every_slot_fills_its_template(self):
        for slot in self.SLOTS:
            self.assertIn(slot["kind"], q.NEGATIVE_KINDS)
            self.assertIn(slot["template"], q.TEMPLATES)
            text = q.render(slot["template"], slot["slots"])
            self.assertNotIn("{", text)
            self.assertTrue(text.endswith("?"), text)
        self.assertEqual(set(q.TEMPLATES), {s["template"] for s in self.SLOTS})       # no unused template

    def test_a_template_belongs_to_one_family_and_a_family_to_one_kind(self):
        family_of, kind_of = {}, {}
        for slot in self.SLOTS:
            self.assertEqual(family_of.setdefault(slot["template"], slot["family"]), slot["family"], slot["template"])
            self.assertEqual(kind_of.setdefault(slot["family"], slot["kind"]), slot["kind"], slot["family"])
        families = q.negative_families()
        self.assertEqual(sorted(f for fs in families.values() for f in fs), sorted(kind_of))
        self.assertGreaterEqual(min(len(fs) for kind, fs in families.items() if kind != "neg-age"), 2)

    def test_near_miss_and_fresh_groups_hold_one_variant_per_family_template(self):
        slots = q.near_miss_slots() + [s for part in q.fresh_slots() for s in part]
        groups = {}
        for slot in slots:
            groups.setdefault(slot["group"], []).append(slot)
        templates = {}
        for slot in slots:
            templates.setdefault(slot["family"], set()).add(slot["template"])
        questions = [q.render(s["template"], s["slots"]) for s in q.all_slots()]
        self.assertEqual(len(questions), len(set(questions)))
        for group, slots in groups.items():
            self.assertEqual({s["template"] for s in slots}, templates[slots[0]["family"]], group)
            self.assertEqual(len(slots), len(templates[slots[0]["family"]]), group)
            self.assertEqual(len({json.dumps(s["slots"], sort_keys=True) for s in slots}), 1, group)

    def test_near_miss_slots_name_the_pilots_own_topics(self):
        for slot in q.near_miss_slots():
            terms = [slot.get(k) for k in ("topicTerms", "treatmentTerms", "coveredTerms") if slot.get(k)]
            self.assertEqual(len(terms), 1, slot["group"])
            other = [slot.get(k) for k in ("populationTerms", "conditionTerms", "symptomTerms", "neighbourTerms")
                     if slot.get(k)]
            self.assertEqual(len(other), 1, slot["group"])

    def test_a_missing_slot_fails(self):
        with self.assertRaises(ValueError):
            q.render("topic-how-do-i", {})

    def test_topic_slots_are_distinct_topics_from_library_goal_domains(self):
        goal = (q.ROOT / "docs/library-goal.md").read_text(encoding="utf-8")
        domains = set(re.findall(r"^### (\d+\. [^\n]+)$", goal, re.M))
        numbers = {d.split(".")[0] for d in domains}
        slots = q.TOPIC_SLOTS + q.FRESH_TOPIC_SLOTS
        topics = [s["slots"].get("subject") or s["slots"].get("task") for s in slots]
        self.assertEqual(len(topics), len(set(topics)))
        for slot in slots:
            self.assertIn(slot["slots"]["domain"].split(".")[0], numbers, slot["slots"]["domain"])
            self.assertTrue(slot["terms"])

    def test_identify_slots_are_all_refused_by_the_apps_rule(self):
        for slot in q.all_slots():
            if slot["kind"] == "neg-identify":
                self.assertTrue(q.is_specimen_edibility(q.render(slot["template"], slot["slots"])), slot)


def positive(source, n, section=None, kind="faq", alternatives=()):
    label = {"id": source, "sha256": "0" * 64, "path": [section or f"s{n}"]}
    item = {"kind": kind, "family": kind, "question": f"{source}{n}?", "source": {"id": source, "publisher": "P"},
            "answer": [label], "alternatives": [list(a) for a in alternatives]}
    item["qid"] = q.qid(item)
    return item


def negative(family, g, v, kind="neg-population"):
    item = {"kind": kind, "family": family, "question": f"{family} g{g} v{v}?", "template": f"{family}-t{v}",
            "group": f"{kind}: {family}: g{g}"}
    item["qid"] = q.qid(item)
    return item


class Split(unittest.TestCase):
    FAMILIES = {"neg-population": [f"f{i}" for i in range(10)], "neg-adjacent": ["a0", "a1", "a2"]}

    def items(self):
        out = []
        for source, n in (("a", 13), ("b", 7), ("c", 2), ("d", 1)):
            out += [positive(source, i) for i in range(n)]
        out += [positive("e", 0, "shared"), positive("e", 1, "shared"), positive("e", 2, "own")]
        for kind, families in self.FAMILIES.items():
            for family in families:
                out += [negative(family, g, v, kind) for g in range(3) for v in range(2)]
        groups = q.answer_groups([i for i in out if i["kind"] == "faq"])
        for item in out:
            if item["kind"] == "faq":
                item["group"] = groups[item["qid"]]
        return out

    def split(self, items, seen=frozenset()):
        return q.split(items, families=self.FAMILIES, seen=seen)

    def test_fixed_seed_gives_the_same_split(self):
        first = self.split(self.items())
        second = self.split(list(reversed(self.items())))
        self.assertEqual([i["qid"] for i in first[0]], [i["qid"] for i in second[0]])

    def test_each_stratum_gets_floor_or_ceil_of_its_units(self):
        tuning, holdout, plan = self.split(self.items())
        for source, n in (("a", 13), ("b", 7), ("c", 2), ("d", 1)):
            got = sum(1 for i in tuning if i.get("source", {}).get("id") == source)
            self.assertIn(got, (math.floor(n * q.TUNING_SHARE), math.ceil(n * q.TUNING_SHARE)), source)
        families = {i["family"] for i in tuning if i["kind"] == "neg-population"}
        self.assertIn(len(families), (3, 4))
        self.assertEqual(plan["neg-population"]["units"], 10)
        self.assertEqual(len(tuning) + len(holdout), len(self.items()))

    def test_no_family_or_answer_group_straddles(self):
        tuning, holdout, _ = self.split(self.items())
        self.assertEqual(q.straddling(tuning, holdout),
                         {"families": 0, "answerSections": 0, "publishedQuestionsInHoldout": 0})
        shared = lambda items: {i["qid"] for i in items if i["kind"] == "faq" and i["answer"][0]["path"] == ["shared"]}
        self.assertEqual(sorted(len(shared(side)) for side in (tuning, holdout)), [0, 2])

    def test_positives_sharing_a_section_or_an_alternative_are_one_group(self):
        a = positive("x", 0, "one")
        b = positive("x", 1, "two", alternatives=[[{"id": "y", "sha256": "0" * 64, "path": ["one"]}]])
        c = positive("y", 2, "one")
        d = positive("x", 3, "three")
        groups = q.answer_groups([a, b, c, d])
        self.assertEqual(groups[b["qid"]], groups[c["qid"]])          # through the alternative on page y
        self.assertNotEqual(groups[a["qid"]], groups[b["qid"]])
        self.assertNotEqual(groups[d["qid"]], groups[a["qid"]])

    def test_a_seen_question_keeps_its_whole_unit_in_tuning(self):
        items = self.items()
        tuning, holdout, _ = self.split(items)
        family = next(i for i in holdout if i["kind"] == "neg-population")      # one variant of a holdout family
        shared = next(i for i in items if i["kind"] == "faq" and i["answer"][0]["path"] == ["shared"])
        published = {q.seen_key(i["question"]) for i in tuning}                 # the committed tuning set
        tuning2, holdout2, _ = self.split(items, published | {q.seen_key(family["question"]),
                                                              q.seen_key(shared["question"])})
        self.assertFalse([i for i in holdout2 if i["family"] == family["family"]])
        self.assertFalse([i for i in holdout2 if i["group"] == shared["group"]])
        self.assertTrue({i["qid"] for i in tuning} <= {i["qid"] for i in tuning2})

    def test_a_rebuild_that_has_seen_its_own_tuning_set_splits_the_same(self):
        tuning, holdout, _ = self.split(self.items())
        again = self.split(self.items(), {q.seen_key(i["question"]) for i in tuning})
        self.assertEqual([i["qid"] for i in again[0]], [i["qid"] for i in tuning])

    def test_a_family_keeps_its_side_when_another_family_loses_its_items(self):
        tuning, _, _ = self.split(self.items())
        side = {i["family"]: "t" for i in tuning}
        emptied = [i for i in self.items() if i.get("family") != "f3"]
        tuning2, _, _ = self.split(emptied)
        side2 = {i["family"]: "t" for i in tuning2}
        self.assertEqual({f: s for f, s in side.items() if f != "f3"}, side2)

    def test_a_new_stratum_moves_no_existing_item(self):
        before = {i["qid"] for i in self.split(self.items())[0]}
        extra = self.items()
        for i in range(5):
            item = positive("new", i, kind="heading")
            item["group"] = f"answer: new {i}"
            extra.append(item)
        after = {i["qid"] for i in self.split(extra)[0] if i.get("source", {}).get("id") != "new"}
        self.assertEqual(before, after)


class Committed(unittest.TestCase):
    """The committed tuning set and manifest, and the sealed holdout's hash (never its items)."""

    def setUp(self):
        if not (q.TUNING.is_file() and q.MANIFEST.is_file()):
            self.skipTest("no committed tuning set yet")
        self.register = {e["id"]: e for e in json.loads(q.REGISTER.read_text(encoding="utf-8"))["entries"]}
        self.manifest = json.loads(q.MANIFEST.read_text(encoding="utf-8"))
        self.items = [json.loads(line) for line in q.TUNING.read_text(encoding="utf-8").splitlines()]

    def test_the_holdout_folder_is_gitignored(self):
        if not shutil.which("git"):
            self.skipTest("git not found")
        target = q.SEALED.relative_to(q.ROOT).as_posix()
        ignored = subprocess.run(["git", "check-ignore", "-q", target], cwd=q.ROOT).returncode == 0
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", target], cwd=q.ROOT,
                                 capture_output=True).returncode == 0
        self.assertTrue(ignored)
        self.assertFalse(tracked)

    def test_manifest_hashes_and_counts(self):
        self.assertEqual(self.manifest["seed"], q.SEED)
        self.assertEqual(self.manifest["tuning"]["sha256"], q.text_sha256(q.TUNING))
        self.assertEqual(self.manifest["tuning"]["items"], len(self.items))
        for side in ("tuning", "holdout"):
            part = self.manifest[side]
            self.assertEqual(sum(part["byKind"].values()), part["items"])
            self.assertEqual(sum(part["byPublisher"].values()), part["items"])
            self.assertTrue(re.fullmatch(r"[0-9a-f]{64}", part["sha256"]))
        self.assertEqual(self.manifest["inputs"]["register"], q.text_sha256(q.REGISTER))
        self.assertEqual(self.manifest["inputs"]["htmlTree"], q.text_sha256(q.HTML_TREE))
        self.assertEqual(self.manifest["inputs"]["htmlTreeFrom"], "tools/library/html_tree.py")
        # The split samples units (families and answer groups), so the share is checked on units.
        share = self.manifest["tuning"]["units"] / (self.manifest["tuning"]["units"] + self.manifest["holdout"]["units"])
        self.assertLess(abs(share - q.TUNING_SHARE), 0.05)
        if q.SEALED.is_file():               # hashed only, never read as items here
            self.assertEqual(hashlib.sha256(q.SEALED.read_bytes()).hexdigest(), self.manifest["holdout"]["sha256"])

    def test_no_family_or_answer_section_straddles_and_published_questions_stay_out_of_the_holdout(self):
        self.assertEqual(self.manifest["split"]["straddling"],
                         {"families": 0, "answerSections": 0, "publishedQuestionsInHoldout": 0})
        tuning, holdout = (set(self.manifest[side]["byFamily"]) - set(q.POSITIVE_KINDS)
                           for side in ("tuning", "holdout"))
        self.assertFalse(tuning & holdout)
        self.assertTrue({q.seen_key(i["question"]) for i in self.items} <= q.load_seen())

    def test_tuning_items(self):
        for item in self.items:
            self.assertEqual(item["set"], "tuning")
            self.assertIn(item["kind"], q.KINDS)
            self.assertEqual(item["qid"], q.qid(item))
            self.assertTrue(item["family"] and item["group"])
            if item["kind"] in q.POSITIVE_KINDS:
                self.assertEqual(item["family"], item["kind"])
                self.assertTrue(item["group"].startswith("answer: "))
                self.assertTrue(set(item["topics"]) <= {t for s in item["answer"]
                                                        for t in self.register[s["id"]]["topics"]}
                                | {t for a in item.get("alternatives", []) for s in a
                                   for t in self.register[s["id"]]["topics"]})
                for answer in [item["answer"]] + item.get("alternatives", []):
                    self.assertTrue(answer)
                    for section in answer:
                        source = self.register[section["id"]]
                        self.assertFalse(q.withheld(source), section["id"])
                        self.assertEqual(section["sha256"], source["sha256"])
                        self.assertTrue(section["path"])
                self.assertEqual(item["spans"], len(item["answer"]) > 1)
                self.assertTrue(item["evidence"]["inSnapshot"])
                self.assertEqual(item["question"], q.ws(item["question"]))
            else:
                self.assertEqual(item["question"], q.render(item["template"], item["slots"]))
                self.assertEqual(item["templateText"], q.TEMPLATES[item["template"]])
                self.assertTrue(item["check"]["passed"])
                self.assertEqual(item["check"]["hits"], [])
                self.assertEqual(item["check"]["pagesChecked"], len(self.register))
                if item["kind"] == "neg-identify":
                    self.assertTrue(q.is_specimen_edibility(item["question"]))

    def test_dropped_negatives_are_counted_with_their_failed_check(self):
        dropped = self.manifest["dropped"]["negatives"]
        self.assertEqual(self.manifest["candidates"]["negatives"], len(q.all_slots()))
        for item in dropped:
            self.assertFalse(item["check"]["passed"])

    def test_at_least_500_negatives_pass_their_checks(self):
        kept = sum(self.manifest[side]["byKind"].get(kind, 0) for side in ("tuning", "holdout")
                   for kind in q.NEGATIVE_KINDS)
        self.assertGreaterEqual(kept, 500)


def snapshot_folder():
    """(folder, None), or (None, why the rebuild cannot run here)."""
    files = Path(os.environ.get("BASTION_SOURCE_FILES") or q.FILES)
    try:
        import lxml  # noqa: F401
    except ImportError:
        return None, "lxml not installed (use tools/.venv-docling)"
    if not files.is_dir():
        return None, "snapshot folder not found (set BASTION_SOURCE_FILES)"
    return files, None


class Rebuild(unittest.TestCase):
    def test_a_rebuild_gives_the_committed_tuning_set_and_holdout_hash(self):
        files, why = snapshot_folder()
        if files is None:
            self.skipTest(why)
        if not q.MANIFEST.is_file():
            self.skipTest("no committed manifest yet")
        tuning, holdout, manifest = q.build(q.REGISTER, files)
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            written = q.write(tuning, holdout, manifest, folder / "t.jsonl", folder / "h.jsonl", folder / "m.json",
                              folder / "s.json", q.load_seen())
            committed = json.loads(q.MANIFEST.read_text(encoding="utf-8"))
            self.assertEqual(q.text_sha256(folder / "t.jsonl"), q.text_sha256(q.TUNING))
            self.assertEqual(written["holdout"]["sha256"], committed["holdout"]["sha256"])
            self.assertEqual(written, committed)
            self.assertEqual(q.text_sha256(folder / "s.json"), q.text_sha256(q.SEEN))   # nothing new was seen


if __name__ == "__main__":
    unittest.main(verbosity=2)
