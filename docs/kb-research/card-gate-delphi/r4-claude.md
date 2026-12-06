**Claude (sealed before reading the others, 2026-12-06)**

1. **When to switch.** Keep the census until a clean baseline has been earned. The release claim (at most 1% wrong at 95%) needs about 299 randomly checked cards with 0 material defects (the rule of three: 3/n). Today's 55 cards, if clean, only show about 5.3% or less. So run the census to about 300 approved cards (about 60 hours per clinician). Then switch to sampling, but only if the gates' misses against the clinicians are 0 critical and the major rate fits the bound.
2. **Always human.** Every card whose hazard register has a catastrophic or critical line: drug doses, airway, bleeding, anaphylaxis, CO, hypothermia, and anything with numbers a person acts on. Keep that set small by splitting cards, so that a critical line lives in a short, focused card rather than in many long ones. New and revised cards in those topics are always checked, and two clinicians check the highest-severity ones.
3. **Sampling.** Use acceptance sampling by attributes under ISO 2859-1 / ANSI Z1.4.
   - Each pipeline release batch is one lot. Draw a random sample, stratified by topic, with about 10% seeded defects in the clinicians' queue.
   - Use normal inspection, and tighten on any material defect: the lot goes back, a root cause is found, and the next lots get double samples. Use reduced inspection after 10 clean lots.
   - Pool all audited cards for the running claim, for example 0 defects in 600 sampled cards gives 0.5% or less.
   - What a sample can honestly claim is a bound on the defect rate of the approved population. It does not show that any single unsampled card is correct. Say so in the release notes.
4. **The 55-card census.** It is the first natural-defect measurement. Compare every clinician finding with the gate findings. That gives the gates' real miss rate on real drafts, which planted errors cannot give, and it checks how well the planted errors match real ones.
5. **Better methods.** Nothing beats acceptance sampling with risk stratification for this. Continuous sampling plans (Dodge's CSP-1) fit a steady stream of cards better than lots. Use them once cards flow continuously.

SWITCH TO SAMPLING after about 300 clean census cards; always-human for critical-hazard cards.
