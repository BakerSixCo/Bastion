"""Check the frozen currency questions against exact source files and locations."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, closing
from hashlib import sha256
import json
import re
from pathlib import Path

import pypdfium2 as pdf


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

    def referenced_hashes(batch):
        return {ref["sha256"] for row in batch["questions"]
                for ref in [*row["expected"]["sources"], *row["must_not_rank_above"]]}

    if referenced_hashes(batches[0]) & referenced_hashes(batches[1]):
        raise ValueError("A source document appears in both splits")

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
                outcome = row["expected"]
                gold = outcome["sources"]
                lower = row["must_not_rank_above"]
                mode = outcome["mode"]
                if mode == "side_by_side":
                    if len({ref["sha256"] for ref in gold}) < 2 or lower or outcome["older_guidance_label"] != "neither":
                        raise ValueError(f"{identifier}: tie must show both sources without an older label")
                elif mode == "current_rank_first":
                    if not gold or not lower or outcome["older_guidance_label"] != "required_for_lower_rank_sources":
                        raise ValueError(f"{identifier}: ranked comparison requires current and older sources")
                else:
                    raise ValueError(f"{identifier}: unknown evaluation mode")
                for source in [*gold, *lower]:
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
                    exact = " ".join(source["quote"].split())
                    if len(re.findall(r"\b\w+\b", exact)) < 8:
                        raise ValueError(f"{identifier}: quote must have at least eight words")
                    count = " ".join(text_cache[key].split()).count(exact)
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
