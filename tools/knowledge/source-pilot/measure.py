"""Candidate-list measures for the source-card pilot (task source-questions-1, hardened 12-07).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/measure.py --files <snapshot folder>

A matcher is made from the section universe by a factory, factory(sections) -> matcher, and maps a question to a
ranked list of section ids. A section id is (register id, sha256, heading path as a tuple), the identity questions.py
labels positives with. A section dict holds id, sha256, path (its identity), title (its page's register title) and,
in the masked variant, indexPath (the heading path the matcher may read in place of path). The phone lists the first
k candidates (the candidate limit, 5).

Per positive:
  recall@1           the first candidate is a section of an acceptable answer (the item's own, or the same
                     question's answer on another page);
  recall@k           every section of one acceptable answer is among the first k;
  inapplicable       candidates among the first k whose page's register topics share none of the item's topics (the
                     register topics of its answer pages), counted per positive;
  wrong above right  an inapplicable candidate ranked above the first right one (anywhere in the first k when no
                     right one is listed).
  carded             the item has an acceptable answer whose every section is listable (a card); recall among
                     carded positives measures the matcher, the carded share measures the card builder.
Per negative:
  false match        any candidate among the first k.
Masked heading: every positive whose question is a heading is scored again with that heading's text removed from
every section path the matcher reads; reported apart from the unmasked numbers.

Bounds are exact one-sided 95% binomial bounds (Clopper-Pearson) on units: a group (the variants of one slot, or
positives sharing an answer section) is one trial; it fails if any of its items fails, and is a hit only if every
item is. Reported per family and pooled; item counts are shown beside them without a bound.

The holdout is opened once, under a frozen protocol (protocol.json, written by --freeze and committed before anyone
opens the holdout): a set under .sealed/, or any file whose SHA-256 is the holdout's, is refused unless
--open-holdout and --protocol-sha256 <SHA-256 of protocol.json> are given, and every pin in it still holds (corpus,
build, scorer, the holdout file, the candidate limit, the matcher and its cards). The run then prints the preset
criteria with pass or fail.

The matcher shipped here is a trivial baseline (word overlap between the question and a section's page title and
heading path); its numbers are labelled "baseline, not the product matcher". Another matcher plugs in with
--matcher path/to/file.py:factory. A factory that takes register= and files= (keywords) gets the register and
snapshot folder given here; a module function listable(register, files) names the sections it can ever list (its
cards), for the carded measures. The product matcher (matcher.py, task matcher-1) is pinned by the protocol: its file,
factory, parameters and card set; the holdout opens only with that matcher.

Paraphrases (task asks-1): paraphrase.py writes lay paraphrases of the positives (tuning: tracked; holdout: sealed
beside the holdout, its SHA-256 in paraphrases-manifest.json). They are scored as positives of their own set and
reported apart from publisher wording. The protocol pins both files and the matcher's asks file (asks.py); the sealed
paraphrase file opens like the holdout, under the frozen protocol, with recall reported (not gated) and wrong above
right gated.
"""
from __future__ import annotations

import argparse
import datetime
import functools
import hashlib
import importlib.util
import inspect
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import questions  # noqa: E402

BASELINE = "baseline (title/heading word overlap), not the product matcher"
CONFIDENCE = 0.95
CANDIDATE_LIMIT = 5
PROTOCOL = HERE / "protocol.json"
SCORER_VERSION = ("source-questions-1 measure.py, hardened 2026-12-07; matcher pin and carded recall (matcher-1); "
                  "asks and paraphrase pins (asks-1)")
PRODUCT_MATCHER = HERE / "matcher.py"
PRODUCT_FACTORY = "factory"
PARAPHRASES = HERE / "paraphrases-manifest.json"     # paraphrase.py: the paraphrase sets' pins (task asks-1)
# Preset criteria (frozen into protocol.json; change only before the holdout is opened, by re-freezing).
MIN_CARDED_RECALL_AT_5 = 0.80    # pooled carded positive units, point estimate (the owner's 0.80, on listable answers)
MAX_FALSE_MATCH_UPPER95 = 0.01   # pooled negative units, one-sided 95% upper bound
MAX_WRONG_ABOVE_RIGHT_UNITS = 0  # pooled positive units, observed


def section_id(label):
    return (label["id"], label["sha256"], tuple(label["path"]))


def as_id(candidate):
    """A matcher's candidate as a section id (lists from JSON become tuples)."""
    return (candidate[0], candidate[1], tuple(candidate[2]))


def answers(item):
    """Every acceptable answer of a positive: its own, then the same question's answer on other pages."""
    return [item["answer"]] + list(item.get("alternatives") or [])


def ranked(matcher, question, k):
    return [as_id(c) for c in list(matcher(question))[:max(0, k)]]


# ---------------------------------------------------------------------------------------------------------------
# Per item

def right_rank(listed, item):
    """1-based rank of the first listed section that belongs to an acceptable answer, or None."""
    right = {section_id(s) for answer in answers(item) for s in answer}
    return next((rank for rank, sid in enumerate(listed, 1) if sid in right), None)


def whole_answer(listed, item):
    return any(all(section_id(s) in listed for s in answer) for answer in answers(item))


def inapplicable(sid, topics, page_topics):
    """A candidate whose page's register topics share none of the item's topics."""
    return not set(page_topics.get(sid[0], ())) & set(topics)


def unit_of(item):
    return item.get("group") or item["qid"]


def carded(item, listable=None):
    """The item has an acceptable answer whose every section the matcher can list (None: every section can be)."""
    return listable is None or any(all(section_id(s) in listable for s in answer) for answer in answers(item))


def score_positive(item, listed, page_topics, listable=None):
    rank = right_rank(listed, item)
    bad = [r for r, sid in enumerate(listed, 1) if inapplicable(sid, item.get("topics") or (), page_topics)]
    return {"qid": item["qid"], "kind": item["kind"], "family": item.get("family") or item["kind"],
            "group": unit_of(item), "listed": len(listed), "rank": rank, "hit1": rank == 1,
            "hitK": whole_answer(listed, item), "inapplicable": len(bad),
            "wrongAboveRight": any(r < (rank or len(listed) + 1) for r in bad), "carded": carded(item, listable)}


def score_negative(item, listed):
    return {"qid": item["qid"], "kind": item["kind"], "family": item.get("family") or item["kind"],
            "group": unit_of(item), "listed": len(listed), "falseMatch": bool(listed)}


def heading_question(item):
    return item["kind"] in questions.POSITIVE_KINDS and "headingPath" in (item.get("evidence") or {})


def masked(sections, question):
    """The sections with every heading equal to the question (folded) removed from the path the matcher reads."""
    hidden = questions.fold(question)
    out = []
    for section in sections:
        path = [p for p in section["path"] if questions.fold(p) != hidden]
        out.append(dict(section, indexPath=path) if len(path) != len(section["path"]) else section)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Bounds

def binomial_cdf(x, n, p):
    """P(X <= x) for X ~ Binomial(n, p)."""
    if p <= 0:
        return 1.0
    if p >= 1:
        return 1.0 if x >= n else 0.0
    total = 0.0
    for i in range(0, x + 1):
        total += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                          + i * math.log(p) + (n - i) * math.log1p(-p))
    return min(1.0, total)


def upper_bound(failures, n, confidence=CONFIDENCE):
    """Exact one-sided upper bound on a rate from `failures` of `n` (Clopper-Pearson), by bisection."""
    if failures >= n:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(100):
        mid = (low + high) / 2
        if binomial_cdf(failures, n, mid) > 1 - confidence:
            low = mid
        else:
            high = mid
    return high


def lower_bound(successes, n, confidence=CONFIDENCE):
    return 1.0 - upper_bound(n - successes, n, confidence)


def tally(rows, field, success):
    """One yes/no measure over items and units. success: a unit counts only if every item does, with a lower bound.
    Otherwise (a failure): a unit counts if any item does, with an upper bound."""
    units = {}
    for row in rows:
        units.setdefault(row["group"], []).append(bool(row[field]))
    count = sum((all if success else any)(values) for values in units.values())
    n = len(units)
    out = {"items": len(rows), "itemCount": sum(bool(r[field]) for r in rows), "units": n, "unitCount": count,
           "unitRate": count / n if n else None}
    if success:
        out["lower95"] = lower_bound(count, n) if n else None
    else:
        out["upper95"] = upper_bound(count, n) if n else None
    return out


def positive_summary(rows):
    counts = [r["inapplicable"] for r in rows]
    return {"recall1": tally(rows, "hit1", True), "recallK": tally(rows, "hitK", True),
            "wrongAboveRight": tally(rows, "wrongAboveRight", False),
            "inapplicable": {"items": len(rows), "candidates": sum(counts),
                             "perPositive": sum(counts) / len(rows) if rows else None,
                             "itemsWithAny": sum(1 for c in counts if c), "most": max(counts) if counts else None}}


def by(rows, field, summary):
    groups = {}
    for row in rows:
        groups.setdefault(row[field], []).append(row)
    return {name: summary(part) for name, part in sorted(groups.items())}


def negative_summary(rows):
    return {"falseMatch": tally(rows, "falseMatch", False)}


# ---------------------------------------------------------------------------------------------------------------
# Baseline matcher

STOPWORDS = set("""a an the and or but of to in on at for with by from as into onto about after before over under
than then so if is are was were be been being am do does did done doing have has had having it its it's this that these
those there here i me my mine we us our you your he him his she her they them their what when where who whom whose
why which how can could should would will shall may might must not no yes any some other more most such very just
also only own same too s t get gets got let""".split())
WORD = re.compile(r"[a-z0-9]+")


def words(text):
    out = set()
    for word in WORD.findall(questions.fold(text)):
        if word in STOPWORDS:
            continue
        if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.add(word)
    return out


class OverlapMatcher:
    """Lists sections sharing at least `min_overlap` content words with the question, most shared first (ties in
    register order). Words come from the section's page title (register) and heading path (indexPath if given)."""

    def __init__(self, sections, min_overlap=1):
        self.min_overlap = min_overlap
        self.sections = [(section_id(s), words(" ".join([s.get("title", "")] + list(s.get("indexPath", s["path"])))))
                         for s in sections]

    def __call__(self, question):
        asked = words(question)
        scored = [(len(asked & vocabulary), order, sid) for order, (sid, vocabulary) in enumerate(self.sections)]
        scored = [s for s in scored if s[0] >= self.min_overlap]
        return [sid for _, _, sid in sorted(scored, key=lambda s: (-s[0], s[1]))]


def baseline(min_overlap=1):
    return lambda sections: OverlapMatcher(sections, min_overlap)


def load_module(spec):
    """(module, factory name, file path) for "path/to/file.py:name"."""
    path, _, name = spec.rpartition(":")
    module_spec = importlib.util.spec_from_file_location("bastion_matcher", path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    return module, name, Path(path)


def load_factory(spec, register=None, files=None):
    """A matcher factory from "path/to/file.py:name"; returns (factory, file path, listable section ids or None).
    A factory taking register= and files= gets them; listable comes from the module's listable(register, files)."""
    module, name, path = load_module(spec)
    factory = getattr(module, name)
    accepts = inspect.signature(factory).parameters
    if register is not None and "register" in accepts and "files" in accepts:
        factory = functools.partial(factory, register=register, files=files)
    listable = getattr(module, "listable", None)
    return factory, path, (set(listable(register, files)) if listable and register is not None else None)


def matcher_pin(spec, register, files):
    """What the protocol pins of a matcher: its file's SHA-256, factory, parameters and card set."""
    module, name, path = load_module(spec)
    try:
        shown = path.resolve().relative_to(questions.ROOT).as_posix()
    except ValueError:
        shown = path.name
    pin = {"file": shown, "factory": name, "sha256": questions.text_sha256(path),
           "parameters": getattr(module, "PARAMETERS", None)}
    if hasattr(module, "cards_pin"):
        pin["cards"] = module.cards_pin(register, files)
    if hasattr(module, "asks_pin"):
        pin["asks"] = module.asks_pin()
    return pin


def product_pin(register=questions.REGISTER, files=questions.FILES):
    return matcher_pin(f"{PRODUCT_MATCHER}:{PRODUCT_FACTORY}", register, files)


# ---------------------------------------------------------------------------------------------------------------

def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_holdout(path, manifest_path=questions.MANIFEST):
    """A set under .sealed/, or any file holding the sealed holdout's bytes (a copy elsewhere is still the holdout)."""
    path = Path(path)
    if ".sealed" in path.resolve().parts:
        return True
    if Path(manifest_path).is_file():
        sealed = json.loads(Path(manifest_path).read_text(encoding="utf-8")).get("holdout", {}).get("sha256")
        return sealed is not None and file_sha256(path) == sealed
    return False


def load(path, open_holdout=False, manifest_path=questions.MANIFEST):
    path = Path(path)
    if is_holdout(path, manifest_path) and not open_holdout:
        raise PermissionError(f"{path.name} is the sealed holdout: it is opened once, for the pilot's measurement, "
                              "under the frozen protocol (--open-holdout --protocol-sha256)")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------------------------------------------------------
# The frozen protocol

class ProtocolError(Exception):
    pass


def corpus(register_path=questions.REGISTER):
    """What the sections and checks are made from: the register (each snapshot is checked against its SHA-256 when
    read), html_tree.py, its reviewed allowances and the pack.py checks it runs."""
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    parts = {"register": questions.text_sha256(register_path),
             "htmlTree": questions.text_sha256(questions.HTML_TREE),
             "htmlAllowances": questions.text_sha256(questions.HTML_TREE.parent / "html-allowances.json"),
             "pack": questions.text_sha256(questions.HTML_TREE.parent / "pack.py"),
             "snapshots": {entry["id"]: entry["sha256"] for entry in register["entries"]}}
    return dict(parts, sha256=questions.sha256_text(json.dumps(parts, sort_keys=True)))


def paraphrase_pins(manifest_path=PARAPHRASES, sealed_path=questions.SEALED):
    """The paraphrase sets' pins from paraphrase.py's manifest (None without one), checked against the files that are
    present: the tracked tuning paraphrases always, the sealed holdout paraphrases when this checkout holds them."""
    path = Path(manifest_path)
    if not path.is_file():
        return None
    manifest = json.loads(path.read_text(encoding="utf-8"))
    out = {"model": manifest.get("model"), "promptSha256": manifest.get("promptSha256")}
    tuning = manifest.get("tuning")
    if tuning:
        file = path.parent / tuning["file"]
        if not file.is_file() or questions.text_sha256(file) != tuning["sha256"]:
            raise ProtocolError("the tuning paraphrases are not the paraphrase manifest's: rewrite them first")
        out["tuning"] = {key: tuning[key] for key in ("file", "sha256", "kept", "units") if key in tuning}
    holdout = manifest.get("holdout")
    if holdout:
        sealed = Path(sealed_path).parent / holdout["file"]
        if sealed.is_file() and file_sha256(sealed) != holdout["sha256"]:
            raise ProtocolError("the sealed holdout paraphrases are not the paraphrase manifest's")
        out["holdout"] = {"file": holdout["file"], "sha256": holdout["sha256"]}
    return out


def view_on_recall(units):
    return ("0.80 (the owner's preset), applied to the point estimate over positive units whose labelled answer is "
            "wholly cards, so an empty menu fails it (0 of n), and so does an empty card set (no carded unit). It is "
            "not applied to all positives: on the tuning set 67 of 87 positive units are labelled in sections that are "
            "not cards (register scope 'only the on-topic FAQ items' on the NPS FAQ pages; FDA KI FAQ in-page links), "
            "which no card-only matcher can list (matcher-1 report). Headline recall over all "
            f"{units} positive units and the carded share are reported beside it, ungated. A miss is fail-safe (the "
            "phone shows 'No matching source found' and library results, never a wrong card), so recall is a "
            "usefulness floor; the safety criteria are the false-match bound and no inapplicable candidate above the "
            "right one. Publisher wording is the easy case, so 0.80 is a floor, not a target: masked-heading recall is "
            "reported beside it, ungated until independently written paraphrases exist. Change it only by re-freezing "
            "before the holdout is opened.")


def freeze(frozen_on, manifest_path=questions.MANIFEST, register_path=questions.REGISTER,
           tuning_path=questions.TUNING, sealed_path=questions.SEALED, seen_path=questions.SEEN, matcher=None,
           without_holdout=False, paraphrases_path=PARAPHRASES):
    """The protocol for the current build. Refuses when the files on disk are not the manifest's. matcher: the
    product matcher's pin (product_pin()). without_holdout: freeze where the sealed file is absent (a checkout that
    never held it): its pins come from the committed manifest and are checked against the file when it is opened;
    the protocol's bytes are the same either way. A sealed file that is present is always checked."""
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    if questions.text_sha256(tuning_path) != manifest["tuning"]["sha256"]:
        raise ProtocolError("the tuning set is not the manifest's: rebuild (questions.py) before freezing")
    absent = not Path(sealed_path).is_file()
    if (absent and not without_holdout) or (not absent and file_sha256(sealed_path) != manifest["holdout"]["sha256"]):
        raise ProtocolError("the sealed holdout is missing or not the manifest's: rebuild before freezing")
    if not matcher:
        raise ProtocolError("freezing needs the product matcher's pin (product_pin)")
    holdout = manifest["holdout"]
    positive_units = {f: c["units"] for f, c in holdout["byFamily"].items() if c["kind"] in questions.POSITIVE_KINDS}
    negative_units = {f: c["units"] for f, c in holdout["byFamily"].items() if c["kind"] in questions.NEGATIVE_KINDS}
    return {
        "task": "source-questions-1",
        "frozen": frozen_on,
        "about": "Frozen before the holdout is opened. measure.py opens the holdout only with --open-holdout and "
                 "--protocol-sha256 <SHA-256 of this file, LF line endings>, and only while every pin below holds. A "
                 "register update (more pages) is a rebuild and a reseal: questions.py, then measure.py --freeze, "
                 "then a commit; never a code change.",
        "corpus": corpus(register_path),
        "build": {"questions.py": questions.text_sha256(Path(questions.__file__)), "seed": questions.SEED,
                  "tuningShare": questions.TUNING_SHARE, "seen": questions.text_sha256(seen_path),
                  "plan": "Group split (questions.split): a negative family or a positive answer group never "
                          "straddles; strata are a family's kind and a positive group's kind and source page; each "
                          "stratum puts floor or ceil of 30% of its units in tuning (seeded order, fixed seed); a unit "
                          "holding a question from any committed tuning set (questions-seen.json) is always tuning."},
        "sets": {"tuning": {k: manifest["tuning"][k] for k in ("sha256", "items", "units")},
                 "holdout": {k: holdout[k] for k in ("sha256", "items", "units", "byKind", "byFamily")},
                 "paraphrases": paraphrase_pins(paraphrases_path, sealed_path)},
        "scorer": {"version": SCORER_VERSION, "measure.py": questions.text_sha256(Path(__file__))},
        "candidateLimit": CANDIDATE_LIMIT,
        "matcher": matcher,
        "measures": {
            "recall@1": "the first candidate is a section of an acceptable answer",
            "recall@5": "every section of one acceptable answer is among the first 5 candidates",
            "wrongAboveRight": "a candidate from a page whose register topics share none of the item's is ranked "
                               "above the first right one (anywhere in the first 5 when none is listed)",
            "inapplicable": "candidates in the first 5 from a page whose register topics share none of the item's",
            "maskedHeading": "heading-question positives scored with that heading removed from every indexed path",
            "carded": "a positive with an acceptable answer whose every section is a card of the pinned card set",
            "falseMatch": "a negative gets any candidate in the first 5",
            "paraphrases": "each positive's publisher question rewritten as lay paraphrases by another model family "
                           "from the question alone (paraphrase.py), scored as positives with the source's answer "
                           "and unit"},
        "boundRule": "Exact one-sided 95% binomial bound (Clopper-Pearson) on units: a group (the variants of one "
                     "slot, or positives sharing an answer section) is one trial; it fails if any of its items "
                     "fails, and is a recall hit only if all are. Per template family and pooled. 0 of n gives an "
                     "upper bound of 1 - 0.05^(1/n): under 1% needs 0 of at least 299.",
        "criteria": {
            "minCardedRecallAt5": {"bar": MIN_CARDED_RECALL_AT_5,
                                   "on": "pooled carded positive units, point estimate, publisher wording",
                                   "view": view_on_recall(sum(positive_units.values()))},
            "maxFalseMatchUpper95": {"bar": MAX_FALSE_MATCH_UPPER95, "on": "pooled negative units, upper bound",
                                     "why": "the release claim BASTION uses for automatic card matches (at most "
                                            "1% at 95%); the owner may set another bar for a pick-from-list menu "
                                            "before the holdout is opened"},
            "maxWrongAboveRightUnits": {"bar": MAX_WRONG_ABOVE_RIGHT_UNITS, "on": "pooled positive units, observed",
                                        "why": "the right card first and no wrong card above it (method trinity "
                                               "12-07); too few units for a bound, so the observed count is gated"},
            "paraphraseRecallAt5": {"bar": None, "on": "pooled carded paraphrase units, point estimate",
                                    "view": "reported apart from publisher wording (trinity 12-07), not gated: no "
                                            "preset bar exists for lay wording yet. Wrong above right is gated on the "
                                            "paraphrase set too (maxWrongAboveRightUnits)."}},
        "trials": {"positiveUnits": positive_units, "negativeUnits": negative_units,
                   "pooled": {"positive": sum(positive_units.values()), "negative": sum(negative_units.values())}},
        "claimScope": "the tested template families and pages, not all questions",
        "claimScopeDetail": "A claim covers only the holdout's families (sets.holdout.byFamily) in their templates' "
                            "wording, on the pilot pages pinned by corpus. Tuning-only families are not claimed. "
                            "Positives are the publishers' own wording.",
    }


def protocol_bytes(protocol):
    return json.dumps(protocol, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"


def check_protocol(given, set_path, register_path=questions.REGISTER, k=CANDIDATE_LIMIT, protocol_path=PROTOCOL,
                   matcher=None):
    """The frozen protocol, if the holdout may be opened under it; otherwise ProtocolError saying why. matcher: the
    pin (matcher_pin) of the matcher being run."""
    protocol_path = Path(protocol_path)
    if not given:
        raise ProtocolError("opening the holdout needs --protocol-sha256 (the SHA-256 of the committed protocol.json)")
    if not protocol_path.is_file():
        raise ProtocolError("protocol.json not found: freeze it (--freeze) and commit it before opening the holdout")
    if questions.text_sha256(protocol_path) != given.lower():
        raise ProtocolError("protocol.json's SHA-256 is not the one given: the protocol changed after it was frozen")
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    if protocol["corpus"]["sha256"] != corpus(register_path)["sha256"]:
        raise ProtocolError("the corpus (register, snapshots or html_tree) changed since the protocol was frozen")
    if protocol["build"]["questions.py"] != questions.text_sha256(Path(questions.__file__)):
        raise ProtocolError("questions.py changed since the protocol was frozen")
    if protocol["scorer"]["measure.py"] != questions.text_sha256(Path(__file__)):
        raise ProtocolError("the scorer (measure.py) changed since the protocol was frozen")
    allowed = {protocol["sets"]["holdout"]["sha256"]}
    sealed_paraphrases = (protocol["sets"].get("paraphrases") or {}).get("holdout")
    if sealed_paraphrases:
        allowed.add(sealed_paraphrases["sha256"])
    if file_sha256(set_path) not in allowed:
        raise ProtocolError("this file is not the holdout (or its paraphrases) the protocol froze")
    if k != protocol["candidateLimit"]:
        raise ProtocolError(f"the protocol's candidate limit is {protocol['candidateLimit']}, not {k}")
    pinned = protocol.get("matcher")
    if not pinned:
        raise ProtocolError("the protocol pins no matcher: re-freeze with the product matcher")
    if not matcher:
        raise ProtocolError(f"the protocol pins the matcher {pinned['file']}:{pinned['factory']}: run it (--matcher)")
    for part in ("sha256", "factory", "parameters", "cards", "asks"):
        if matcher.get(part) != pinned.get(part):
            raise ProtocolError(f"the matcher's {part} is not the one the protocol froze")
    return protocol


def is_paraphrase_set(set_path, protocol):
    sealed = (protocol["sets"].get("paraphrases") or {}).get("holdout")
    return bool(sealed) and file_sha256(set_path) == sealed["sha256"]


def verdict(result, protocol, paraphrases=False):
    """Each preset criterion: (name, value, bar, passed). paraphrases: the set is the sealed paraphrase set, whose
    recall is reported, not gated, and which holds no negatives."""
    criteria = protocol["criteria"]
    recall = result["positives"]["carded"]["recallK"]
    false = result["negatives"]["pooled"]["falseMatch"]
    wrong = result["positives"]["pooled"]["wrongAboveRight"]
    if paraphrases:
        return [("recall@5, pooled carded paraphrase units (reported, not gated)", recall["unitRate"], None, True),
                ("wrong above right, pooled paraphrase units (observed)", wrong["unitCount"],
                 criteria["maxWrongAboveRightUnits"]["bar"],
                 wrong["unitCount"] <= criteria["maxWrongAboveRightUnits"]["bar"])]
    return [("recall@5, pooled carded positive units (point estimate)", recall["unitRate"],
             criteria["minCardedRecallAt5"]["bar"], recall["unitRate"] is not None
             and recall["unitRate"] >= criteria["minCardedRecallAt5"]["bar"]),
            ("false match, pooled negative units (95% upper bound)", false["upper95"],
             criteria["maxFalseMatchUpper95"]["bar"], false["upper95"] is not None
             and false["upper95"] <= criteria["maxFalseMatchUpper95"]["bar"]),
            ("wrong above right, pooled positive units (observed)", wrong["unitCount"],
             criteria["maxWrongAboveRightUnits"]["bar"], wrong["unitCount"] <= criteria["maxWrongAboveRightUnits"]["bar"])]


def stale_labels(items, universe):
    """Answer sections that are not sections of the current html_tree rows (labels made from other rows)."""
    known = {section_id(s) for s in universe}
    return sorted({section_id(s) for item in items if item["kind"] in questions.POSITIVE_KINDS
                   for answer in answers(item) for s in answer} - known)


def page_topics_of(register_path):
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    return {entry["id"]: list(entry["topics"]) for entry in register["entries"]}


def evaluate(items, factory, sections, page_topics, k=CANDIDATE_LIMIT, listable=None):
    """listable: the section ids the matcher can ever list (its cards); None means every section."""
    matcher = factory(sections)
    positives, masked_rows, negatives = [], [], []
    for item in items:
        listed = ranked(matcher, item["question"], k)
        if item["kind"] in questions.POSITIVE_KINDS:
            positives.append(score_positive(item, listed, page_topics, listable))
            if heading_question(item):
                hidden = factory(masked(sections, item["question"]))
                masked_rows.append(score_positive(item, ranked(hidden, item["question"], k), page_topics, listable))
        else:
            negatives.append(score_negative(item, listed))
    inside = [row for row in positives if row["carded"]]
    return {"k": k, "paraphrases": sum(1 for item in items if "paraphrase" in item),
            "positives": {"pooled": positive_summary(positives), "byFamily": by(positives, "family",
                                                                                 positive_summary),
                          "carded": positive_summary(inside),
                          "cardedByFamily": by(inside, "family", positive_summary),
                          "cardedShare": tally(positives, "carded", True)},
            "masked": {"pooled": positive_summary(masked_rows), "byFamily": by(masked_rows, "family",
                                                                                positive_summary)},
            "negatives": {"pooled": negative_summary(negatives), "byKind": by(negatives, "kind", negative_summary),
                          "byFamily": by(negatives, "family", negative_summary)},
            "rows": {"positives": positives, "masked": masked_rows, "negatives": negatives}}


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def tally_text(t, name):
    side = "lower" if "lower95" in t else "upper"
    bound = t.get("lower95", t.get("upper95"))
    return (f"{name}: units {t['unitCount']}/{t['units']} = {pct(t['unitRate'])} (one-sided 95% {side} bound "
            f"{pct(bound)}); items {t['itemCount']}/{t['items']}")


def positive_lines(summary, k, indent):
    if not summary["recallK"]["items"]:
        return [indent + "no items"]
    inapp = summary["inapplicable"]
    return [indent + tally_text(summary["recall1"], "recall@1"),
            indent + tally_text(summary["recallK"], f"recall@{k}"),
            indent + tally_text(summary["wrongAboveRight"], "wrong above right"),
            indent + f"inapplicable candidates: {inapp['candidates']} over {inapp['items']} positives "
                     f"({inapp['perPositive']:.2f} per positive; {inapp['itemsWithAny']} with any; most "
                     f"{inapp['most']})"]


def report(result, label):
    k = result["k"]
    wording = "lay paraphrases" if result.get("paraphrases") else "publisher wording"
    lines = [f"{label}; candidate limit k = {k}", f"positives ({wording}), pooled:"]
    lines += positive_lines(result["positives"]["pooled"], k, "  ")
    for family, summary in result["positives"]["byFamily"].items():
        lines.append(f"  {family}:")
        lines += positive_lines(summary, k, "    ")
    share = result["positives"]["cardedShare"]
    lines.append(f"positives whose labelled answer is wholly cards: units {share['unitCount']}/{share['units']}, "
                 f"items {share['itemCount']}/{share['items']} (the others count as misses above: no card to list)")
    lines += positive_lines(result["positives"]["carded"], k, "  ")
    for family, summary in result["positives"]["cardedByFamily"].items():
        lines.append(f"  {family}:")
        lines += positive_lines(summary, k, "    ")
    lines.append("positives whose question is a heading, with that heading masked, pooled:")
    lines += positive_lines(result["masked"]["pooled"], k, "  ")
    lines.append("negatives, pooled:")
    lines.append("  " + tally_text(result["negatives"]["pooled"]["falseMatch"], "false match"))
    for name in ("byKind", "byFamily"):
        lines.append(f"  {name[2:].lower()}:")
        for part, summary in result["negatives"][name].items():
            lines.append("    " + tally_text(summary["falseMatch"], part))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", type=Path, default=questions.TUNING, help="question set (default: the tuning set)")
    parser.add_argument("--register", type=Path, default=questions.REGISTER)
    parser.add_argument("--files", type=Path, default=questions.FILES, help="snapshot folder")
    parser.add_argument("-k", type=int, default=CANDIDATE_LIMIT, help="candidates the phone lists (default 5)")
    parser.add_argument("--min-overlap", type=int, default=1, help="baseline: shared words needed to list a section")
    parser.add_argument("--matcher", help="another matcher: path/to/file.py:factory, factory(sections) -> matcher")
    parser.add_argument("--json", type=Path, help="write the full result (per item) here")
    parser.add_argument("--open-holdout", action="store_true", help="open the sealed holdout (once, for the pilot's "
                                                                    "measurement, under the frozen protocol)")
    parser.add_argument("--protocol-sha256", help="SHA-256 of the committed protocol.json (needed to open the holdout)")
    parser.add_argument("--protocol", type=Path, default=PROTOCOL)
    parser.add_argument("--freeze", action="store_true", help="write protocol.json for the current build and print "
                                                              "its SHA-256 (commit it before anyone opens the holdout)")
    parser.add_argument("--without-holdout", action="store_true", help="--freeze in a checkout without the sealed "
                                                                       "file: its pins come from the manifest")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    if args.freeze:
        try:
            protocol = freeze(datetime.date.today().isoformat(), register_path=args.register,
                              matcher=product_pin(args.register, args.files), without_holdout=args.without_holdout)
        except ProtocolError as error:
            print(f"measure: {error}", file=sys.stderr)
            return 2
        args.protocol.write_bytes(protocol_bytes(protocol))
        print(f"protocol {args.protocol.name}: sha256 {questions.text_sha256(args.protocol)}")
        if not questions.SEALED.is_file():
            print("the sealed holdout is not in this checkout: its pins are the manifest's, checked when it is opened")
        return 0
    protocol = None
    try:
        items = load(args.set, args.open_holdout)
        if is_holdout(args.set):
            if not args.protocol_sha256:
                raise ProtocolError("opening the holdout needs --protocol-sha256 (the SHA-256 of the committed "
                                    "protocol.json)")
            run_pin = matcher_pin(args.matcher, args.register, args.files) if args.matcher else None
            protocol = check_protocol(args.protocol_sha256, args.set, args.register, args.k, args.protocol, run_pin)
    except (PermissionError, ProtocolError) as error:
        print(f"measure: {error}", file=sys.stderr)
        return 2
    universe = questions.section_universe(args.register, args.files)
    stale = stale_labels(items, universe)
    if stale:
        print(f"measure: {len(stale)} answer section(s) are not in the current html_tree rows; rebuild the question "
              "set (questions.py) before measuring", file=sys.stderr)
        return 1
    listable = None
    if args.matcher:
        factory, path, listable = load_factory(args.matcher, args.register, args.files)
        label = f"matcher {path.name} (sha256 {questions.text_sha256(path)[:12]})"
    else:
        factory, label = baseline(args.min_overlap), f"{BASELINE}, min overlap {args.min_overlap}"
    result = evaluate(items, factory, universe, page_topics_of(args.register), args.k, listable)
    label += f"; {len(universe)} sections"
    print(report(result, label))
    if protocol:
        print(f"preset criteria (protocol frozen {protocol['frozen']}; claim scope: {protocol['claimScope']}):")
        for name, value, bar, passed in verdict(result, protocol, is_paraphrase_set(args.set, protocol)):
            shown = pct(value) if isinstance(value, float) else value
            print(f"  {'REPORTED' if bar is None else 'PASS' if passed else 'FAIL'} {name}: {shown}"
                  + ("" if bar is None else f" (bar {bar})"))
    if args.json:
        args.json.write_text(json.dumps(dict(result, matcher=label), indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
