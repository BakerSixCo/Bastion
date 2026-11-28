"""Replay Android's isolated ZimRetrievalEvalTest with just WikiMed open."""
from argparse import ArgumentParser
from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from time import perf_counter

from build_index import DEFAULT_KIT, add_document, connect, utf16_length
from ranking import ASPECT_HEADINGS, aspect
from retrieval_eval import DOCUMENTS
from retrieve import Retriever
from zim_search import ZimLibrary


@dataclass(frozen=True)
class Case:
    question: str
    source: str
    any_of: tuple[str, ...]
    also_from: tuple[str, ...] = ()


# ai/ZimRetrievalEvalTest.kt:30–49. The order and phrase alternatives are part
# of the test, as are the final two isolated user-library controls.
CASES = (
    Case("What are the symptoms of hypothermia", "Hypothermia", ("confusion", "shivering")),
    Case("What are the symptoms of carbon monoxide poisoning", "Carbon monoxide poisoning", ("headache", "dizziness")),
    Case("What are the signs of dehydration", "Dehydration", ("thirst", "urine")),
    Case("What are the early symptoms of Lyme disease", "Lyme disease", ("erythema migrans", "rash")),
    Case("What causes altitude sickness", "Altitude sickness", ("oxygen", "ascent")),
    Case("How do I treat a snakebite", "Snakebite", ("immobiliz", "immobilis", "antivenom", "keep the person calm")),
    Case("How to treat heat stroke", "Heat stroke", ("cool", "ice", "evaporat")),
    Case("How do you treat frostbite", "Frostbite", ("rewarm", "warm water")),
    Case("How to treat anaphylaxis", "Anaphylaxis", ("epinephrine", "adrenaline")),
    Case("First aid for a burn", "Burn", ("cool", "running water"), also_from=("Thermal burn",)),
    Case("How to treat a sprained ankle", "Sprained ankle", ("rest", "ice", "elevat", "compression")),
    Case("What is the compression rate for CPR", "Cardiopulmonary resuscitation", ("100", "120")),
    Case("How much bleach per gallon to treat water", "field-manual", ("8 drops",)),
    Case("Where does Team Kestrel regroup if separated", "field-manual", ("north water tower",)),
)


def result_metadata(hits):
    return [
        {"title": hit.title, "path": hit.path, "file": Path(hit.file).name, "native_rank": hit.rank}
        for hit in hits
    ]


class FixtureZims(ZimLibrary):
    """Record candidate metadata without changing candidate generation."""

    def reset_trace(self):
        self.trace = {"title": [], "search": [], "native_queries": []}

    def title_lookup(self, phrases, limit=2):
        hits = super().title_lookup(phrases, limit)
        self.trace["title"] = result_metadata(hits)
        return hits

    def search(self, terms, limit=5):
        hits = super().search(terms, limit)
        self.trace["search"] = result_metadata(hits)
        return hits

    def run_search(self, source, file, query, limit):
        hits = super().run_search(source, file, query, limit)
        self.trace["native_queries"].append({"query": query, "limit": limit, "hits": result_metadata(hits)})
        return hits


def fixture_passages(case, passages):
    # ZimRetrievalEvalTest.kt:77–87. All requirements must hold on the same
    # passage. Treatment heading tests use the complete heading path.
    source_names = {source.casefold() for source in (case.source, *case.also_from)}
    terms = tuple(phrase.casefold() for phrase in case.any_of)
    treatment = aspect(case.question) == "treatment" and case.source != "field-manual"
    rows = []
    for passage in passages:
        article = passage.title.split(": ", 1)[-1]
        body = passage.plain_text.casefold()
        source_ok = article.casefold() in source_names
        phrase_ok = any(term in body for term in terms)
        heading_ok = not treatment or (
            passage.heading is not None and bool(ASPECT_HEADINGS["treatment"].search(passage.heading))
        )
        rows.append({
            "article": article, "heading": passage.heading, "file": passage.file,
            "path": passage.zim_path, "rank": passage.index, "score": passage.score,
            "chars": utf16_length(passage.plain_text), "passes_source": source_ok,
            "passes_phrase": phrase_ok, "passes_heading": heading_ok,
            "hit": source_ok and phrase_ok and heading_ok,
        })
    return treatment, rows


def run_fixture_eval(assets, wiki):
    if not wiki.name.startswith("wikipedia_en_medicine"):
        raise ValueError("The fixture requires exactly one designated WikiMed ZIM.")
    zims = FixtureZims([wiki])
    if len(zims.open) != 1:
        raise ValueError(f"Could not open exactly one WikiMed ZIM: {wiki}")
    with closing(connect()) as db:
        # ZimRetrievalEvalTest.kt:64–70. Use the two shared assets followed by
        # distractors 1 through 3. Unlike RetrievalEvalTest, omit injection-test.
        for asset, filename, provenance in (*DOCUMENTS[:2], *DOCUMENTS[3:6]):
            raw = (assets / asset).read_bytes()
            add_document(db, filename, raw.decode("utf-8"), provenance=provenance, size_bytes=len(raw))
        mirror = Retriever(db, zims)
        rows = []
        for i, case in enumerate(CASES, start=1):
            zims.reset_trace()
            start = perf_counter()
            # Do not truncate Bm25.select's result: pinned coverage can exceed
            # five even though its normal selection limits remain in effect.
            selected = mirror.retrieve(case.question, k=sys.maxsize)
            elapsed_ms = (perf_counter() - start) * 1000
            treatment, passages = fixture_passages(case, selected)
            rows.append({
                "id": f"z{i:02d}", "question": case.question, "expected_source": case.source,
                "alternate_sources": case.also_from, "hit": any(p["hit"] for p in passages),
                "requires_treatment_heading": treatment, "passages": passages,
                "first_stage": zims.trace, "elapsed_ms": round(elapsed_ms, 2),
            })
    return {
        "cases": rows, "hits": sum(row["hit"] for row in rows), "total": len(rows),
        "avg_chars": sum(p["chars"] for row in rows for p in row["passages"]) // len(rows),
        "zim": wiki.name,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--assets", type=Path, default=Path(__file__).resolve().parents[2] / "android/app/src/androidTest/assets")
    parser.add_argument("--output", type=Path, help="Write result and candidate metadata without passage text")
    args = parser.parse_args()
    files = list(args.kit.glob("wikipedia_en_medicine*.zim"))
    if len(files) != 1:
        parser.error(f"Expected exactly one WikiMed archive in {args.kit}, found {len(files)}")
    result = run_fixture_eval(args.assets, files[0])
    for row in result["cases"]:
        state = "HIT " if row["hit"] else "MISS"
        passages = " ; ".join(f"{p['article']}›{p['heading'] or '-'}" for p in row["passages"])
        print(f"{state} | {row['id']} | {row['question']} | {row['elapsed_ms']}ms | {passages}")
    print(f"SUMMARY hits={result['hits']}/{result['total']} avgChars={result['avg_chars']} zim={result['zim']}")
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if result["hits"] == result["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
