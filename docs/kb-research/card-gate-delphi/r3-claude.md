**1. RELAXED.** The clinician audits every card, so one major miss in 120 changes nothing about what ships. STRICT
mostly measures luck, and restarting costs weeks.

**2. Proven methods not yet used (ranked)**

1. **Per-card hazard analysis (ISO 14971 risk management, FMEA).**
   - What: for each card line, ask "if this line is wrong or missing, what happens?" Severity × likelihood then sets
     the line's risk class before review.
   - What it changes: critical vs major is graded per defect from a documented hazard table, not by judgement during
     plant validation. The clinician's time goes to the highest-hazard lines, and cards with a catastrophic line can
     get two clinicians (the clinical-content norm for high-risk content).
   - Worth it at 55 to a few hundred cards: yes, about 10 minutes per card, and it is the core standard for
     safety-relevant medical software.
2. **Capture-recapture estimation of the defects that remain (software inspections: Eick et al. 1992; Briand et al.
   2000; Chao's Mh estimators for unequal detectability).**
   - What: two independent reviewers inspect the same real drafts. Their overlap estimates how many natural defects
     both missed.
   - What it adds: a direct estimate of the real escape rate on natural defects, which planting cannot give. All three
     of us named that as the method's weak spot. It uses data the gates already produce (G3 and G4 findings, plus the
     clinician's).
   - Caveat: correlated reviewers make it underestimate, so it is reported as a lower bound on remaining defects.
   - Worth it: yes, it is nearly free.
3. **Sequential acceptance (Wald's SPRT; ISO 28591 / ANSI Z1.4 sequential plans).**
   - What: decide pass or fail as the evidence comes in, rather than at a fixed n.
   - What it adds: a round stops at the first critical miss instead of running all 720, and the major-class decision
     needs fewer plants on average. It saves days per failed round.
   - Worth it: modest, but cheap to implement in the scorer.

**Considered, not recommended now:** conformal risk control and Learn-then-Test (Angelopoulos et al.). These give
finite-sample guarantees on false acceptance, but they assume exchangeable labelled data and a tunable score, and our
gate is a fixed fail-closed rule with about 55 cards, so it adds little.

**3. Amend.** Keep the method. Make the following changes:
- turn on RELAXED for major errors;
- add the per-card hazard analysis, which drives severity and the clinician's focus, with a second clinician for
  catastrophic-severity cards;
- report capture-recapture as a natural-defect escape estimate with every release;
- make the scorer stop a round at the first critical miss.
