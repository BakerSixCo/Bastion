**Verdict:** **The proposal is wrong.** Do not freeze EmbeddingGemma, open the holdout, or ship a 300M model to filter 57 titles. The plan reverses engineering gates, burns a one-shot holdout before clearing a license/runtime blocker, hides covered guides on qualified queries, and over-engineers a 2-tap catalog.

1. **Do not freeze or open the holdout now.**
   - **Reversed gates (*eval-serve parity*):** Never burn a single-use holdout before proving provenance and phone execution. Official EmbeddingGemma weights require Google sign-in under non-OSI Gemma Terms (violating the owner's no-sign-in rule and FOSS distribution), and `LiteRT-LM` loading is untested.
   - **Dangerous silence on qualified queries:** At `0.42`, EmbeddingGemma lists **nothing** for 34/37 contraindication (`"...on warfarin"`), 10/14 population, 16/22 subsymptom, and 7/11 negation queries, yet false-matches 5/6 `adjacent` topics. Because the UI only lists titles and warns `"Words not in any guide: warfarin"`, hiding *Bleeding* when a speaker mentions warfarin or pregnancy regresses below Filter A, while 5/6 `adjacent` hits violate "without more near misses."
   - **Do first:** Upgrade Filter A lexically (framing stopwords/IDF floor + static build-time lay synonyms). Only if lexical fails: prove MIT-licensed `bge-small` on-device *first*, rebuild tests with non-Google/ASR-noisy queries, untemplated adjacent negatives, and a recall bar on qualified covered queries, *then* open a holdout.

2. **Holdout pass rules (`N=25`) and failure handling.**
   - **Underpowered sample (*Clopper-Pearson exact binomial bounds; ISO 2859 acceptance sampling*):** `N=25` cannot certify ≤5% error: **0/25** leaves an 11.3% one-sided 95% upper bound (certification needs `N≥59` at 0 errors; `N≥93` at ≤1), while ≤1/25 carries 27% consumer risk at 10% error and 36% producer risk at 5% error. Require **0/25** provisionally (≥2/25 fails), or expand to ≥60–100 untemplated uncovered queries before opening.
   - **If failed (*pre-registered confirmatory testing*, Hastie et al.; Dwork et al.):** The holdout is **spent**. Keep Filter A; never retune floors or swap models on an opened holdout—collect a fresh holdout first.

3. **Method and interpretation flaws.**
   - **Single-name `MaxP` (*contextualized indexing*, BEIR; *Dai & Callan MaxP*):** Embedding bare subheadings (*"Symptoms"*) without page titles loses subject context and favors heading-rich pages. Embed `"Page Title: Heading"`.
   - **Post-hoc floor on 27 two-template items + template leakage (*OOD evaluation*, Hendrycks & Gimpel):** `"how to make X"` artificially depresses uncovered scores (`0.272` median), whereas `adjacent` near-misses crossed `0.42` 5/6 times. Meanwhile, Filter A's 30% uncovered score is largely a template artifact (`"first"` and `"aid"` match *"First aid"* headings under OR matching). Reusing those two templates in the holdout tests template overfitting, not generalization.
   - **Same-vendor circularity (*Cranfield/TREC methodology; LLM family bias*, Panickssery et al.):** Gemini FAQ paraphrases favor Google's Gemma (`bge-small` led raw recall, 85/87 vs 82/87) and omit spoken/ASR errors.
   - **Eval-serve skew (*Sculley et al.*) & UI mismatch:** A `0.01`-step PC `bfloat16` cosine cliff drifts under mobile `fp16`/`int8` quantization, and dense synonym hits break token-level `"Words not in any guide"` reporting.

4. **300M model in release vs. Filter A.**
   - **Wrong call.** Established practices:
     - **Economy of Mechanism / Safety-Critical Simplicity (*Saltzer & Schroeder; Leveson; IEC 61508*):** Do not keep a 10.5 MB C++ ML runtime in release plus a ~150–600 MB USB-sideloaded model—adding missing-asset, RAM, latency, and license risks—to filter 57 titles already 2 taps away.
     - **Controlled-Vocabulary Entry Terms (*Lancaster; NLM MeSH / MedlinePlus vocabulary*):** Attach curated lay synonyms to the 57 pages at build time (<100 KB, deterministic, git-auditable) plus stopword/IDF gating on Filter A.
     - **Rules of Machine Learning Rule #1 (*Zinkevich*):** Do not ship ML where deterministic heuristics suffice.
