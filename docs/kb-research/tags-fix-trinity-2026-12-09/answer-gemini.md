### 1. Diagnosis (Ranked by Contribution)

1. **Max-pooling inflation + permissive `0.63` tag gate (drove `nothing listed` 142→102/222).** Expanding ~4 page names to ~30 vectors per page inflates the sample-maximum null cosine (multiple-testing bias), while conversational "situations" share stylistic register with lay uncovered queries. Lowering the threshold to `0.63` on *any* `<20%`-DF tag word turned generic symptom overlaps (*fever, rash, pain*) into false listings.
2. **Lexicon pollution of `"Words not in any guide"` (drove `honest` 222→195/222).** `hybrid` listed pages on 80/222 uncovered units yet hit 222/222 `honest` because every leak flagged an unknown topic word against verbatim `names + text`. Including LLM tag words in the known lexicon silenced that warning on the exact words opening the `0.63` gate.
3. **Closed-world decoy gating (199 decoys tuned on 60 Gemini dev lines; drove `detail` 57 vs. 61 and OOD miscalibration).** 199 points cannot tile open-world OOD space on fresh topics, yet veto valid `detail` queries when an unmentioned medicine or gear pulls the query embedding toward a decoy (confirmed when `revised` dropped the tag gate and `detail` rebounded to 88 vs. 86).
4. **Unfielded lexical scoring, 20% DF cliff, and RRF $k=5$ (secondary `detail` loss).** Across 57 pages, 17 tags/page push core nouns (*bleeding, burn, heat*) past 11 pages (weight 0), while detail words hit off-target tags at title weight, amplified by steep RRF ($k=5$).

### 2. The Fix

Combine **Document Expansion** (`doc2query`; Nogueira et al., 2019), **Fielded `BM25F`** (Robertson et al., 2004) + **RRF ($k=60$)** (Cormack et al., 2009), and **Selective Prediction** (Geifman & El-Yaniv, 2017) using **Normalized Query Commitment (`NQC`)** (Shtok et al., 2012—post-retrieval corpus-relative specificity, replacing closed-world decoys). Uses one EmbeddingGemma query pass (`<1 ms` extra CPU math over 57 pages):

- **`"Words not in any guide"`:** Check **verbatim page `names + body text` only** (never tags/situations). Restores `hybrid`'s 100% uncovered honesty and truthfully flags unmentioned medicines/gear on `detail` queries while listing the subject page.
- **Order:** Separate Names ($N_p$), Grounded Tags/Situations ($E_p$), and Body ($B_p$).
  1. *Lexical (`BM25F`)*: Verbatim page IDF $\ln((57 - df + 0.5)/(df + 0.5) + 1)$ (no 20% cliff); field weights $w_N=3, w_E=1, w_B=0.5$.
  2. *Dense*: $s_{\text{dense}}(q,p) = \max(s_N(q,p),\; s_E(q,p) - \delta)$, where per-field max cosines use offset $\delta \approx 0.04$ to correct expansion max-pooling bias.
  3. *Fusion*: RRF ($k=60$) over `BM25F` and $s_{\text{dense}}$; ties by $s_{\text{dense}}$.
- **Listing gate (up to 5 pages; delete all 199 decoys):** From $s_{\text{dense}}$ across ranks `10..57` (excluding top-9 so related guides do not suppress each other), compute robust background $\mu_{\text{bg}} = \text{median}$, $\sigma_{\text{bg}} = 1.4826 \times \text{MAD}$, and specificity $z(q,p) = (s_{\text{dense}}(q,p) - \mu_{\text{bg}})/\sigma_{\text{bg}}$. List page $p$ iff:
  1. *Authoritative path*: $s_N(q,p) \ge 0.73$, OR (rare word in $N_p$ and $s_N \ge 0.62$), OR (rare word in $B_p$, $s_N \ge 0.62$, and $z(q,p) \ge \gamma_{\text{lex}}$—curbing `hybrid`'s 80/222 body-word leaks for `nothing listed` headroom); **OR**
  2. *Lay expansion path*: $s_E(q,p) \ge \tau_E$ **AND** $z(q,p) \ge \gamma_E$ (joint absolute similarity and peak-to-background specificity, rejecting diffuse uncovered symptom queries without requiring guide terminology).

### 3. The Current `"revised"` Plan

**Partial—do not spend `guide-challenge-3` on it.** Gating emission with `hybrid`'s name-only gate guarantees uncovered parity, **but** you cannot re-rank an empty set: it forfeits **55% of dev lay gains** (66/120 lines) wherever plain-language queries lack rare guide words and `<0.73` name cosine. Worse, sealed units require *keyword, question, AND spoken* shapes to pass together. Spoken shapes disproportionately fail `hybrid`'s name gate; cutting `tags`'s +13/−1 unit edge to +6/−1 yields exact one-sided McNemar $p = 0.0625$—failing $p < 0.05$ and burning scarce fresh test topics.

### 4. Tuning Without Overfitting

- **Data:** Pair (a) **Leave-Cluster-Out real OOD** (**Open-Set Cross-Validation**; Scheirer et al., 2013)—holding out 2–3 related guides (and vocabulary) per fold and using their covered queries as real-domain uncovered queries—with (b) $\ge 500$ adversarial near-miss uncovered units from $\ge 3$ disjoint model families (excluding the sealed-set writer), blind-audited across families.
- **Split:** `GroupKFold` holding out **entire writer families and topic clusters** jointly; evaluate strictly at the **unit level** (3-shape conjunction on covered/detail; any-shape leak on uncovered).
- **Method:** Freeze literature constants (`BM25F`, RRF $k=60$). Fit $(\delta, \tau_E, \gamma_E, \gamma_{\text{lex}})$ via **Risk-Controlling Prediction Sets / Learn-Then-Test** (Bates et al., 2021; Angelopoulos et al., 2022): retain only thresholds whose **95% upper Clopper-Pearson bound** on paired uncovered leaks vs. `hybrid` on worst-case held-out-writer folds is $\le 0$, then maximize unit lay recall.

### 5. Risks and Pre-Seal Detection

- **Large topic clusters (>9 pages) inflating $\mu_{\text{bg}}$:** *Detect:* Audit inter-page centroid cosines and check Leave-Cluster-Out recall on the largest topic cluster (shift background window to `15..57` if compressed).
- **Spoken-shape filler shifting $s_E, z$ and breaking 3-shape pass:** *Detect:* Compare per-shape score distributions across held-out writers; require spoken-shape recall parity before freezing.
- **Over-broad LLM situations ("scope drift with verbatim snippet"):** *Detect:* Run offline NLI entailment + Leave-Page-Out false-trigger checks; prune expansions firing on held-out sister pages.
- **McNemar underpowering:** *Detect:* Paired bootstrap ($N=158$ units) on held-out writers; require $>90\%$ simulated power at $p<0.05$.

### 6. One-Line Verdict

Restore verbatim `names + text` for unknown words, drop the 199 decoys, rank with fielded `BM25F` + RRF ($k=60$), and gate lay expansions via RCPS-calibrated joint cosine + `NQC` corpus-specificity ($z$-score) before unsealing `guide-challenge-3`.
