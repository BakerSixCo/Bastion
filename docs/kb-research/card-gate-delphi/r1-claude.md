**(1) Verdict: right in intent, wrong in shape.** Zero tolerance for critical errors is standard: c=0 acceptance
sampling for critical defects. But the rule is harsh where harshness buys no safety, and silent where safety is
actually decided.
- **Harsh on chance.** It needs 1,440 of 1,440 catches. A gate that misses 1 in 1,000 passes only 24% of the time, and
  one badly planted "defect" that isn't really wrong fails the whole round.
- **Equal weight on every class.** A harmless line swap counts the same as a removed contraindication.
- **Measures the wrong thing.** It measures misses on synthetic plants, but the claim users depend on is "an approved
  card is wrong at most X% of the time". Natural defects (about 40% of drafts) may be harder to catch than plants, and
  nothing measures approved cards directly or watches them after approval.

**(2) Proposed rule.**
- **A. The claim.** Approved cards contain a material defect at most 1% of the time at 95% confidence. This matches
  Ask's matcher rule. Critical defects (wrong value or unit, wrong population band, missing contraindication,
  hospital-only or outdated step, unsafe order, a citation that does not support the line) have zero tolerance
  everywhere.
- **B. Validate the plants before the round** (item validation). Every plant and every control is labelled blind by
  two judges from families that run no gate, with a third on disagreement. A plant that is not a material defect is
  dropped before sealing, never voided after a miss. Each valid plant is graded critical or major for its card.
- **C. Planted-error qualification** (sensitivity, per class):
  - a round has at least 60 valid plants per class (720 or more) and at least 100 adjudicated-clean controls;
  - critical plants: 0 misses. Major plants: the upper 95% bound on the miss rate stays at or below 1% (with 500 major
    plants, 0 or 1 miss passes and 2 fail);
  - a "catch" means the deployed gate rejects the card **and** a material finding is located on the planted line, so
    a stray flag earns nothing;
  - two consecutive fresh rounds with frozen gates and pinned model versions. Any critical miss, or a breach of the
    bound, means root cause, fix, a new frozen version and a fresh round, and the count restarts;
  - spent rounds become tuning data.
- **D. Clean ceiling** (throughput, not safety). False rejections by the two-family gate on adjudicated-clean controls,
  with their 95% upper bound, at or below 25%, set before the round. This stops a "flag everything" gate from passing.
- **E. Direct validation of approved cards** (the real target).
  - Every approved card is blind-audited by two non-gate judges. While the library is in the hundreds, audit all of
    them, not a sample.
  - A qualified human (paramedic or wilderness medicine instructor) audits a stratified sample, at least 30 cards,
    weighted toward high-risk topics. Models share blind spots that more models cannot remove.
  - Release needs 0 confirmed critical defects, and the upper 95% bound on material defects at or below 1%.
- **F. After approval.**
  - Any confirmed defect in a shipped card pulls that card and triggers root cause and a fresh qualification round.
  - A new source edition sends the cards it touches back through the gates.
  - A change to any reviewer model, prompt or checker triggers re-qualification; agy and Codex models change silently,
    so the version is checked on every run.
  - Every release runs one fresh planted round as a drift check.

**(3) Main risk.** The plants and judges are models, so correlated blind spots can make both the planted test and
the audit look better than the truth. The human expert sample is the only fully independent check. If no expert is
available, the 1% claim rests on models alone, and the release should say so. Second risk: the bar may never be met,
so no cards ship; the fallback (source pages) is safe but less useful.
