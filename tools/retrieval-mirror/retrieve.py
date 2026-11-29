"""Two-phase library retrieval and the Ask library/ZIM reranker."""
import argparse
import json
import re
import sqlite3
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from build_index import chunk, trim, utf16_length, slice_utf16
from md_heading_candidates import promote_heading_candidates
from ranking import (
    Bm25, Item, SourceTier, aspect, aspect_weight, is_page_furniture, key_terms, keyword_query,
    mark_terms, plain_text, prefer_truth, strip_vote_counts, subject_of, word_tokens,
)
from zim_search import ZimLibrary


# LibraryStore.kt:446-449,659.
CANDIDATES = """SELECT c.id, c.doc_id, c.len, matchinfo(chunk_fts, 'pcnalx')
    FROM chunk_fts JOIN chunks c ON c.id = chunk_fts.docid
    WHERE chunk_fts MATCH ?"""
DEFAULT_CANDIDATE_CAP = 5000
CHUNK_TEXT = """SELECT {content}, c.ord, c.heading, d.title, d.filename, d.provenance
    FROM chunk_fts f JOIN chunks c ON c.id = f.docid
    JOIN docs d ON d.id = c.doc_id {join}WHERE f.docid = ?"""
ANSWERS = re.compile(r"\d+ Answers?\d*", re.ASCII)
EVAL_WHITESPACE = re.compile(r"[\t\n\x0b\f\r \u00a0]+")


@dataclass(frozen=True)
class Passage:
    file: str
    chunk: int
    doc_id: int
    title: str
    marked_text: str
    heading: str | None
    tier: SourceTier
    score: float = 0.0
    term_hits: dict | None = None
    index: int = 0
    zim_path: str | None = None
    zim_file: str | None = None
    opens_section: bool = False

    @property
    def plain_text(self):
        # Grounding.kt:25-27.
        return plain_text(self.marked_text)

    @property
    def label(self):
        # Grounding.kt:21-23.
        return f"{self.title} — {self.heading}" if self.heading and trim(self.heading) else self.title

    def to_dict(self):
        row = asdict(self)
        row["tier"] = self.tier.name
        row["text"] = self.plain_text
        del row["marked_text"]
        return row


def selection(scored, length_of, wide):
    # LibraryStore.kt:464-465 and Retriever.kt:168-169.
    if wide > 0:
        return Bm25.select(scored, length_of, k=wide, per_doc=wide, char_budget=wide * 2000, rel_cutoff=0.0)
    return Bm25.select(scored, length_of)


class Retriever:
    def __init__(self, db, zims=None, *, general_in_ask=True, general_mesh_ok=False,
                 candidate_cap=DEFAULT_CANDIDATE_CAP, excluded_filenames=(), chunk_target=700,
                 historic_filenames=(), markdown_headings=False):
        if candidate_cap is not None and candidate_cap <= 0:
            raise ValueError("candidate_cap must be positive or None")
        self.db = db
        self.candidate_cap = candidate_cap
        self.excluded_filenames = frozenset(excluded_filenames)
        self.historic_filenames = frozenset(historic_filenames)
        self.chunk_target = chunk_target
        self.markdown_headings = markdown_headings
        # The experimental note index matches on notes and returns the original body.
        note_index = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'chunk_verbatim'"
        ).fetchone()
        content = "COALESCE(v.content, f.content)" if note_index else "f.content"
        join = "LEFT JOIN chunk_verbatim v ON v.chunk_id = c.id " if note_index else ""
        self.chunk_text_sql = CHUNK_TEXT.format(content=content, join=join)
        self.zims = zims if zims is not None else ZimLibrary()
        self.general_in_ask = general_in_ask
        self.general_mesh_ok = general_mesh_ok

    def allowed_docs(self, scope):
        # LibraryStore.kt:565-571. The general library also includes links to deleted packs.
        if scope == "all":
            return None
        if scope not in {"ask", "mesh"}:
            raise ValueError(f"Unknown scope: {scope}")
        column = "mesh_ok" if scope == "mesh" else "in_ask"
        general = self.general_mesh_ok if scope == "mesh" else self.general_in_ask
        sql = ("SELECT d.id FROM docs d LEFT JOIN packs p ON p.id = d.pack_id "
               f"WHERE (d.pack_id IS NOT NULL AND p.{column} = 1)")
        if general:
            sql += " OR d.pack_id IS NULL OR p.id IS NULL"
        return {row[0] for row in self.db.execute(sql)}

    def retrieve_library(self, question, *, scope="ask", wide=0):
        # LibraryStore.kt:437-483. Matchinfo selects ids before any chunk body is loaded.
        match = keyword_query(question)
        if match is None:
            return []
        terms = key_terms(question)
        lengths = {}
        scored = []
        query = CANDIDATES + (" LIMIT ?" if self.candidate_cap is not None else "")
        args = (match, self.candidate_cap) if self.candidate_cap is not None else (match,)
        try:
            for id_, doc_id, length, blob in self.db.execute(query, args):
                lengths[id_] = length
                scored.append(Bm25.scored(id_, doc_id, Bm25.decode(blob)))
        except sqlite3.OperationalError as error:
            # An invalid MATCH is an empty candidate set on Android. A broken local
            # index should still report its error instead of presenting empty results.
            if "malformed MATCH expression" not in str(error):
                raise
            scored = []
        allowed = self.allowed_docs(scope)
        if allowed is not None:
            scored = [sc for sc in scored if sc.doc_id in allowed]
        if self.markdown_headings:
            scored = promote_heading_candidates(self.db, terms, scored)
        passages = []
        for sc in selection(scored, lengths.__getitem__, wide):
            row = self.db.execute(self.chunk_text_sql, (sc.id,)).fetchone()
            if row is None:
                continue
            content, ordinal, heading, title, filename, provenance = row
            passages.append(Passage(
                file=filename, chunk=ordinal, doc_id=sc.doc_id, title=title,
                marked_text=mark_terms(content, terms), heading=heading,
                tier=SourceTier.for_library_document(filename, provenance, self.historic_filenames), score=sc.score,
                term_hits=dict(zip(terms, sc.term_tf)), index=len(passages) + 1,
            ))
        return passages

    def retrieve(self, question, k=5, *, scope="ask", context=None, wide=0):
        """Return up to k device-selected passages. Use wide only for a larger candidate pool."""
        if k < 0 or wide < 0:
            raise ValueError("k and wide must be nonnegative")
        # Retriever.kt:56-104. Match/rank terms differ for follow-ups and aspect questions.
        own_terms = key_terms(question)
        if not own_terms and context is None:
            return []
        rank_terms, phrases = subject_of(question)
        title_hits = self.zims.title_lookup(phrases)
        question_aspect = aspect(question)
        library_question = question
        if context is not None and not title_hits:
            context_terms, context_phrases = subject_of(context)
            title_hits = self.zims.title_lookup(context_phrases)
            rank_terms = list(dict.fromkeys(rank_terms + context_terms))[:10]
            question_aspect = question_aspect or aspect(context)
            library_question = f"{question} {context}"
            terms = rank_terms
        else:
            terms = own_terms
        if not rank_terms:
            return []
        # historic-enforce-1 uses the existing tier filter here after library selection.
        library = [p for p in self.retrieve_library(library_question, scope=scope, wide=wide)
                   if p.tier.used_for_answers and p.file not in self.excluded_filenames]
        text_hits = self.zims.search(rank_terms, 10 if wide > 0 else 5)
        hits = {}
        for hit in title_hits + text_hits:
            hits.setdefault(hit.title.lower(), hit)
        if not hits:
            keep = prefer_truth([(p.tier, f"{p.label}\n{p.plain_text}") for p in library], rank_terms)
            filtered = [p for i, p in enumerate(library) if i in keep]
            if wide:
                filtered = filtered[:wide]
            filtered.sort(key=lambda p: p.tier == SourceTier.HISTORIC)
            return [replace(p, index=i + 1) for i, p in enumerate(filtered[:k])]

        # Retriever.kt:106-137. ZIM ordinals follow the complete chunk list.
        candidates = list(library)
        candidate_text = [p.plain_text for p in candidates]
        for i, hit in enumerate(hits.values(), start=1):
            article = self.zims.article(hit.file, hit.path)
            if article is None:
                continue
            article_title, text = article
            archive_title = self.zims.open[hit.file].title
            if "stackexchange" in hit.file.lower():
                text = strip_vote_counts(text)
            previous_heading = "0000"
            for ordinal, part in enumerate(chunk(text, target=self.chunk_target)):
                body = trim(slice_utf16(text, part.start, part.end))
                if utf16_length(body) < 80 or is_page_furniture(body):
                    continue
                candidates.append(Passage(
                    file=Path(hit.file).name, chunk=ordinal, doc_id=-i,
                    title=f"{archive_title}: {article_title}", marked_text=body, heading=part.heading,
                    tier=SourceTier.for_zim(hit.file), zim_path=hit.path, zim_file=hit.file,
                    opens_section=part.heading != previous_heading,
                ))
                candidate_text.append(body)
                previous_heading = part.heading

        text_for_scoring = [f"{p.title}\n{p.heading or ''}\n{text}" for p, text in zip(candidates, candidate_text)]
        scored = Bm25.score_in_memory(
            [Item(i, p.doc_id, text_for_scoring[i]) for i, p in enumerate(candidates)], rank_terms,
        )
        # Retriever.kt:138-169,192-204. Exact-title article floor and section priors precede tier gating.
        about = {(hit.file, hit.path) for hit in title_hits}
        top_score = max((sc.score for sc in scored), default=0.0)
        boosted = []
        for sc in scored:
            passage = candidates[sc.id]
            exact = (passage.zim_file, passage.zim_path) in about
            score = max(sc.score, top_score * 0.6) if exact else sc.score
            title = passage.title.split(": ", 1)[-1] if passage.zim_path is not None else passage.title
            title_words = word_tokens(title.lower())
            in_title = sum(any(word.startswith(term) for word in title_words) for term in rank_terms)
            prior = 2.0 if exact else 1.0 + 0.5 * in_title / len(rank_terms)
            last_heading = (passage.heading or "").rsplit(" › ", 1)[-1]
            answer_weight = 1.3 if ANSWERS.fullmatch(last_heading) else 1.0
            section = aspect_weight(question_aspect, passage.heading, title)
            section *= 1.1 if passage.opens_section else 1.0
            section *= answer_weight
            boosted.append(replace(sc, score=score * prior * section))
        keep = prefer_truth([(p.tier, text) for p, text in zip(candidates, text_for_scoring)],
                            rank_terms, [sc.score for sc in boosted])
        ranked = [sc for i, sc in enumerate(boosted) if i in keep]
        chosen = selection(ranked, lambda i: utf16_length(candidate_text[i]), wide)
        # Historic fallback stays behind the other selected passages in app output.
        chosen.sort(key=lambda row: candidates[row.id].tier == SourceTier.HISTORIC)
        # Retriever.kt:174-185. Reapply the user-visible highlight terms on final candidates.
        return [
            replace(candidates[sc.id], index=i + 1, score=sc.score,
                    marked_text=mark_terms(candidate_text[sc.id], terms),
                    term_hits=dict(zip(rank_terms, sc.term_tf)))
            for i, sc in enumerate(chosen[:k])
        ]


def evaluate(retriever, case_file, *, include_text=False):
    # KitRetrievalEvalTest.kt:43-64,117-133. Take the first three distinct
    # filenames among the normal five passages, not the first three passages.
    cases = json.loads(case_file.read_text(encoding="utf-8"))["cases"]
    results = []
    for case in cases:
        passages = retriever.retrieve(case["question"])
        expected_file = case["expected_file"]
        expected_phrase = case["expected_phrase"]
        hit = None
        if expected_file is not None:
            phrase = trim(EVAL_WHITESPACE.sub(" ", expected_phrase)).lower()
            hit = any(p.zim_path is None and p.file == expected_file
                      and phrase in trim(EVAL_WHITESPACE.sub(" ", p.plain_text)).lower() for p in passages)
        rows = [p.to_dict() for p in passages]
        if not include_text:
            for row in rows:
                del row["text"]
        results.append({
            "id": case["id"], "topic": case["topic"], "hit": hit,
            "top3": list(dict.fromkeys(p.file for p in passages))[:3], "passages": rows,
        })
    return {"cases": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, help="SQLite index built by build_index.py")
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--question", help="Print the selected passages as JSON")
    command.add_argument("--batch", type=Path, help="Evaluate a kit-questions.json-schema file")
    parser.add_argument("-k", type=int, default=5, help="Maximum displayed normal passages")
    parser.add_argument("--candidate-cap", type=int, default=DEFAULT_CANDIDATE_CAP,
                        help="Candidate row limit (use 0 for unlimited)")
    parser.add_argument("--chunk-target", type=int, choices=(500, 700, 900), default=700)
    parser.add_argument("--markdown-headings", action="store_true", help="Use the experimental Markdown heading index")
    parser.add_argument("--wide", type=int, default=0, help="Use Android's wider candidate selection")
    parser.add_argument("--kit", type=Path, help="Read the four device ZIMs in this directory")
    parser.add_argument("--include-text", action="store_true", help="Include passage text in batch JSON")
    parser.add_argument("--output", type=Path, help="Write UTF-8 JSON to this file")
    args = parser.parse_args()
    db = sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        search = Retriever(db, ZimLibrary.kit(args.kit) if args.kit else None,
                           candidate_cap=args.candidate_cap or None, chunk_target=args.chunk_target,
                           markdown_headings=args.markdown_headings)
        if args.batch is not None:
            result = evaluate(search, args.batch, include_text=args.include_text)
        else:
            result = [p.to_dict() for p in search.retrieve(args.question, args.k, wide=args.wide)]
    finally:
        db.close()
    output = json.dumps(result, ensure_ascii=True, indent=2) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        args.output.write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
