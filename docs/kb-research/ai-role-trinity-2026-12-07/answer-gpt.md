### 1. Owner proposal — Change

Use plain search for both collections. The premise is wrong: SQLite FTS4 already searches extracted text in imported documents. Show passages with the document name, page, and “Your document” label. Say “not covered” when there’s no qualifying match. If a scanned PDF yields no text, tell the user it couldn’t be indexed. [SQLite FTS4 documentation](https://www.sqlite.org/fts3.html)

### 2. On-phone AI roles — Change

- **a. Meaning-based ranking — Test.** Compare hybrid search, which combines keyword and meaning matches, against plain search on the PC. Score built-in cards and imported documents separately. Preserve strict hits first and show passages verbatim. Measure correct passages in the top five and misleading results shown for near misses. Advance only if retrieval improves without more misleading hits, then measure latency, memory, storage, and import cost on a low-end phone. [TREC hybrid retrieval study](https://trec.nist.gov/pubs/trec30/papers/L3S-DL.pdf)
- **b. Generated answers from user documents — Drop.** Personal files can contain errors, and generation can add claims or omit conditions. If studied in debug, use fixtures with known answers to count unsupported claims, missing qualifications, and failures to abstain.
- **c. Radio card picker — Drop.** Sending the wrong approved card sends the wrong answer. For any replacement, measure wrong sends among all sends and the share of requests answered, including close lookalikes and uncovered questions. Under the owner’s rule, limit automatic replies to explicit card-ID requests or leave them off. Zero observed errors in a finite test cannot establish zero risk. [Zero-event testing](https://jamanetwork.com/journals/jama/article-abstract/385438)
- **d. Speech input and output — Keep.** Make transcripts editable before search or sending. Read the displayed text aloud and retain typed and visual controls. Test offline with wind, noise, and varied accents. Measure word error rate and check critical words, negation, numbers, and units in both directions. [NIST speech evaluation](https://www.nist.gov/system/files/documents/2021/08/03/OpenASR20_EvalPlan_v1_5.pdf)

### 3. Release chat model — Reject

Leave the 2–4 GB chat model out of release builds. Its sole release role has no demonstrated safety, and each search path works without it. Keep it in debug for evaluation.

### 4. Order of work — Accept a search-first release

Freeze the keyword rules and run the 142 near-miss negatives before building the screen. Treat 131/158 as a tuning result. Use separate held-out queries with known source sections to measure top-five success and misleading hits. Then build and verify the offline search, import, and speech flows. Test embeddings after the baseline is measured. [Standard retrieval evaluation](https://nlp.stanford.edu/IR-book/html/htmledition/information-retrieval-system-evaluation-1.html)