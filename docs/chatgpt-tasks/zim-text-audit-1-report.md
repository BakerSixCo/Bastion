# Phone-faithful ZIM article text audit

Checked all **72,901** eligible direct WikiMed HTML article paths and both direct HTML pages in the post-disaster ZIM. The latter also has **108** PDFs on the app’s separate PDF bundle path.

## Archive coverage

| Archive | User entries | Producer article count | Native redirects | Other MIME entries | Direct HTML | Excluded paths or forwarders | Audited HTML | Entry errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WikiMed October 2026 | 377,179 | 371,615 | 267,399 | 5,563 | 104,217 | 31,316 | 72,901 | 0 |
| Post-disaster May 2024 | 904 | 1 | 0 | 902 | 2 | 0 | 2 | 0 |

The study denominator is unique direct HTML paths after the app-like path filters. Native aliases and HTML meta-refresh sources are excluded as distinct articles. The target can still appear through its direct path. The two post-disaster HTML paths are home and home.html with 7,083 bytes of input and 229 extracted characters in total.

Of 31,316 WikiMed HTML forwarders, 31,122 resolved through the app-like local redirect lookup. The 194 unresolved stubs emitted 4,889 characters in total. Screening those separately found one Unicode separator event on one stub.

## Findings ranked by WikiMed articles affected

Each metric counts an article once. Categories can overlap. Event counts count occurrences or source structures.

| Check | WikiMed articles | Share | WikiMed events | Post-disaster articles |
| --- | ---: | ---: | ---: | ---: |
| A multi-cell source row spans several extracted lines | 38,073 | 52.23% | 431,944 | 0 |
| Unicode separators between letters | 12,784 | 17.54% | 45,922 | 0 |
| Later numeric cell >2 raw lines from row label | 4,499 | 6.17% | 36,582 | 0 |
| Words joined at a stripped block or attributed line break | 3,713 | 5.09% | 10,413 | 0 |
| Generated ordered-list markers disappear | 3,625 | 4.97% | 5,441 | 0 |
| Later numeric cell >2 nonblank lines from row label | 3,058 | 4.19% | 32,815 | 0 |
| Words or numbers joined at a removed citation | 290 | 0.40% | 406 | 0 |
| Literal ordinal attached to a word | 22 | 0.03% | 90 | 0 |
| Literal bullet attached to a number | 1 | 0.00% | 2 | 0 |
| Explicit HTML ordinal joined to a numeric body | 0 | 0.00% | 0 | 0 |
| Omitted cell close joins adjacent cell text | 0 | 0.00% | 0 | 0 |
| Omitted row close joins adjacent row text | 0 | 0.00% | 0 | 0 |
| U+FFFD retained in extracted text | 0 | 0.00% | 0 | 0 |
| Unresolved spacing or format entity | 0 | 0.00% | 0 | 0 |

The union of the four markup/citation seam checks touches **3,996** WikiMed articles. The three literal list-marker signals touch **23**. The wider union including formatting and normal multiline signals touches **46,725**.

WikiMed’s decoded HTML contained one literal U+FFFD. It disappeared during extraction. The byte scan found zero decoder-introduced replacements and zero matching numeric replacement entities.

## What the checks capture

- **Lost text boundaries.** The Blood pressure article contains attributed line breaks between “pressure” and “mmHg” and between “rate” and “beats”. The projected text emits those pairs without separators. HtmlText recognizes bare br forms and strips br with attributes in general tag removal. Synthetic fixtures also reproduce neighboring words joined at unsupported headings or removed citations.
- **Table geometry.** The Arterial blood gas test article has eight traced rows with a later numeric cell more than two nonblank lines from the first label. The screen traces direct cells and measured distances. Nested outer rows and unlocatable or repeated label/value phrases are outside the distance count. Of 1,459,750 multi-cell source candidates, 698,728 row projections could be located verbatim in the article text. Numeric labels and later cells were traceable on 165,653 rows selected for the distance check. Formatting-driven multiline rows may preserve their visual association in the source.
- **List structure.** The First aid article emits certification labels beginning 1.Junior, 2.Senior and 3.Special. These are literal ordinal signals. The two bullet-to-number hits in Force platform are typographic timeline years, with visible bullets around each date. The separate generated-marker signal records ordered-list numbering replaced by bullets. A synthetic explicit marker and separate numeric span reproduce fusion, while a decimal in one source text node stays a decimal.
- **Unicode separators.** The in-memory ZIM passage scorer tokenizes with Unicode letter/number runs, which already break at the measured separator glyphs. Final evidence preparation replaces U+FFFD and common Unicode spacing with ASCII spaces. The markup joins leave no glyph for that step to replace.

### Separators between letters

| Code point | Occurrences |
| --- | ---: |
| U+2013 | 29,365 |
| U+2014 | 13,729 |
| U+2011 | 1,029 |
| U+00AD | 755 |
| U+2010 | 522 |
| U+2212 | 279 |
| U+202F | 186 |
| U+2009 | 30 |
| U+2015 | 16 |
| U+200A | 4 |
| U+200B | 4 |
| U+2005 | 1 |
| U+2008 | 1 |
| U+2012 | 1 |

## Method and verification

- **Host execution and counts tested.** Local libzim Python 4.1.0 from Bastion’s .venv-npu enumerated complete user entries in storage order. The two WikiMed ranges were 0 through 322499 and 322500 through the final entry. SHA-keyed checkpoints preserved projections across an interrupted run. Every entry was accounted for. Per-article rows matched the aggregates and had unique paths.
- **Projection tested.** Reused the retrieval mirror’s HtmlText port, pass order and fixed entity set. The compiled common path matched complete projected text and detector counts for 150 sampled WikiMed articles. Sixteen extraction and detector fixtures and 21 existing mirror tests passed. Verified the Blood pressure line breaks, First aid ordinals and a split source table row directly.
- **App path reviewed.** ZIM candidate search uses the archive’s embedded Xapian index (ZimLibrary.kt lines 215–240, 355–381 and 414–432). Retrieval then decodes article bytes as UTF-8, extracts and chunks the text, and ranks Unicode letter/number terms (Retriever.kt lines 115–137 and Retrieval.kt lines 197–222). Prompt normalization follows selection (Grounding.kt line 289). The study measures extracted article text before chunk selection and prompt formatting. App compile, device retrieval and embedded index token coverage are untested.
- **Screen limits.** The fixed patterns can miss cases with unusual markup. Candidate counts can include intentional formatting. Python UTF-8 replacement can group the same malformed run differently from the Java decoder. The archive sources were read in place.

Host scripts, checkpoints and article-level measurements are in the scratch folder bastion-zim-text-audit-1-resume.

## Archive identities

| Local ZIM artifact | SHA-256 |
| --- | --- |
| wikipedia_en_medicine_nopic_2026-10.zim | 718fadad40b3491be3fa8f95181a948e4d726f97a79a14e0ef1b90c6b2b03625 |
| zimgit-post-disaster_en_2024-05.zim | 0ba9bb358b768b94eb0d7920752fe356bf097de514ee61843f3a4da6cce174f8 |
