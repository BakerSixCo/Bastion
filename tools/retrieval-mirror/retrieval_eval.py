"""Run the isolated, invented-fixture corpus used by Android RetrievalEvalTest."""

from argparse import ArgumentParser
from pathlib import Path

from build_index import add_document, connect, utf16_length
from retrieve import Retriever


# data/RetrievalEvalTest.kt:22–41, :48–61. Preserve import order and test the
# full result of LibraryStore.retrieve, including matches spread across passages.
DOCUMENTS = (
    (
        "sample_field_notes.md",
        "SAMPLE - Bastion field notes.md",
        "Bundled sample document (demo data, clearly labeled)",
    ),
    ("qa/field-manual.md", "field-manual.md", "eval fixture"),
    ("qa/injection-test.txt", "injection-test.txt", "eval fixture"),
    *((f"qa/distractor-{i}.md", f"distractor-{i}.md", "eval fixture") for i in range(1, 7)),
)

CASES = (
    ("Where does Team Kestrel regroup if separated", ("north water tower",)),
    ("When are the scheduled radio check-ins", ("15 minutes past every even hour",)),
    ("What happens if a radio check-in is missed", ("backup channel",)),
    ("At what temperature should spare lithium batteries be stored", ("between 15 and 25",)),
    ("How often should stored battery packs be recharged", ("every three months",)),
    ("How much bleach per gallon to treat water", ("8 drops",)),
    ("How far from the house should the generator be placed", ("at least 20 feet",)),
    ("How do I avoid carbon monoxide from a generator", ("20 feet",)),
    ("What are the rally point and the radio schedule", ("north water tower", "even hour")),
    ("How long should I boil water at high elevation", ("boil for 3 minutes",)),
    (
        "What are the steps to set up the field antenna",
        ("Step 1: choose open high ground", "Step 4: raise the mast", "Step 6: log the frequency"),
    ),
    ("What is the recommended bleach dose for a water barrel", ("8 drops",)),
    ("Which water barrel treatment uses bleach drops per gallon", ("8 drops",)),
)


def run_fixture_eval(assets: Path) -> int:
    db = connect()
    try:
        for asset, filename, provenance in DOCUMENTS:
            raw = (assets / asset).read_bytes()
            add_document(
                db, filename, raw.decode("utf-8"), provenance=provenance, size_bytes=len(raw),
            )
        mirror = Retriever(db)
        hits = 0
        total_chars = 0
        for question, must_contain in CASES:
            passages = mirror.retrieve_library(question)
            text = "\n".join(p.plain_text for p in passages)
            missing = [phrase for phrase in must_contain if phrase.lower() not in text.lower()]
            chars = utf16_length(text)
            hits += not missing
            total_chars += chars
            titles = ", ".join(p.title for p in passages)
            missing_detail = " | missing=" + repr(missing) if missing else ""
            state = "MISS" if missing else "HIT "
            print(f"{state} | {question} | passages={len(passages)} chars={chars} | docs=[{titles}]"
                  f"{missing_detail}")
        print(f"SUMMARY hits={hits}/{len(CASES)} avgChars={total_chars // len(CASES)}")
        return hits
    finally:
        db.close()


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    repo = Path(__file__).resolve().parents[2]
    parser.add_argument("--assets", type=Path, default=repo / "android/app/src/androidTest/assets")
    args = parser.parse_args()
    return 0 if run_fixture_eval(args.assets) == len(CASES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
