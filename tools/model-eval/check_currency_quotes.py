"""Check the frozen currency questions against exact source files and locations."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, closing
from hashlib import sha256
import json
import re
import sys
import unicodedata
from pathlib import Path

import pypdfium2 as pdf


sys.path.insert(0, str(Path(__file__).resolve().parent))
from split_currency_questions import leakage_keys


ISSUER_TERMS = {
    "aha", "alaska", "army", "atp", "cdc", "epa", "fda", "fema", "ifrc",
    "jts", "noaa", "nps", "nih", "nwcg", "osha", "usda", "hhs", "icrc",
    "world health organization", "red cross", "national park service", "national park",
    "department of veterans affairs", "tb med", "cpg",
}
WORD_FORMS = re.compile(
    r"\b(?:instruct(?:ion(?:s|al)?|ed|ing|s)?|advic(?:e|es)|advis(?:e[sd]?|ing)|"
    r"guidance|sources?|(?:dis)?agree(?:s|d|ment[s]?)?|(?:dis)?agreeing|"
    r"recommend(?:s|ed|ing|ation[s]?)?|differ(?:s|ed|ing|en(?:t(?:ly)?|ces?))?)\b"
)


def banned_terms(row):
    question = " ".join(re.findall(r"[a-z]+", row["question"].casefold()))
    banned = set(ISSUER_TERMS)
    for ref in row["expected"]["sources"]:
        title = Path(ref["document"]).stem.casefold()
        banned |= {
            word for word in re.findall(r"[a-z]+", title)
            if len(word) >= 4
        }
    hits = {term for term in banned if f" {term} " in f" {question} "}
    hits.update(WORD_FORMS.findall(question))
    if re.search(r"\b(?:WHO|TC)\b", row["question"]):
        hits.update(re.findall(r"\b(?:WHO|TC)\b", row["question"]))
    return sorted(hits)


def normalize_quote(value):
    # PDF readers sometimes render a bullet as a C1 control; combining a page line
    # break with adjacent whitespace must have the same effect on both texts.
    value = re.sub(r"[\x00-\x1f\x7f-\x9f\u2022\u25cf]", " ", value)
    return " ".join(value.split())


def similar_prompts(first, second):
    def words(question):
        return set(re.findall(r"[^\W_]+", question.casefold()))

    a, b = words(first), words(second)
    return bool(a | b) and len(a & b) / len(a | b) >= 0.8


def question_hash(question):
    folded = unicodedata.normalize("NFKC", question).casefold()
    words = re.findall(r"[^\W_]+", folded)
    return sha256(" ".join(words).encode("utf-8")).hexdigest()


def check_holdout_reuse(tuning, holdout, retired):
    if retired["schema"] != 1 or not retired["holdouts"]:
        raise ValueError("No retired holdout registry")
    known = {row["id"] for row in tuning}
    hashes = {question_hash(row["question"]) for row in tuning}
    for record in retired["holdouts"]:
        if not re.fullmatch(r"[0-9a-f]{64}", record["sha256"]) or not record["cases"]:
            raise ValueError("Invalid retired holdout record")
        for row in record["cases"]:
            known.add(row["id"])
            digest = row["question_sha256"]
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("Invalid retired question digest")
            hashes.add(digest)
    for row in holdout:
        if row["id"] in known or question_hash(row["question"]) in hashes:
            raise ValueError("A holdout ID or normalized question was previously used")
        if row.get("holdout_eligible") is not True:
            raise ValueError("A holdout question is missing its fresh eligibility marker")


def check(tuning, holdout, kit, holdout_hash):
    holdout_bytes = holdout.read_bytes()
    if sha256(holdout_bytes).hexdigest() != holdout_hash:
        raise ValueError("Holdout SHA-256 does not match its freeze")

    batches = [json.loads(tuning.read_bytes()), json.loads(holdout_bytes)]
    if any(batch["schema"] != 2 for batch in batches) or batches[0]["seed"] != batches[1]["seed"]:
        raise ValueError("Split schema or seed differs")
    groups = [{row["group"] for row in batch["questions"]} for batch in batches]
    if not all(groups) or groups[0] & groups[1]:
        raise ValueError("A split is empty or a topic appears in both splits")

    retired_path = Path(__file__).with_name("currency-retired-holdouts.json")
    check_holdout_reuse(*(batch["questions"] for batch in batches), json.loads(retired_path.read_bytes()))

    overlap = [
        set().union(*(leakage_keys(row) for row in batch["questions"]))
        for batch in batches
    ]
    if overlap[0] & overlap[1]:
        raise ValueError("A topic, source pair or document location appears in both splits")

    if any(similar_prompts(a["question"], b["question"])
           for a in batches[0]["questions"] for b in batches[1]["questions"]):
        raise ValueError("Near-duplicate questions appear across splits")

    if any(not row["must_not_rank_above"] for row in batches[1]["questions"]):
        raise ValueError("A holdout question has no older comparator")

    ids = set()
    digests = {}
    text_cache = {}
    pdfs = {}
    citation_count = 0
    kit = kit.resolve()
    with ExitStack() as stack:
        for batch in batches:
            for row in batch["questions"]:
                identifier = row["id"]
                if identifier in ids:
                    raise ValueError(f"Duplicate question: {identifier}")
                ids.add(identifier)
                cues = banned_terms(row)
                if cues:
                    raise ValueError(f"{identifier}: source cues in question: {', '.join(cues)}")
                outcome = row["expected"]
                gold = outcome["sources"]
                lower = row["must_not_rank_above"]
                mode = outcome["mode"]
                if mode == "side_by_side":
                    if len({ref["sha256"] for ref in gold}) < 2 or outcome["older_guidance_label"] != "neither":
                        raise ValueError(f"{identifier}: tie must show both sources without an older label")
                elif mode == "current_rank_first":
                    if not gold or not lower or outcome["older_guidance_label"] != "required_for_lower_rank_sources":
                        raise ValueError(f"{identifier}: ranked comparison requires current and older sources")
                else:
                    raise ValueError(f"{identifier}: unknown evaluation mode")
                if outcome["rank_policy"] != ("show_all_current" if mode == "side_by_side" else "any_acceptable_first"):
                    raise ValueError(f"{identifier}: ranking policy conflicts with evaluation mode")
                if outcome["lower_rank_sources_require_banner"] is not bool(lower):
                    raise ValueError(f"{identifier}: lower-ranked sources require the older guidance banner")
                for source in [*gold, *lower]:
                    authority = source["authority_class"]
                    if type(authority) is not int or authority not in (1, 2, 3) or not source["authority_subject"]:
                        raise ValueError(f"{identifier}: invalid authority class or subject")
                    year = source["edition_year"]
                    if type(year) is not int or not 1800 <= year <= 2100:
                        raise ValueError(f"{identifier}: invalid edition year")
                    document = (kit / source["document"]).resolve()
                    if not document.is_relative_to(kit):
                        raise ValueError(f"{identifier}: source is outside the kit")
                    if document not in digests:
                        digests[document] = sha256(document.read_bytes()).hexdigest()
                    if digests[document] != source["sha256"]:
                        raise ValueError(f"{identifier}: document SHA-256 mismatch: {document.name}")

                    is_pdf = document.suffix.casefold() == ".pdf"
                    field = "file_page" if is_pdf else "file_line"
                    position = source[field]
                    if type(position) is not int or position < 1:
                        raise ValueError(f"{identifier}: invalid {field}")

                    key = (document, position)
                    if key not in text_cache:
                        if is_pdf:
                            if document not in pdfs:
                                pdfs[document] = stack.enter_context(pdf.PdfDocument(document))
                            if position > len(pdfs[document]):
                                raise ValueError(f"{identifier}: page outside {document.name}")
                            with closing(pdfs[document][position - 1]) as page:
                                with closing(page.get_textpage()) as text_page:
                                    text_cache[key] = text_page.get_text_bounded()
                        else:
                            lines = document.read_text(encoding="utf-8-sig").splitlines()
                            if position > len(lines):
                                raise ValueError(f"{identifier}: line outside {document.name}")
                            text_cache[key] = lines[position - 1]
                    exact = normalize_quote(source["quote"])
                    if len(re.findall(r"\b\w+\b", exact)) < 8:
                        raise ValueError(f"{identifier}: quote must have at least eight words")
                    count = normalize_quote(text_cache[key]).count(exact)
                    if count != 1:
                        raise ValueError(f"{identifier}: quote occurs {count} times in {document.name} {field} {position}")
                    citation_count += 1
    return len(ids), citation_count


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--tuning", type=Path, default=here / "currency-questions.json")
    parser.add_argument("--holdout", type=Path, default=here / "currency-questions-holdout.json")
    args = parser.parse_args()
    try:
        freeze = (here / "currency-questions-holdout.sha256").read_text(encoding="ascii").strip()
        if not re.fullmatch(r"[0-9a-f]{64}", freeze):
            raise ValueError("Invalid committed holdout digest")
        items, cites = check(args.tuning, args.holdout, args.kit, freeze)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"{items} questions, {cites} citations verified")


if __name__ == "__main__":
    main()
