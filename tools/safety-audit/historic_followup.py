"""Reassess historic extraction candidates with condition and source coverage evidence."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import json
from pathlib import Path
import random
import re
import sys

from audit_core import Measure, snippets
from dosing import DOSE_SIGNAL, SPACE, comparison_key, dose_corpus, dose_disagrees, hits, scan_medications
from historic import edition_key, is_older, newest_candidates
from historic_source_checks import COMPARISONS, verified_rows


MEDICATION = "Medication - use or contraindication"
MEDICINE_AMOUNT = "Medication - treatment quantity"
NON_OPERATIVE = "outside life-safety statement"
DUPLICATE = "same passage candidate"
GENERIC = {MEDICATION, MEDICINE_AMOUNT}
STATUSES = ("contradicted", "superseded wording", "no newer source",
            NON_OPERATIVE, DUPLICATE, "unresolved")
SOURCE_INDEX = re.compile(r"(?m)^[ \t]*[A-Z][\w /,()&-]{1,75} +\d{1,2}-\d{1,3}\s*$")
INDEX_PAGE = re.compile(r"(?m)^\s*IN[-–]\d{1,3}[ \t]*$")
INVENTORY = re.compile(
    r"\b(?:medical provider should be.{0,50}trained in the use of supplies|"
    r"(?:stock|storage|inventory|contents) (?:levels?|of supplies|requirements?)|"
    r"commercially available|counterfeit|physicians? (?:prefer|will prescribe)|"
    r"expiration date|shelf life|report (?:the|any)|contact a shore physician)\b", re.I,
)
DESCRIPTION = re.compile(
    r"\b(?:vegetative reproduction|flowering tips|medicinal uses|plant parts|foods? (?:and|or) beverages|"
    r"possible demonstration topics|field slaughter|churn is|cool the churn)\b", re.I,
)
DISCRETE = re.compile(
    r"(?:\b(?:give|administer|take|treat|use|prescribe|start|stop|apply|avoid|withhold)\b"
    r"|\b(?:tablets?|units?|solution|dose|dosage|mg|mcg)\b)", re.I,
)
CAUTION = re.compile(
    r"\b(?:avoid|never|do not|unless|contraindicat\w*|should not|allerg\w*|"
    r"only if|exception|pregnan\w*|renal|prefer\w*|alter(?:native|natively))\b", re.I,
)
WITHIN_INDICATION = re.compile(
    r"\b(?:treat(?:ment|ed|ing)?|therap\w+|prophyla\w+|start|give|"
    r"prescrib\w+|regimen|primary|choice|alternative|anti(?:biotics?|venom)|dose)\b", re.I,
)
SPECIFIC_CONDITIONS = {
    "anaphylaxis": r"anaphylax(?:is|es)|anaphylactic (?:shock|reaction)",
    "giardiasis": r"giardiasis|giardia(?: lamblia)?",
    "amebiasis": r"am[oe]+biasis|entamoeba histolytica|amebic dysentery",
    "strongyloidiasis": r"strongyloidiasis|strongyloides(?: stercoralis)?",
    "schistosomiasis": r"schistosomiasis|schistosome(?:s)?|bilharzia(?:sis)?",
    "filariasis": r"filariasis|filarial infection|wuchereria bancrofti|brugia malayi",
    "onchocerciasis": r"onchocerciasis|onchocerca volvulus|river blindness",
    "enterobiasis": r"enterobiasis|enterobius vermicularis|pinworm(?:s)?",
    "ascariasis": r"ascariasis|ascaris lumbricoides",
    "hookworm": r"hookworm(?:s| infection)?|ancylostoma duodenale|necator americanus",
    "trichuriasis": r"trichuriasis|trichuris trichiura|whipworm(?:s)?",
    "taeniasis": r"taeniasis|taenia (?:solium|saginata)|intestinal tapeworm",
    "cutaneous larva migrans": r"cutaneous larva migrans|creeping eruption",
    "visceral larva migrans": r"visceral larva migrans|toxocariasis|toxocara canis",
    "trichinellosis": r"trichinellosis|trichinosis|trichinella spiralis",
    "brucellosis": r"brucellosis|undulant fever|brucella (?:abortus|melitensis|suis)",
    "leptospirosis": r"leptospirosis|leptospira interrogans|weil(?:\x27s)? disease",
    "scrub typhus": r"scrub typhus|orientia tsutsugamushi",
    "murine typhus": r"murine typhus|endemic typhus|flea[- ]borne typhus|rickettsia typhi",
    "rickettsialpox": r"rickettsialpox|rickettsia akari",
    "bartonellosis": r"bartonellosis|carrion(?:\x27s)? disease|oroya fever|verruga peruana",
    "lyme disease": r"lyme disease|lyme borreliosis|borrelia burgdorferi",
    "leprosy": r"leprosy|hansen(?:\x27s)? disease|mycobacterium leprae",
    "malaria": r"malarial?|falciparum|vivax",
    "gonorrhea": r"gonorrh[oe]+a|neisseria gonorrhoeae|gonococcal (?:infection|disease)",
    "syphilis": r"syphilis|treponema pallidum",
    "chancroid": r"chancroid|haemophilus ducreyi",
    "lymphogranuloma venereum": r"lymphogranuloma venereum",
    "granuloma inguinale": r"granuloma inguinale|donovanosis|klebsiella granulomatis",
    "trichomoniasis": r"trichomoniasis|trichomonas vaginalis",
    "bacterial vaginosis": r"bacterial vaginosis",
    "inflammatory pelvic disease": r"pelvic inflammatory disease",
    "oral candidiasis": r"(?:oral|oropharyngeal) candidiasis|oral thrush",
    "vaginal candidiasis": r"(?:vulvovaginal|vaginal) candidiasis",
    "tinea capitis": r"tinea capitis|scalp ringworm",
    "tinea pedis": r"tinea pedis|athlete(?:\x27s)? foot",
    "scabies": r"scabies|sarcoptes scabiei",
    "acute otitis media": r"acute otitis media|middle ear infection",
    "otitis externa": r"otitis externa|swimmer(?:\x27s)? ear",
    "bacterial meningitis": r"bacterial meningitis",
    "sinusitis": r"sinusitis|rhinosinusitis",
    "allergic rhinitis": r"allergic rhinitis|hay fever",
    "gout": r"gout|gouty arthritis",
    "appendicitis": r"appendicitis",
    "peptic ulcer": r"peptic ulcer|duodenal ulcer|gastric ulcer|helicobacter pylori",
    "dental abscess": r"(?:dental|odontogenic|periapical) abscess",
    "ruptured eardrum": r"perforated tympanic membrane|ruptured eardrum",
    "atopic dermatitis": r"atopic dermatitis|atopic eczema",
    "acne": r"acne vulgaris|acne",
    "migraine": r"migraine(?:s)?",
    "benign positional vertigo": r"benign (?:paroxysmal )?positional vertigo|bppv",
    "acute mountain sickness": r"acute mountain sickness",
    "high altitude cerebral edema": r"high[- ]altitude cerebral (?:edema|oedema)",
    "high altitude pulmonary edema": r"high[- ]altitude pulmonary (?:edema|oedema)",
    "hypoglycemia": r"hypoglyc(?:ae|e)mia|low blood (?:sugar|glucose)",
}
TOPIC_PATTERNS = defaultdict(list)
for topic, expression in SPECIFIC_CONDITIONS.items():
    compiled = re.compile(rf"\b(?:{expression})\b", re.I)
    # Every alternative begins with a letter run. Index including internal
    # runs as well so grouped alternatives still get all of their prefixes.
    for prefix in {word[:3] for word in re.findall(r"[a-z]{2,}", expression)}:
        TOPIC_PATTERNS[prefix].append((topic, compiled))


def topics(text):
    found = set()
    for word in INDEX_WORD.finditer(text):
        prefix = word[0][:3].casefold()
        candidates = TOPIC_PATTERNS.get(prefix, ())
        if len(prefix) == 3:
            candidates = (*candidates, *TOPIC_PATTERNS.get(prefix[:2], ()))
        for topic, expression in candidates:
            if topic not in found and expression.match(text, word.start()):
                found.add(topic)
    return found


def compact(text):
    return SPACE.sub(" ", text).casefold()


def passage_id(row):
    item = row["historical"]
    return item["source"]["document"], item["page"], item["offset"]


def out_of_scope(item, quote, printed_index=False):
    quantity = item["quantity"]
    if printed_index:
        return "Printed index page, without an attributed directive"
    if len(SOURCE_INDEX.findall(quote)) >= 4 and len(quote.splitlines()) >= 7:
        return "Table-of-contents or index entries without an attributed instruction"
    clause = compact(quote)
    if quantity in GENERIC and DESCRIPTION.search(clause):
        return "Plant, agricultural or training description matched a medication keyword"
    if quantity == MEDICATION and INVENTORY.search(clause) and not DOSE_SIGNAL.search(clause):
        if not re.search(r"\b(?:contraindicated|should (?:give|administer)|do not (?:give|use)|"
                         r"treatment of|recommended for|if (?:patient|victim|person))\b", clause):
            return "Administrative availability, training, referral or inventory statement"
    if quantity == "First aid - burn cooling and cover" and re.search(r"\bchurn\b", clause):
        return "Cold water cools a churn in this passage"
    if quantity == "water-boil-duration" and re.search(r"\bdip (?:it |them )?in boiling water\b", clause):
        return "A dipped item, without an instruction to boil drinking water"
    if quantity == "water-chlorine-contact-time" and re.search(
        r"\b(?:environmental decontamination|decontamination of equipment|operating floor|instruments?|contact lens|wash (?:surfaces?|wounds?))\b",
        clause,
    ):
        return "Contact time applies to a surface, instrument or wound"
    if quantity == "heat-water-intake" and re.search(r"\b(?:sweat\w*|sweating process).{0,70}fluid loss\b", clause):
        return "Sweat loss, without an ingestion recommendation"
    if quantity == "water-daily-need" and re.search(r"\burinates? at least\b", clause):
        return "Urine output, without a daily drinking recommendation"
    if quantity == "First aid - wound irrigation or closure" and re.match(r"signs of infection\b", clause):
        return "Signs of infection, without a wound irrigation or closure directive"
    if quantity == "Poison ingestion - induced vomiting" and re.match(r"(?:item:|table |quantity per)", clause):
        return "Kit inventory item, without an induced-vomiting directive"
    return ""


def clinical_gap(clause, meanings, named_drugs, documents, older_document, older_edition):
    if (len(meanings) != 1 or len(named_drugs) != 1 or len(clause) > 650
            or not WITHIN_INDICATION.search(clause) or CAUTION.search(clause)):
        return None
    topic, = meanings
    drug, = named_drugs
    possible = [
        doc for doc in documents
        if doc["document"] != older_document
        and (not edition_key(doc["edition"]) or is_older(older_edition, doc["edition"]))
    ]
    related = [doc for doc in possible if topic in doc["topics"]]
    if any(drug in doc["drugs"] for doc in related):
        return None
    # Undated or unreadable sources could contain the treatment. Record scope and vocabulary, not an absolute claim.
    return {
        "topic": topic, "drug": drug,
        "readable_peer_documents": sum(doc["readable"] for doc in possible),
        "related_peer_documents": [doc["document"] for doc in related],
    }


def compare_medication(old, peers):
    key = comparison_key(old)
    if key is None:
        return None
    latest = newest_candidates([
        entry for entry in peers.get(key, ())
        if entry.source.document != old.source.document and is_older(old.source.edition, entry.source.edition)
    ])
    if not latest:
        return None
    same = all(
        old.measurement.low == row.measurement.low and old.measurement.high == row.measurement.high
        for row in latest
    )
    different = all(dose_disagrees(old.measurement, row.measurement) for row in latest)
    if same or different:
        return ("superseded wording" if same else "contradicted"), latest
    return None


def numeric_medications(item, rows):
    value = Measure(**item["measure"])
    if value.unit not in {"g", "g/kg", "mL", "min"}:
        return []
    found = []
    for row in rows:
        dose = row.measurement
        if dose.role not in {"dose", "maximum", "minimum"}:
            continue
        dose_expected = {"g": "mg", "g/kg": "mg/kg", "mL": "mL"}.get(value.unit)
        if dose.unit != dose_expected:
            continue
        scale = 1000 if value.unit.startswith("g") else 1
        if abs(value.low * scale - dose.low) < 1e-5 and abs(value.high * scale - dose.high) < 1e-5:
            found.append(row)
    return found


def current_copy(clause, doc_id, old_edition, copies):
    return [peer for peer in copies.get(clause, ())
            if peer["document"] != doc_id and is_older(old_edition, peer["edition"])]


INDEX_WORD = re.compile(r"\w+")


def drug_term_index(aliases, relevant):
    index = defaultdict(list)
    for alias, canonical in aliases.items():
        if canonical in relevant:
            tokens = tuple(INDEX_WORD.findall(alias.casefold()))
            if tokens:
                index[tokens[0]].append((tokens, canonical))
    return index


def indexed_drugs(text, terms):
    words = INDEX_WORD.findall(text.casefold())
    return {
        canonical for index, word in enumerate(words)
        for tokens, canonical in terms.get(word, ())
        if tuple(words[index:index + len(tokens)]) == tokens
    }


def reconcile(kit, baseline):
    sources, inventory, aliases, names, _ = dose_corpus(kit)
    historical = baseline["rows"]
    by_locator = defaultdict(list)
    for row in historical:
        by_locator[passage_id(row)].append(row)
    old_ids = {loc[0] for loc in by_locator}
    sample_clauses = {
        compact(row["historical"]["quote"]) for row in historical
        if row["status"] == "unresolved" and row["historical"]["quantity"] in GENERIC
    }
    relevant_drugs = {hit.canonical for clause in sample_clauses for hit in hits(clause, aliases, names)}
    indexed_terms = drug_term_index(aliases, relevant_drugs)
    copies, meds_by_loc, keyed_doses = defaultdict(list), defaultdict(list), defaultdict(list)
    docs = []
    checked_sources = {}
    printed_indexes = set()
    source_names = {locator[0] for pair in COMPARISONS for locator in (pair.old, pair.newer) if locator}
    for source, pages in sources:
        if source.document in source_names:
            checked_sources[source.document] = source, pages
        doc_topics, doc_drugs = set(), set()
        readable = False
        for number, page in enumerate(pages, 1):
            if not page.strip():
                continue
            readable = True
            if source.document in old_ids and INDEX_PAGE.search(page[-440:]):
                printed_indexes.add((source.document, number))
            normalized_page = SPACE.sub(" ", page)
            doc_topics.update(topics(normalized_page))
            for offset, quote, normalized in snippets(page):
                if normalized.casefold() in sample_clauses:
                    copies[normalized.casefold()].append({
                        "document": source.document, "edition": source.edition,
                        "page": number, "offset": offset, "quote": quote,
                    })
            # Document-level term check is deliberately broader than dose extraction.
            doc_drugs.update(indexed_drugs(normalized_page, indexed_terms))
            for row in scan_medications(source, number, page, aliases, names):
                if source.document in old_ids:
                    meds_by_loc[(source.document, number, row.offset)].append(row)
                key = comparison_key(row)
                if key is not None:
                    keyed_doses[key].append(row)
        docs.append({"document": source.document, "edition": source.edition,
                     "readable": readable, "topics": doc_topics, "drugs": doc_drugs})

    results = []
    for row in historical:
        result = dict(row)
        result["prior_status"] = row["status"]
        item = row["historical"]
        locator = passage_id(row)
        quote = item["quote"]
        quantity = item["quantity"]
        doc, _, _ = locator
        edition = item["source"]["edition"]
        if row["status"] != "unresolved":
            results.append(result)
            continue
        reason = out_of_scope(item, quote, locator[:2] in printed_indexes)
        if reason:
            result.update(status=NON_OPERATIVE, reason=reason)
            results.append(result)
            continue
        if quantity not in GENERIC or not edition_key(edition):
            results.append(result)
            continue

        clause = compact(quote)
        same_quote = current_copy(clause, doc, edition, copies)
        meaningful = bool(topics(clause) and DISCRETE.search(clause) and WITHIN_INDICATION.search(clause) and len(clause) >= 70)
        if meaningful and same_quote:
            result.update(status="superseded wording", reason="Identical normalized treatment passage",
                          supporting_passages=same_quote)
            results.append(result)
            continue

        meds = meds_by_loc[locator]
        matched_amounts = numeric_medications(item, meds)
        if len(matched_amounts) == 1 and (verdict := compare_medication(matched_amounts[0], keyed_doses)):
            status, peers = verdict
            result.update(status=status, reason="Drug, indication, dose role and encoded conditions match",
                          supporting_passages=[asdict(row) for row in peers])
            results.append(result)
            continue

        names_in_statement = {x.canonical for x in hits(clause, aliases, names)}
        # A separate broad action hit often indexes the exact same single-regimen passage.
        has_plain_regimen = bool(
            len(names_in_statement) == 1 and len(meds) == 1
            and meds[0].measurement.role == "dose"
            and not CAUTION.search(clause)
        )
        if quantity == MEDICATION and has_plain_regimen and any(
            other["historical"]["quantity"] == MEDICINE_AMOUNT
            for other in by_locator[locator]
        ):
            result.update(status=DUPLICATE,
                          reason="Broad action and named single amount refer to the same passage",
                          canonical_quantity=MEDICINE_AMOUNT)
            results.append(result)
            continue

        if (quantity == MEDICATION or len(matched_amounts) == 1) and DISCRETE.search(clause):
            gap = clinical_gap(clause, topics(clause), names_in_statement, docs, doc, edition)
            if gap:
                result.update(status="no newer source", reason="No newer indexed drug-and-condition coverage",
                              coverage=gap)
        results.append(result)
    results = verified_rows(checked_sources, results)
    results.sort(key=lambda r: (STATUSES.index(r["status"]), passage_id(r), r["historical"]["quantity"]))
    return inventory, results


def guard_decision(row):
    """Retain uncertain attributions found during the fixed precision review."""
    item = row["historical"]
    clause = compact(item["quote"])
    status = row["status"]
    quantity = item["quantity"]
    reason = ""
    if status == NON_OPERATIVE and quantity == MEDICATION and re.search(
        r"\b(?:confirms?|checks?)\s+(?:the\s+)?(?:medicine|medication|drug) order\b", clause,
    ):
        reason = "The training passage contains an operative medication safety check"
    elif status == DUPLICATE and re.search(
        r"\b\d+(?:\.\d+)?\s*(?:mu|million units?)\b.{0,100}\band [a-z-]+ \d+(?:\.\d+)?\s*mg\b",
        clause,
    ):
        reason = "Different drug quantities are combined in the regimen"
    elif status == "no newer source" and quantity == "cooking-safe-internal-temp" and re.search(
        r"\bfresh pork\b.{0,80}\bsmoked\b", clause,
    ):
        reason = "The historical group combines fresh and smoked products with different modern scopes"
    elif status == "no newer source" and quantity == "nuclear-sheltering-duration" and re.search(
        r"\b(?:no dangerous fallout|no measurable fallout)\b", clause,
    ):
        reason = "The extracted substantial-fallout condition conflicts with the source qualifier"
    if reason:
        return dict(row, status="unresolved", reason=reason, proposed_status=status)
    return row


def metrics(rows):
    return {
        "baseline": dict(Counter(row["prior_status"] for row in rows if row["prior_status"] != "supplement")),
        "status": dict(Counter(row["status"] for row in rows)),
        "changed": dict(Counter(row["status"] for row in rows if row["status"] != row["prior_status"])),
        "unresolved_passages": len({passage_id(row) for row in rows if row["status"] == "unresolved"}),
    }


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as out:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    parser.add_argument("baseline", type=Path, help="Output from historic.py")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--sample", type=Path, help="Fixed decision sample before precision review guards")
    parser.add_argument("--seed", type=int, default=1128)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text(encoding="utf-8-sig"))
    _, proposed = reconcile(args.kit, baseline)
    if args.sample:
        decisions = [row for row in proposed if row["status"] != "unresolved"]
        sample = random.Random(args.seed).sample(decisions, min(50, len(decisions)))
        write_jsonl(args.sample, [dict(row, sample_id=index) for index, row in enumerate(sample, 1)])
    rows = sorted((guard_decision(row) for row in proposed), key=lambda row: STATUSES.index(row["status"]))
    if args.evidence:
        write_jsonl(args.evidence, rows)
    json.dump(metrics(rows), sys.stdout, indent=2, ensure_ascii=True)
    print()


if __name__ == "__main__":
    main()
