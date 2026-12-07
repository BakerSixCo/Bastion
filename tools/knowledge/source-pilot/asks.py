"""Asks for source cards (task asks-1): question wordings per card, written by a local model, checked by code.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/asks.py export --files <snapshots> --out <in>
    tools/.venv-npu/Scripts/python -I tools/npu/write_asks.py --input <in> --out <raw>        (the NPU queue job)
    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/asks.py check --files <snapshots> --raw <raw>

A card's asks are the questions a lay person in the field might type that the card answers. They are the designed
remedy for paraphrase (trinity 12-07, docs/kb-research/method-trinity-2026-12-07/consensus.md): publisher wording
repeats a card's heading, users do not.

  export   one prompt per card the matcher lists from (matcher.build_cards): the model sees only the card's title
           path (page title and heading path) and its own text, never a question from any set.
  check    reads the model's raw output and keeps an ask only if every code check passes (CHECKS). Writes ASKS
           (asks.jsonl, tracked): per card its id, section, card hash, model, prompt hash, kept asks with the terms
           each adds that the card lacks (logged, not a reason to drop), and the rejected lines with the reason.

Model output is data: an ask only lets the matcher list a card when it holds every content term of the question
(matcher.py), and the matcher's other rules still apply. Nothing here reads a question set.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import matcher  # noqa: E402
import questions  # noqa: E402

ASKS = HERE / "asks.jsonl"
MAX_ASKS = 8
MAX_WORDS = 15
INSTRUCTIONS = """You help people find the right page in an offline field reference on a phone, with no internet.
Below is one section of an official publication: its page title, its heading path and its text.
Write up to 8 short questions that a lay person in the field might type, which this section answers.
Rules:
- Plain everyday words a non-expert would use; vary the wording (other verbs, everyday names for things).
- Ask only about what this section itself covers.
- No numbers unless the same number is in the section.
- Each question at most 15 words, on its own line, ending with a question mark.
- No numbering, no bullets, no other text."""
PROMPT_SHA256 = questions.sha256_text(INSTRUCTIONS)
NUMBER_WORDS = frozenset("""two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen
seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million dozen
""".split())
DIGITS = re.compile(r"\d+")
BULLET = re.compile(r"^\s*(?:[-*•]+|\(?\d{1,2}[.):]|q\d*[.):])\s*", re.I)
CHECKS = ("a question (ends with '?', starts with a letter, holds a content term)",
          f"at most {MAX_WORDS} words",
          "no number (digits or a number word) that is not in the card's title path or text",
          "names no other card's subject: a term the card lacks that is in another card's heading path",
          "not a repeat of an ask already kept for the card")


def title_path(card):
    """What the model sees as the card's title: its page title and heading path."""
    return {"page": card.get("document") or "", "path": list(card["path"])}


def card_input(card):
    """The card as the model sees it, and its hash."""
    shown = dict(title_path(card), text=matcher.card_text(card))
    return shown, questions.sha256_text(json.dumps(shown, ensure_ascii=False, sort_keys=True))


def prompt(card):
    shown, _ = card_input(card)
    return (f"{INSTRUCTIONS}\n\nPage: {shown['page']}\nHeading path: {' > '.join(shown['path'])}\n"
            f"Text:\n\"\"\"\n{shown['text']}\n\"\"\"")


def card_vocabulary(card):
    shown, _ = card_input(card)
    return set(matcher.words_of(" ".join([shown["page"], *shown["path"], shown["text"]])))


def subjects(cards):
    """Each card's own subject: the content terms of its heading path."""
    return {card["id"]: set(matcher.terms_of(" ".join(card["path"]))) for card in cards}


def number_words(text):
    return {word for word in matcher.tokens(text) if word in NUMBER_WORDS}


def check_ask(text, card, vocabulary, others, card_numbers):
    """(None, new terms) if the ask passes every check, else (reason, new terms). others: subject terms of the other
    cards (term -> one card id holding it); card_numbers: the digit runs and number words of the card."""
    terms = matcher.terms_of(text)
    new = [term for term in terms if term not in vocabulary]
    if not text.endswith("?") or not re.match(r"[^\W\d_]", text) or not terms:
        return "not a question", new
    if len(text.split()) > MAX_WORDS:
        return f"over {MAX_WORDS} words", new
    numbers = set(DIGITS.findall(text)) | number_words(text)
    if numbers - card_numbers:
        return f"number not in the card: {sorted(numbers - card_numbers)[0]}", new
    named = [term for term in new if term in others]
    if named:
        return f"names another card's subject: {named[0]}", new
    return None, new


def candidates(raw):
    """The model's lines, bullets and numbering removed, at most MAX_ASKS."""
    lines = [BULLET.sub("", questions.ws(line)).strip().strip('"') for line in str(raw).splitlines()]
    return [line for line in lines if line][:MAX_ASKS]


def checked(card, raw, subject_terms):
    """The record for one card: kept asks and rejected lines, each with the terms it adds."""
    vocabulary = card_vocabulary(card)
    shown, digest = card_input(card)
    whole = " ".join([shown["page"], *shown["path"], shown["text"]])
    card_numbers = set(DIGITS.findall(whole)) | number_words(whole)
    others = {}
    for other, terms in subject_terms.items():
        if other != card["id"]:
            for term in terms:
                others.setdefault(term, other)
    kept, rejected, seen = [], [], set()
    for text in candidates(raw):
        reason, new = check_ask(text, card, vocabulary, others, card_numbers)
        if reason is None and questions.fold(text) in seen:
            reason = "repeat"
        if reason:
            rejected.append({"text": text, "why": reason})
        else:
            seen.add(questions.fold(text))
            kept.append({"text": text, "newTerms": new})
    return {"card": card["id"], "sha256": card["sha256"], "path": list(card["path"]), "cardSha256": digest,
            "asks": kept, "rejected": rejected}


def load_asks(path=ASKS):
    """card id -> record, from the asks file."""
    path = Path(path)
    if not path.is_file():
        return {}
    return {record["card"]: record for record in
            (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())}


def export(cards, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        for card in cards:
            _, digest = card_input(card)
            handle.write(json.dumps({"card": card["id"], "cardSha256": digest, "promptSha256": PROMPT_SHA256,
                                     "prompt": prompt(card)}, ensure_ascii=False) + "\n")
    return len(cards)


def check(cards, raw_path, out=ASKS):
    """Writes the asks file from the raw model output; returns counts. A card with no raw output, or output made
    for another card text or prompt, gets no record (it is still listed through its title path and text)."""
    raw = {}
    for line in Path(raw_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            raw[record["card"]] = record
    subject_terms = subjects(cards)
    counts = {"cards": len(cards), "written": 0, "stale": 0, "kept": 0, "rejected": 0, "why": {}, "newTerms": 0}
    models = set()
    with Path(out).open("w", encoding="utf-8", newline="\n") as handle:
        for card in cards:
            record = raw.get(card["id"])
            _, digest = card_input(card)
            if record is None:
                continue
            if record["cardSha256"] != digest or record["promptSha256"] != PROMPT_SHA256:
                counts["stale"] += 1
                continue
            result = checked(card, record["raw"], subject_terms)
            result.update(model=record["model"], promptSha256=PROMPT_SHA256)
            models.add(record["model"])
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
            counts["written"] += 1
            counts["kept"] += len(result["asks"])
            counts["rejected"] += len(result["rejected"])
            counts["newTerms"] += sum(1 for ask in result["asks"] if ask["newTerms"])
            for item in result["rejected"]:
                why = item["why"].split(":")[0]
                counts["why"][why] = counts["why"].get(why, 0) + 1
    counts["models"] = sorted(models)
    return counts


def pin(path=ASKS):
    """What the frozen protocol pins of the asks: the file, the prompt and the checks."""
    path = Path(path)
    records = list(load_asks(path).values())
    return {"file": path.name, "sha256": questions.text_sha256(path) if path.is_file() else None,
            "promptSha256": PROMPT_SHA256, "checks": questions.sha256_text("\n".join(CHECKS)),
            "models": sorted({r.get("model") for r in records if r.get("model")}),
            "cards": len(records), "asks": sum(len(r["asks"]) for r in records)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("export", "check"))
    parser.add_argument("--register", type=Path, default=questions.REGISTER)
    parser.add_argument("--files", type=Path, default=questions.FILES, help="snapshot folder")
    parser.add_argument("--out", type=Path, help="export: the prompt file; check: the asks file (default asks.jsonl)")
    parser.add_argument("--raw", type=Path, help="check: the model's raw output (write_asks.py)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    cards, _ = matcher.build_cards(args.register, args.files)
    if args.step == "export":
        if not args.out:
            parser.error("export needs --out")
        print(f"{export(cards, args.out)} prompts; prompt sha256 {PROMPT_SHA256[:12]}")
        return 0
    if not args.raw:
        parser.error("check needs --raw")
    counts = check(cards, args.raw, args.out or ASKS)
    print(json.dumps(counts, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
