### (1) Verdict: Too harsh statistically, yet too weak on real-world validity

The rule is **too harsh** in sampling form (`c=0` across 1,440 plants) and **too weak** on real-world validity.

First, zero-acceptance plans have punitive operating characteristic curves: even an S-tier pipeline at 0.1% true miss rate fails 76% of attempts. Across 1,440 synthetic plants, tiny label noise causes deadlock, blocking safe cards from shipping. This contradicts the owner's matcher standard: zero cannot be certified—only an upper confidence bound (UCB).

Second, it ignores two larger risks:
- **False-positive base-rate trap:** At 40% pre-review defects, `P(defect|approved) = 0.40·FN / (0.40·FN + 0.60·(1−FP))`. With 95% clean rejection (like the current reviewer), a 1% miss rate yields **11.8%** defective approved cards.
- **Synthetic-to-natural shift:** Perfect recall on single synthetic plants does not prove recall on subtler natural LLM errors, yet the expert audit lacks pass/fail bounds.

### (2) Proposed S-Tier Method

Replace two zero-miss planted rounds with a **two-stage, risk-stratified acceptance protocol** (Clopper-Pearson 95% one-sided UCBs targeting `<1%` critical risk) plus continuous statistical process control.

**Round design & sizes (frozen gates, one sealed run per stage):**
- **Stage 1 (Planted test):** **720** planted cards (60/class) blindly mixed with **240 human-verified clean controls** (960 total). Stratify into **Tier 1 Critical** (8 classes, 480 cards: wrong number/unit, age/weight band, removed contraindication/warning, outdated/hospital-only step, neighboring treatment, unrelated quote) and **Tier 2 Major** (4 classes, 240 cards: dropped qualifier, missing step, related-line swap, wrong order).
- **Stage 2 (Natural-defect audit):** Run frozen gates on real drafts; draw **300 random approved cards** for blinded dual-clinician review (third resolves ties).

**Pass criteria (95% one-sided UCB):**
- **Stage 1 recall:** `<=1` Tier 1 miss (UCB `<=0.99%`), `<=2` total misses (UCB `<=0.87%`), `<=1` per class (UCB `<=7.7%`). Passes ~90% at 0.1% true miss rate; rejects >97% at 1.0%.
- **Clean-card ceiling:** `<=60/240` verified clean controls flagged (`<=25%` observed, UCB `<=30%`), keeping approved defect rate `<=FN` (~0.94% at 1% FN) and preserving throughput.
- **Stage 2 precision:** `0/300` critical defects (UCB `<=1.0%`) and `<=2/300` major defects (UCB `<=2.1%`).

**Misses & bad plants:**
Pre-qualify plants before execution (independent annotator check; dual-check 15%, `κ>=0.85`). Never drop plants post-hoc upon a miss. Blinded adjudicators review misses mixed with decoys: exclude confirmed invalid plants and recompute UCBs on valid counts, but `>2%` invalid rate voids the round to fix planting. Every confirmed miss requires root-cause analysis; any deterministic gate bug fails the round regardless of count.

**After a failure:**
Move the failed set into dev/regression (never reuse for certification). Fix root causes, re-freeze all five gates (models, prompts, code, thresholds), and run fresh sealed rounds.

**Post-approval monitoring:**
- **Blinded canaries:** Inject verified plants continuously at 5% of volume; any Tier 1 canary miss pauses auto-approval.
- **Ongoing clinical audit:** Blinded dual-review of 5% of newly approved cards (min 50/month, oversampling new topics) with a CUSUM/SPRT circuit breaker halting approval if defect rate trends `>0.5%`, any critical defect escapes, or flag rate shifts `>10` points.
- **Change control:** Any model, prompt, threshold, or source-schema update triggers fresh re-certification.

### (3) Main Risk of This Proposal

**Correlated natural blind spots plus offline recall lag.** Accepting `<1%` UCB tolerates small residual risk; worse, if a drafting model develops a *new systematic error* outside the 12 planted classes that fools both model families, canaries stay green until monthly audits catch it—after flawed cards already ship to offline phones where recalls are slow.
