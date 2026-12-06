# Card review by outside experts (owner 2026-12-06)

The review runs on bakersix.com, as three sites, one per kind of reviewer, each with **one link to share**:

| Site | Reviewers | Cards | Batches |
|---|---|---|---|
| `bastion/review/medical/` | clinicians (paramedic, EMT, WEMT/WFR, nurse, physician) | 31 first-aid cards | 5, about 45 min, 2 reviewers each |
| `bastion/review/survival/` | survival, SERE, search-and-rescue and outdoor instructors | 17 (fire, shelter, navigation, signals, rivers) | 3, about 45 min |
| `bastion/review/preparedness/` | emergency managers, public health, water quality | 7 (water, food, go-kit, radiation) | 2, about 20 min |

- Each browser gets the least-reviewed batch and may take another when done. No names or emails; role and years only.
  Time on each card is recorded, so the batch sizes can be corrected from real times (the unsealed pilot).
- About 10% of cards carry a **deliberate test error** (the card gate acceptance method's seeded defects), never in
  the same batch as the card it was copied from. Reviewers are told up front, and see theirs (flagged or not) when
  they finish. The errors are kept only in the private site repository, never here.
- The pages, batches and Worker are built in the private Baker Six site repository (`review/build.py`, which reads
  `tools/knowledge/cards/` from this repository). Rebuild there when cards change.
- Links: `%USERPROFILE%\.bastion-review\links.txt` on the owner's PC (outside git).
- Results: `python -I tools/clinician-review/fetch_results.py` (owner key from `keys.json`; writes the raw results
  to `results/`, gitignored: ratings are private reviewer data and are never committed).
