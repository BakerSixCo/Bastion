"""Checks for the product matcher (matcher.py, task matcher-1).

Run: python -I tools/knowledge/source-pilot/test_matcher.py

Logic tests run on any Python with hand-made cards. The card-set tests need lxml (tools/.venv-docling) and the
snapshots (files/ beside the register, or BASTION_SOURCE_FILES); without them they are skipped. Nothing here reads the
sealed holdout.
"""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import matcher as mt  # noqa: E402
import measure  # noqa: E402

SHA = "1" * 64


def card(path, *rows, sha256=SHA):
    return {"id": " > ".join(path), "sha256": sha256, "path": list(path), "rows": [{"text": r} for r in rows]}


def section(path, sha256=SHA, page="a", title="Heat-related Illnesses", index=None):
    out = {"id": page, "sha256": sha256, "path": list(path), "title": title}
    if index is not None:
        out["indexPath"] = list(index)
    return out


class Cards(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.register = Path(self.folder.name) / "register.json"
        self.register.write_text(json.dumps({"entries": [{"id": "a", "sha256": SHA}]}), encoding="utf-8")

    def tearDown(self):
        self.folder.cleanup()

    def matcher(self, cards, sections=None, **parameters):
        sections = sections if sections is not None else [section(c["path"]) for c in cards]
        return mt.CardMatcher(cards, sections, register=self.register, **dict(mt.PARAMETERS, **parameters))

    def sid(self, *path):
        return ("a", SHA, tuple(path))

    def test_a_term_missing_from_the_card_means_abstain(self):
        m = self.matcher([card(["Heat stroke", "First aid"], "Move the person to a cool place. Call 911.")])
        self.assertEqual(m("first aid for heat stroke"), [self.sid("Heat stroke", "First aid")])
        self.assertEqual(m("first aid for heat stroke in a dog"), [])          # "dog" is on no card
        self.assertEqual(m("heat stroke while pregnant"), [])

    def test_plural_and_verb_endings_match(self):
        m = self.matcher([card(["Bee sting"], "Remove the stinger. Wash the area."),
                          card(["Poisonous berry"], "Do not eat a berry you cannot name."),
                          card(["Bleeding"], "Press hard on the wound until it stops.")])
        self.assertEqual(m("bee stings"), [self.sid("Bee sting")])
        self.assertEqual(m("poisonous berries"), [self.sid("Poisonous berry")])
        self.assertEqual(m("pressing on a bleeding wound"), [self.sid("Bleeding")])
        self.assertEqual(m("pressed wounds bleed"), [self.sid("Bleeding")])

    def test_one_edit_slack_only_for_a_long_word_no_card_holds(self):
        m = self.matcher([card(["Hypothermia"], "Warm the person slowly."), card(["Heat"], "Drink water.")])
        self.assertEqual(m("hypothermai"), [self.sid("Hypothermia")])          # a typo: no card holds it
        self.assertEqual(m("heap"), [])                                        # short: no slack
        self.assertFalse(mt.spelling_match("warm", "worm"))
        self.assertTrue(mt.spelling_match("hypothermai", "hypothermia"))

    def test_a_rejected_unit_is_never_listed(self):
        cards = [card(["Snake bites", "What to do"], "Keep still. Call 911.")]
        sections = [section(["Snake bites", "What to do"]),
                    section(["Snake bites", "Antivenom"])]                     # a unit the card builder rejected
        m = self.matcher(cards, sections)
        self.assertEqual(m("snake bites antivenom"), [])
        self.assertNotIn(self.sid("Snake bites", "Antivenom"), m("snake bites"))
        self.assertEqual(m("snake bites"), [self.sid("Snake bites", "What to do")])

    def test_at_most_five_candidates(self):
        cards = [card(["Burns", f"Burn kind {n}"], "Cool the burn with water.") for n in range(8)]
        listed = self.matcher(cards)("cool a burn with water")
        self.assertEqual(len(listed), 5)
        self.assertEqual(self.matcher(cards, limit=3)("burn"), [self.sid("Burns", f"Burn kind {n}") for n in range(3)])

    def test_a_card_needs_a_title_hit(self):
        m = self.matcher([card(["Acute Mountain Sickness"], "Go down. Do not climb at night in the park.")])
        self.assertEqual(m("can I go into the park at night?"), [])            # every term only in the text
        self.assertEqual(m("mountain sickness at night"), [self.sid("Acute Mountain Sickness")])

    def test_title_hits_rank_first(self):
        m = self.matcher([card(["Hypothermia"], "Shivering and cold skin. Frostbite may also occur."),
                          card(["Frostbite", "Signs"], "Cold, numb skin; hypothermia may also occur.")])
        self.assertEqual(m("frostbite cold skin"), [self.sid("Frostbite", "Signs")])
        self.assertEqual(m("hypothermia cold skin"), [self.sid("Hypothermia")])

    def test_the_matcher_reads_the_masked_path(self):
        cards = [card(["Snake bites", "Should I suck out the venom?"], "No. Keep still.")]
        masked = [section(cards[0]["path"], index=["Snake bites"])]
        self.assertEqual(self.matcher(cards)("should I suck out the venom?"),
                         [self.sid("Snake bites", "Should I suck out the venom?")])
        self.assertEqual(self.matcher(cards, masked)("suck out venom"), [])     # "suck" is only in the masked heading

    def test_a_question_of_function_words_lists_nothing(self):
        self.assertEqual(self.matcher([card(["Heat"], "What to do.")])("what should I do?"), [])

    def test_an_ask_lists_a_card_whose_text_lacks_the_words_only_with_its_rule(self):
        cards = [card(["Hypothermia", "Signs"], "Shivering, confusion, slurred speech.")]
        asks = {cards[0]["id"]: ["How can I tell if someone is getting too cold?"]}
        sid = self.sid("Hypothermia", "Signs")
        self.assertEqual(self.matcher(cards)("how to tell someone is too cold"), [])       # no asks: abstain
        title = self.matcher(cards, asks=asks, askRule="title")
        self.assertEqual(title("how to tell someone is too cold"), [])                      # no title hit
        self.assertEqual(title("signs someone is too cold"), [])                            # "signs" not in the ask
        cover = self.matcher(cards, asks=asks, askRule="cover", askCover=0.5)
        self.assertEqual(cover("how to tell someone is too cold"), [sid])                   # 3 of the ask's 4 terms
        self.assertEqual(cover("cold"), [])                                                 # 1 of 4: under half
        self.assertEqual(cover("someone too cold in a tent"), [])                           # "tent" is in no ask
        self.assertEqual(self.matcher(cards, asks=asks, askRule="title")("hypothermia signs"), [sid])

    def test_without_asks_the_ranking_is_unchanged(self):
        cards = [card(["Hypothermia"], "Shivering and cold skin. Frostbite may also occur."),
                 card(["Frostbite", "Signs"], "Cold, numb skin; hypothermia may also occur.")]
        for question in ("frostbite cold skin", "hypothermia cold skin", "cold skin"):
            self.assertEqual(self.matcher(cards)(question), self.matcher(cards, asks={})(question))

    def test_a_better_covered_ask_ranks_next_after_title_hits(self):
        cards = [card(["Cold", "Hypothermia"], "Shivering."), card(["Cold", "Frostbite"], "Numb skin.")]
        asks = {cards[0]["id"]: ["Why is my friend shivering so hard in the cold?"],
                cards[1]["id"]: ["Is shivering in the cold a sign of frostbite or worse?"]}
        m = self.matcher(cards, asks=asks, askRule="title")
        self.assertEqual(m("shivering hard in the cold"), [self.sid("Cold", "Hypothermia")])  # "hard": one ask
        self.assertEqual(m("shivering in the cold"), [self.sid("Cold", "Hypothermia"), self.sid("Cold", "Frostbite")])

    def test_masking_hides_an_ask_equal_to_the_masked_heading(self):
        cards = [card(["Snake bites", "Should I suck out the venom?"], "No. Keep still.")]
        asks = {cards[0]["id"]: ["Should I suck out the venom?", "Can I suck venom out of a bite?"]}
        masked = [section(cards[0]["path"], index=["Snake bites"])]
        m = self.matcher(cards, masked, asks=asks, askRule="cover", askCover=0.5)
        self.assertEqual(m("should I suck out the venom?"), [self.sid("Snake bites", "Should I suck out the venom?")])
        hidden = self.matcher(cards, masked, asks={cards[0]["id"]: asks[cards[0]["id"]][:1]}, askRule="cover")
        self.assertEqual(hidden("should I suck out the venom?"), [])

    def test_asks_for_uses_only_asks_written_for_the_cards_current_text_and_prompt(self):
        import asks as writer
        cards = [card(["Burns"], "Cool the burn."), card(["Bleeding"], "Press on the wound.")]
        records = [{"card": cards[0]["id"], "cardSha256": writer.card_input(cards[0])[1],
                    "promptSha256": writer.PROMPT_SHA256, "asks": [{"text": "How do I treat a burn?"}]},
                   {"card": cards[1]["id"], "cardSha256": "0" * 64, "promptSha256": writer.PROMPT_SHA256,
                    "asks": [{"text": "How do I stop bleeding?"}]}]
        path = Path(self.folder.name) / "asks.jsonl"          # an absolute path stands for itself
        path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
        self.assertEqual(mt.asks_for(cards, path), {cards[0]["id"]: ["How do I treat a burn?"]})

    # matcher-2: term rule options
    def test_the_vendored_stop_list_is_lucenes_snowball_file_read_as_lucene_reads_it(self):
        self.assertEqual(mt.questions.text_sha256(mt.STOP_FILE),
                         "c8d811c265112dc3e6c2f12bbc59af49f34c874be16436ca9ac7c56dd62a24f8")
        words = mt.snowball_words()
        self.assertTrue({"up", "out", "during", "both", "against", "don", "isn"} <= words)
        self.assertFalse({"us", "will", "may", "must", "get", "go"} & words)     # commented out in the file
        self.assertIn("can", words)                                         # from "can't", split like a question
        common = mt.snowball_words(common=True)
        self.assertEqual(common - words, {"also", "another", "back", "even", "ever", "every", "first", "five", "four",
                                          "get", "go", "goes", "high", "however", "just", "least", "less", "like",
                                          "long", "made", "make", "many", "never", "new", "now", "old", "one", "put",
                                          "said", "say", "says", "second", "see", "seen", "since", "still", "take",
                                          "three", "two", "way", "well", "whether"})       # its 42 commented words
        self.assertEqual(mt.stop_words(None), mt.FUNCTION_WORDS)
        self.assertEqual(mt.stop_words("snowball"), mt.FUNCTION_WORDS | words)
        with self.assertRaises(ValueError):
            mt.stop_words("smart")

    def test_a_stop_list_removes_its_words_before_the_all_terms_check(self):
        cards = [card(["Heat stroke", "First aid"], "Move the person to a cool place. Call 911.")]
        sid = self.sid("Heat stroke", "First aid")
        self.assertEqual(self.matcher(cards)("first aid for heat stroke while out"), [])   # "while", "out": content
        snowball = self.matcher(cards, stopList="snowball")
        self.assertEqual(snowball("first aid for heat stroke while out"), [sid])
        self.assertEqual(snowball("first aid for heat stroke in a dog"), [])               # "dog" is on no card
        self.assertEqual(snowball("get first aid for heat stroke"), [])                    # "get" is not on its list
        self.assertEqual(self.matcher(cards, stopList="snowball+common")("get first aid for heat stroke"), [sid])
        self.assertEqual(mt.terms_of("get up and go out", stop=mt.stop_words("snowball")), ["get", "go"])
        self.assertEqual(mt.terms_of("first aid", stop=mt.stop_words("snowball+common")), ["aid"])   # its hazard

    def common_cards(self):
        # On 4 cards: "person" 3, "shade" and "wound" 2, every other text word 1; the page title is on all 4.
        return [card(["Heat stroke"], "Move the person to shade. Cool the skin."),
                card(["Hypothermia"], "Warm the person slowly. Remove wet clothes."),
                card(["Bleeding"], "Press on the wound. Keep the person still in the shade."),
                card(["Dog bites"], "Wash a dog bite with soap. Cover the wound.")]

    def test_min_should_match_lets_only_common_terms_miss(self):
        cards = self.common_cards()
        heat, cold = self.sid("Heat stroke"), self.sid("Hypothermia")
        self.assertEqual(self.matcher(cards)("heat stroke person"), [heat])
        self.assertEqual(self.matcher(cards)("hypothermia in shade"), [])                 # matcher-1: every term
        m = self.matcher(cards, cutoff=0.5, slack=1)                                      # common: on 2 of 4 cards
        self.assertEqual(m("heat stroke person"), [heat])
        self.assertEqual(m("hypothermia in shade"), [cold])                               # "shade" common, missing
        self.assertEqual(m("bleeding in a dog"), [])                  # "dog": rare (1 of 4), not on the card
        self.assertEqual(m("heat stroke in a tent"), [])              # "tent": on no card, so rare
        self.assertEqual(m("hypothermia in shade with a wound"), [])  # two common terms miss, one may
        self.assertEqual(self.matcher(cards, cutoff=0.5, slack=2)("hypothermia in shade with a wound"), [cold])
        self.assertEqual(self.matcher(cards, cutoff=0.75, slack=1)("hypothermia in shade"), [])   # "shade" rare

    def test_min_should_match_keeps_the_title_hit_and_needs_a_rare_term_to_relax(self):
        cards = self.common_cards()
        m = self.matcher(cards, cutoff=0.25, slack=2)                 # every word on a card is common here
        self.assertEqual(m("hypothermia person"), [self.sid("Hypothermia")])
        self.assertEqual(m("hypothermia wound"), [])                  # all common: every term needed (conjunction)
        self.assertEqual(m("hypothermia wound tent"), [])             # "tent" (on no card) is rare and missing
        self.assertEqual(self.matcher(cards, cutoff=0.5, slack=2)("wash soap wound"), [])     # no title hit
        self.assertEqual(self.matcher(cards, cutoff=0.5, slack=2)("dog bites soap wound"), [self.sid("Dog bites")])

    def test_coord_ranks_fewer_missing_terms_first(self):
        cards = [card(["Cold", "Hypothermia"], "Shivering."),
                 card(["Cold"], "Shivering, frostbite and hypothermia in the cold.")]
        cards += [card([name], "frostbite") for name in ("Burns", "Bites", "Stings", "Rash")]   # 5 of 6: common
        question = "hypothermia cold shivering frostbite"            # the first card lacks "frostbite" only
        self.assertEqual(self.matcher(cards)(question), [self.sid("Cold")])
        coord = self.matcher(cards, cutoff=0.5, slack=1)
        self.assertEqual(coord(question), [self.sid("Cold"), self.sid("Cold", "Hypothermia")])
        flat = self.matcher(cards, cutoff=0.5, slack=1, coord=False)                      # two title hits first
        self.assertEqual(flat(question), [self.sid("Cold", "Hypothermia"), self.sid("Cold")])

    def test_an_ask_follows_the_same_term_rule(self):
        cards = self.common_cards()
        asks = {cards[1]["id"]: ["What do I do for someone who is too cold?"]}
        question = "someone too cold person"                         # "person": common, not in the ask
        self.assertEqual(self.matcher(cards, asks=asks, askRule="cover")(question), [])
        self.assertEqual(self.matcher(cards, asks=asks, askRule="cover", cutoff=0.5, slack=1)(question),
                         [self.sid("Hypothermia")])

    def test_stem(self):
        for word, out in (("berries", "berry"), ("stings", "sting"), ("bleeding", "bleed"), ("stopped", "stop"),
                          ("swelling", "swell"), ("stored", "stor"), ("store", "stor"), ("glasses", "glass")):
            self.assertEqual(mt.stem(word), out, word)


def snapshot_folder():
    files = Path(os.environ.get("BASTION_SOURCE_FILES") or mt.questions.FILES)
    try:
        import lxml  # noqa: F401
    except ImportError:
        return None, "lxml not installed (use tools/.venv-docling)"
    if not files.is_dir():
        return None, "snapshot folder not found (set BASTION_SOURCE_FILES)"
    return files, None


class CardSet(unittest.TestCase):
    """The real card set (built from the snapshots), against the committed protocol's pin."""

    @classmethod
    def setUpClass(cls):
        cls.files, why = snapshot_folder()
        if cls.files is None:
            raise unittest.SkipTest(why)
        cls.cards, cls.units = mt.build_cards(mt.questions.REGISTER, cls.files)

    def test_only_accepted_cards_are_listed(self):
        universe = mt.questions.section_universe(mt.questions.REGISTER, self.files)
        listable = mt.listable(mt.questions.REGISTER, self.files)
        self.assertLess(len(listable), len(universe))
        m = mt.factory(universe, files=self.files)
        for item in measure.load(mt.questions.TUNING):
            self.assertLessEqual(set(m(item["question"])), listable, item["qid"])
            self.assertLessEqual(len(m(item["question"])), mt.LIMIT)
        rejected = [s for s in universe if measure.section_id(s) not in listable]
        for s in rejected[:40]:            # its own heading path as the question: still never listed
            self.assertNotIn(measure.section_id(s), m(" ".join(s["path"])))

    def test_the_committed_protocol_pins_this_card_set(self):
        protocol = json.loads(measure.PROTOCOL.read_text(encoding="utf-8"))
        self.assertEqual(protocol["matcher"]["cards"], mt.cards_pin(mt.questions.REGISTER, self.files))


if __name__ == "__main__":
    unittest.main(verbosity=2)
