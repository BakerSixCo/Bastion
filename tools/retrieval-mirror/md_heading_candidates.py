"""Optional Markdown headings give bounded weight to existing body candidates."""
from dataclasses import replace

from ranking import Bm25


# The eligible anchor must be present in the scored body and in at most one
# twentieth of indexed body chunks. Numeric-only query tokens are insufficient.
ANCHOR_MAX_BODY_SHARE = 0.05
HEADING_WEIGHT = 0.5


def add_heading_index(db):
    """Refresh a derived FTS4 sidecar. Body text and row ids are unchanged."""
    db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunk_heading_fts USING fts4(heading)")
    db.execute("DELETE FROM chunk_heading_fts")
    db.execute(
        """INSERT INTO chunk_heading_fts(docid, heading)
           SELECT c.id, c.heading FROM chunks c JOIN docs d ON d.id = c.doc_id
           WHERE (lower(d.filename) LIKE '%.md' OR lower(d.filename) LIKE '%.markdown')
             AND trim(c.heading) <> ''"""
    )


def heading_term_counts(db, terms, eligible_ids):
    # Ask and the sidecar use the same quoted prefix terms and FTS4 simple tokenizer.
    # Matchinfo is pcx here since calibration and document frequencies come from bodies.
    match = " OR ".join('"' + term + '*"' for term in terms)
    query = """
        SELECT docid, matchinfo(chunk_heading_fts, 'pcx')
        FROM chunk_heading_fts WHERE chunk_heading_fts MATCH ?
    """
    result = {}
    for chunk_id, blob in db.execute(query, (match,)):
        if chunk_id not in eligible_ids:
            continue
        values = Bm25.decode(blob)
        phrases, columns = values[:2]
        if columns != 1 or phrases != len(terms):
            raise ValueError("Heading MATCH terms do not align with body MATCH terms.")
        result[chunk_id] = tuple(values[2 + 3 * i] for i in range(phrases))
    return result


def promote_heading_candidates(db, terms, scored):
    """Adjust only score within the original body candidate window.

    A rare term must be independently present in the body. It may also be named
    in the heading. A distinct query term is added only if the heading matches it
    and the body does not. Heading-only rows never enter via this sidecar.
    """
    if len(terms) < 2 or not scored:
        return list(scored)
    headings = heading_term_counts(db, terms, {row.id for row in scored})
    may_anchor = [len(term) >= 3 and any(ch.isalpha() for ch in term) for term in terms]
    output = []
    for row in scored:
        heading_counts = headings.get(row.id)
        if heading_counts is None:
            output.append(row)
            continue
        has_anchor = row.rows > 0 and any(
            lexical and tf > 0 and 0 < df <= row.rows * ANCHOR_MAX_BODY_SHARE
            for lexical, tf, df in zip(may_anchor, row.term_tf, row.term_df, strict=True)
        )
        supplied = sum(htf > 0 and btf == 0 for htf, btf in zip(heading_counts, row.term_tf, strict=True))
        if has_anchor and supplied:
            boost = 1 + HEADING_WEIGHT * supplied / len(terms)
            output.append(replace(row, score=row.score * boost))
        else:
            output.append(row)
    return output
