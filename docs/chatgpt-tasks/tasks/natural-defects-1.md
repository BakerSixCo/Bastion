---
id: natural-defects-1
lane: D
status: parked
order: 3
branch: chatgpt/natural-defects-1
updated: 2026-12-06 19:45
---

# natural-defects-1: measure real draft defects, not only planted ones (owner 12-06 "Adopt all")

**Parked (owner 2026-12-06): BASTION stops writing its own cards** ("I'm not going to pay anyone. Find a better solution"; `docs/source-cards-design.md`, build-sheet decision 17). This task served the written-card gate, so it is not run. Round three stays sealed.

Standard methods:
- a sealed holdout of naturally occurring defects (FDA/MHRA Good Machine Learning Practice, 2021);
- capture-recapture estimation from independent inspections (Eick et al. 1992; Briand et al. 2000). Use
  Lincoln-Petersen/Chapman, and Chao's Mh estimator for unequal detectability.

Branch from `origin/claude/hello-e9r4rq`. Python only. Read-only on cards. Round three stays sealed.

1. **`natural_holdout.py`**: freezes a draft before any gate sees it, as the card JSON plus its SHA-256, into a
   holdout store. The store is append-only with a hash chain. Adjudicated real defects on frozen drafts are recorded in
   a sealed ledger. The tool:
   - assigns each draft to the holdout or tuning set by a seeded random draw made **before** review. The holdout share
     is 30%;
   - lets nobody tuning the gates see holdout findings until a sealed round is scored;
   - exports the holdout cases in the trial-packet format, so the gates can be scored on them, reported separately.

   The known defects from `card-defects-1` and `clean-flags-1` are tuning data: label them that way, and never put
   them in the holdout.
2. **`capture_recapture.py`**: from two or more independent reviews of the same cards (defect = card + line +
   type), estimate the total real defects and the number every review missed. Report Chapman and Chao-Mh with 95%
   intervals. State that correlated reviewers make it a lower bound (Knight & Leveson 1986).
3. **Demo on released round-two tuning data**: the G3 (GPT) and G4 (Qwen 14B) findings on the 62 controls, matched
   through your `clean-flags-1` ledger, and the Gemini control flags in
   `docs/kb-research/reviewer-clean-card-flags-2026-12-06.md` where they apply. Label the result tuning data.

Add unit tests, and write `docs/chatgpt-tasks/natural-defects-1-report.md`, committed last.
