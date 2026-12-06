**Capacity:** Two clinicians (10 hr/wk, 10–15 min/card) yield 40–60 reviews/wk, or **36–54 real single-reviewed cards/wk** after 10% seeded defects (18–27 double-reviewed).

**1. When to switch**
Keep census now; switch **non-critical cards only** once real-card evidence and capacity gates pass:
- **≥300/s consecutive real approved cards** pass blind census with **0 unresolved material defects** (exact 95% upper bound 1−0.05^(1/300)=0.99%; at clinician seed-detection sensitivity s=0.90, n=332).
- Frozen pipeline passes both 720-plant qualifications, 120-plant drift checks, natural capture-recapture holdout, s≥90%, and volume exceeds ~40 real cards/wk.

**2. Permanent 100% human review**
Always review: (a) **ISO 14971 critical-hazard cards** (death/irreversible harm: airway, hemorrhage, dosing, toxidromes, obstetrics, invasive procedures; dual-review highest risk), (b) **sentinel lots** (first 30–50 cards per new source, domain, or pipeline change), and (c) **gate-disagreement or changed-guideline cards**.
Keep this set small via **modular canonical reuse**: lock ~150–300 core critical cards/tables referenced by scenario cards, enforce strict FMEA severity gating, and diff-review minor edits.

**3. Sampling plan, standard, and honest claim**
Use **ISO 2859-1 (ANSI/ASQ Z1.4)** switching rules with **c=0 LQ-indexed plans (ISO 2859-2/Squeglia)**—not standard AQL alone (AQL 0.10%, n=125, c=0 bounds isolated lots only at 2.4%).
- **Lots:** Homogeneous non-critical batches of **N=1,000–2,000** (same pipeline/models/source); small lots waste effort (N=100 needs n=78 to reject >1%).
- **Sample size (Ac=0, Re=1, 95% confidence, ≤1%):** Exact hypergeometric **n=259** (N=1,000) to **n=299** / Code M **n=315** (N≥3,000), scaled by 1/s (~290–332 at s=0.90; ~6–8 weeks clears 1,000 cards, saving ~70%).
- **On defect (Re=1):** Hold the lot, run root-cause analysis, fix the gate, add a drift plant, re-run the lot, and 100% screen it.
- **Switching:** Any critical miss halts sampling for that class; 1 rejection triggers tightened/census until 5 clean lots pass; Reduced (n=125, c=0) only after 10 clean lots.
- **Honest claim:** Bounds *lot material defects* to ≤3/(ns) at 95% confidence. It **cannot** prove zero critical defects in unsampled cards—hence mandatory critical census.

**4. Using today's 55-card census**
0/55 yields a **5.3%** 95% upper bound—insufficient to stop census. Use it to compare clinician vs. gate misses (unplanted failure modes), measure dual-clinician κ and capture-recapture miss rate, calibrate FMEA severity/review times, and start the 300/s baseline.

**5. Better proven methods**
- **Canonical modules + deterministic structured tables** (dosing/thresholds rendered without LLM paraphrasing).
- **MIL-STD-1235B CSP-1 continuous sampling** (bounds long-run AOQL ≤1% for streaming production without waiting for 1,000-card lots).
- **Closed-loop post-market error reporting** (ISO 14971 surveillance tied to your revocation manifest).

SWITCH TO SAMPLING (non-critical cards only, once ≥300/s consecutive real cards—332 at s=0.90—pass blind census with 0 material defects under a frozen pipeline and volume exceeds 40 cards/week)
