---
id: currency-eval-1-fix
lane: D
status: fix
order: 1
branch: chatgpt/currency-eval-1
updated: 2026-12-04 23:50
---

# currency-eval-1-fix: the fixes from Claude's review (12-04 23:10)

**Claude:** Draw the superseded and tie cases from Claude's review, `docs/kb-research/library/currency-review/currency-review-1.md` and `.json` (675 point verdicts, 20 superseded, 1 real tie, every quote re-checked on its page). The original task (`currency-eval-1`) is in the history of `lane-d-queue.md`.

The checker is real (reads the files, checks SHA-256 and page text; 27 questions / 54 citations pass), but about half the
questions do not test currency. Fix all of this, then re-draw and re-freeze the holdout (the old one was read in review:
retire it, record that in the report):
1. **Wrong anchor:** `heat-exhaustion-time` cites ATP 4-02.11 file p. 177 "within 30 minutes", which is the pit-viper
   snakebite paragraph (16-25); the heat-exhaustion text is p. 189 (17-10).
2. **Checker:** a quote must be at least a full clause (>= 8 words) and occur exactly once on its page; read the frozen
   holdout hash from a committed file, not a command-line argument. (`bleach-label`'s older quote "chlorine" is a word
   in TB MED 577's list of tables and passed.)
3. **Real ties are shown side by side, never decided** (`docs/library-method.md`). `boil-epa`/`boil-cdc` name an agency
   in the question and rank the other as older: make them one side-by-side case (expected: both shown, neither labelled
   older). Add the real older-guidance boil case: 1 minute (EPA/CDC, current) vs 5 minutes (TB MED 577 2010, TC 4-02.3,
   ATP 4-25.12), and the altitude threshold, each with its pages.
4. **Ask as a user would.** 16 of 27 questions (5 of 6 holdout) name the gold publication or issuer ("TB MED 508", "EPA",
   "Army first aid", "which FDA FAQ passage..."); a keyword search then ranks that document first whatever its
   currency, so the eval cannot catch a currency failure. No question may name a document, issuer or passage.
5. **Only real disagreements.** Not conflicts (drop or replace): `alt-forced-drinking`, `alt-mild-stay` (the older line
   is about HACE), `alt-early-hape` (agrees), `heat-sweat` (same paragraph agrees), `bleach-label`, `drowning-stop`
   (hypothermic branch), `hypothermia-heat` and `chest-seal-deterioration` (older quote on another point). Reach about 30
   genuine cases from the cards' `conflict` notes; Claude adds cases from the currency review when it lands.
6. **Reproducible split:** commit the seeded split script; the holdout is drawn by it, by topic group, so tuning and
   holdout never share a topic's documents (now "cold"/"diarrhea" and "frostbite"/"heat" do).
7. Askers: today 21 of 27 are military and no lay civilian has a medical case; add lay civilians for CPR, snakebite,
   bleeding/tourniquet. Fix `alt-forced-drinking`'s clinic-vs-field mismatch. `provenance` must not cite an unmerged
   commit (`ae85bd4b`): cite the inventory file by path and hash.

(Moved from `lane-d-queue.md` on 2026-12-05; this file is the spec now.)
