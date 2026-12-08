**1. Which design ships**
**Verdict: (c) Two-tier selective retrieval with a gated fallback — neither (a) nor (b).**
Both (a) and (b) are wrong. Option (a) fails because bi-encoder cosine measures topic overlap, not qualifier coverage ("anaphylaxis + warfarin" resembles "anaphylaxis"); setting the floor at the tuning maximum (0.815) overfits an extreme value, will leak on holdout, and drops lay recall to 44%. Option (b) fails because lay queries rarely match strictly, dumping users into the unfloored word-search fallback that returns frostbite for UTIs, breaking fail-safety.

Ship **strict lexical hits first, then a compact mobile dense retriever** (≤50–100 MB quantized; 300M is heavy for offline emergency APKs) with **offline consumer-health synonym expansion** (e.g., MedlinePlus terms) and a **calibrated abstention floor**. Also floor or remove the raw BM25 fallback so misses truly fail safe.

**2. Failure definition and bars**
**Verdict: Stratify near misses by hazard; lower the lay-recall bar.**
Treating all near misses identically violates **FMEA / hazard stratification** (ISO 14971) and IR **risk-coverage analysis**:
- **Off-topic / uncovered topics** (UTI → frostbite, plant edibility): critical failure. Bar: **≤ 1–2% (target 0%)** listing anything.
- **Same-subject + missing qualifier** (warfarin + anaphylaxis): partial-coverage hazard. Stressed users suffer **confirmation bias** and miss subtle tags; allow only with unmistakable warning headers ("Covers anaphylaxis; does NOT cover warfarin"), tracked separately (≤ 5% misleading or unflagged).
- **Wrong card above right**: **0%**.
- **Lay recall@5**: **60–70%**, not 80%. Chasing 80% forces unsafe thresholds; misses are safe once the fallback is floored.

**3. Floor calibration and Gemini/Gemma overlap**
**Verdict: Use split conformal risk control; remove the model-family overlap before holdout.**
Reading 0.815 off tuning negatives is **order-statistic overfitting** with no holdout guarantee. Use **split conformal prediction / Risk-Controlling Prediction Sets (RCPS)**: split tuning into *dev* (model selection) and *calibration* (set the floor to bound off-topic false positives at 95% confidence), then freeze model, index, and floor before opening holdout once.

Yes, Gemini paraphrases plus EmbeddingGemma create **model-family leakage** (shared phrasing and embedding priors), inflating its edge over `bge-small`. Before holdout, rebuild paraphrases using **non-Google models** and/or **public lay-health queries** (e.g., MedQuAD) for independent evaluation without human reviewers.

**4. Order of work**
1. **Fix evaluation**: split off-topic vs. missing-qualifier negatives; add independent non-Google/public paraphrases; divide tuning into *dev* and *calibration*.
2. **Make misses fail safe**: floor the word-search fallback and harden missing-qualifier UI warnings.
3. **Iterate on dev**: benchmark compact encoders plus offline synonym expansion; verify Android RAM, latency, and APK size.
4. **Calibrate and freeze** the floor on *calibration* using conformal/RCPS bounds.
5. **Open sealed holdout once** and report stratified rates with confidence intervals.
