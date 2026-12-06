**(1) Flaws**
- **P1.**
  - The release audit cannot exist at this scale. A 0.1% bound at 98% needs about 3,900 cards, and there are 55 to a
    few hundred, so it becomes a census by necessity.
  - Its qualification (225 per class over two rounds, 6,400 reviews per family per gate) is about 13 days per family
    per gate at 20 an hour, and any failure restarts it.
  - Expert labels on all 5,400 plants are not feasible.
  - What I keep: the 7% clean ceiling, the sealed reserve for invalid plants, and validity, expiry and revocation.
- **P2 (mine).**
  - Calling the clean ceiling "throughput, not safety" is wrong. P3's base-rate algebra is correct:
    P(defect | approved) = πm / (πm + (1−π)·sp). At π = 0.4, a 1% miss rate m and a 5% clean pass rate sp, 11.8% of
    approved cards would be defective.
  - A 30-card human sample bounds nothing: 0 of 30 still allows 9.5%.
- **P3.**
  - It tolerates a Tier-1 (critical) miss, which drops zero tolerance where it matters most.
  - Its fixed class-to-tier map is wrong. A dropped "adults only" qualifier or a wrong tourniquet order is critical, so
    severity must be graded per defect, not per class.
  - 300 random approved cards exceeds the library, and CUSUM at about 50 cards a month has no power.
  - Its math checks out: 4.74/480 = 0.99%, 6.30/720 = 0.875%, P(≤2 | λ=7.2) ≈ 2.5%.

**(2) Final proposal**
1. **The claim.** An approved card has a material defect with probability at most 1% at 95% confidence, and no
   approved card has a known critical defect.
2. **Plant validity before scoring.**
   - Two blind non-gate judges label every plant and control: material yes or no, and severity (critical or major) for
     that card.
   - Invalid plants found later are replaced from a sealed per-class reserve before scores are revealed. A valid miss
     always counts.
   - An invalid rate above 5% voids the round.
3. **Qualification:** two fresh sealed rounds, frozen and version-pinned. Each has 60 plants per class (720) plus at
   least 150 adjudicated-clean controls, about 2 days per family per gate. Results are pooled as specified in advance.
   - Critical plants: 0 misses.
   - Major plants: the 95% upper bound on the pooled miss rate is at or below 1%, and no class has more than 1 miss.
   - A catch means the deployed gate blocks the card with a finding located on the defect.
   - Clean controls: the deployed gate's 95% upper bound on false rejection is at or below 30%. At π = 0.4 and m = 1%,
     that keeps approved defects at or below about 0.95%, so the ceiling is derived from the claim.
4. **Release census.** Every approved card is blind-audited by two judges not used as gates.
   - Planted audit canaries make up 10% of the audit stream, so each auditor's catch is measured too.
   - Release needs 0 confirmed material defects and 100% canary catch.
   - A clinician reviews every card on a critical topic (bleeding, airway, anaphylaxis, dosing, CO, hypothermia) once
     one is recruited. That is the owner's call; until then the release is labelled "model-audited only".
5. **After approval.**
   - Each card carries a validity manifest: card hash, gate version, source editions and an expiry. Revocations ship in
     the next kit (USB or phone share), and the phone falls back to source pages for revoked or expired cards.
   - A confirmed defect in a shipped card pulls it, suspends auto-approval for its topic and triggers root cause plus
     re-qualification.
   - Any change to a model, prompt, checker or source policy triggers re-qualification.
   - A quarterly sentinel round of 60 critical plants (about 3 hours per family) checks for drift.

**(3) Concede / hold**
- **Conceded:**
  - the clean ceiling is a safety parameter (P3);
  - severity is labelled by judges, and the reserve replaces invalid plants (P1);
  - canaries (P3), applied here to the auditors;
  - validity and revocation (P1).
- **Held:** 0 critical misses. Failing often while the gate is imperfect is the point: each critical miss is a root
  cause to fix, and failing costs only time, because the phone falls back to sources. A census instead of sampling,
  because the population is small.
