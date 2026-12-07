# Library register: audience of the 911 uncoded documents — PAUSED (Claude 12-07)

**Status: paused** by the trinity's 2/3 decision (`docs/kb-research/method-trinity-2026-12-07/consensus.md`): audience
coding waits until after the HTML-only pilot. Nothing is final. `tools/kit/sources.json` (frozen) was not changed,
and no `audience-coded.json` was written (`audience.py merge` refuses while documents are pending, by design).

## Done so far

- **Definitions and method.** The coders' prompt (`tools/library/audience/CODER.md`) defines `lay`, `trained`,
  `clinician`, `official` and `unknown`. It adds edge rules taken from the register's 958 evidence-backed codes:
  textbooks, extension bulletins, volunteers, emergency managers, worker safety, regulations, military, yearbooks,
  standards, compliance guides and founding documents. The full table, with precedents and the rules added at
  adjudication, is `METHOD` in `tools/library/audience/audience.py`.
- **Evidence packets**, built by code (`audience.py packets`):
  - Files are resolved through `tools/kit/phone-plan.json` by SHA-256, as `convert.py` does.
  - Each packet holds the start of file pages 1-3, then passages that state a reader, then passages with
    purpose/audience words, all from the first 30 pages (pdftotext).
  - 907 documents have packets; **44 files are missing** (planned, not on disk), and none was guessed.
  - The packets form 46 blind batches of 20, with 40 already-coded calibration documents mixed in.
- **Coders**, both headless through `agy` on the subscription, with the same prompt and packets:
  - Claude (`claude-sonnet-5-5-high`) finished all 46 batches.
  - Gemini (`gemini-4-neon-high`) finished 38 of 46, with 0 failed batches.
  - Batches b030-b037 (160 documents) were never started, because of the pause.
- **Agreement so far**, on the 747 documents both coders answered (five categories, unknown included):
  - Raw agreement is **82.9%**; Cohen's kappa is **0.772**.
  - 486 documents were accepted on agreement, 459 of them outside the calibration set: lay 189, trained 180,
    official 70, clinician 20.
  - 257 documents were sent to adjudication.
- **Calibration** (31 of the 40 seen so far): Gemini matched the register on 27 and Claude on 27. Where the two
  coders agreed (27 documents), the agreed value matched on 26. The one miss: the JTS drowning CPG, which the
  register codes `trained` and both coders called `clinician`.
- **Adjudication** (blind to which coder said what, with a quote checked on its page by code): 213 of the 257 are
  done.
  - Results: unknown 152, trained 27, lay 18, official 15, clinician 1.
  - 27 of them use the series rule: the chapter takes the publication's own front matter from a sibling file. This
    covers the ax manual, NIST HB 44 and HB 133, the Five Millennium Canon, Low-Volume Roads, the NPS Museum
    Handbook, the Food Buying Guide and the Wood Handbook.
  - 44 documents are still waiting.
  - Most `unknown`s are series whose pages give a purpose but name no reader:
    - NPS Preservation Tech Notes and Briefs that have only the statutory "make available to government agencies
      and individuals" line;
    - Agroforestry Notes and *Inside Agroforestry* issues;
    - Library of Congress outline classes;
    - climate data tables.

## Known issues to carry forward

- **Packet fault in run 2.** A reader statement that began inside the title-page text already shown for pages 1-3
  was dropped as a duplicate. This affects 73 documents. The adjudication view shows those statements
  (`dropped()`), and `merge` lists the agreed documents that had one so they can be audited or overruled.
- **Run 1** (weak packets) was discarded. It is kept outside git (see the manifest).
- **One file is not what the catalog says:** "Earthquake Safety at Home" holds FEMA P-787, a resource catalog.
- **Inconsistent value inside one publication.** Two Food Buying Guide appendices were *agreed* `trained`. The
  rest of that guide is `official`, following the register's Appendix D precedent. Settle this when resuming.

## What remains

1. Gemini batches b030-b037 (160 documents).
2. Adjudication of the 44 documents waiting now, plus whatever the last batches add.
3. The series pass for groups still pending: medical textbooks, Home Canning, Bowditch / Pub. 229 / Pub. 249
   volumes, Engineering Geology Field Manual, MIL-HDBK-419A.
4. The unknown re-scan (`helpers/unkscan.py`).
5. `merge`, then the report, then the 40-document blind audit sample (seed 20261207).

## How to resume

1. **First, as the trinity decided:** classify from publisher and series metadata, and from front-matter rules in
   code. Examples:
   - one front-matter statement per publication, applied to all its chapters;
   - regulation text (CFR) is `official`;
   - Peace Corps Volunteer manuals are `trained`;
   - data tables and classification outlines are `unknown`.

   Use the models only for the leftovers. The committed coder outputs and adjudications below are the evidence and
   test set for those rules.
2. **To continue the existing run instead:**
   1. Copy `tools/library/audience/work/{gemini,claude}/b*.json` and `work/adjudicated.jsonl` into
      `tools/library/out/audience/` (or point `BASTION_DATA` at a checkout that has them).
   2. Run `audience.py packets` and check that `packets.json` hashes to the value in the manifest. Coding refuses
      batches made with other packets.
   3. Run `audience.py code --coder gemini`. It skips finished batches, and up to 3 workers may share the batches
      through claim files.
   4. Run `compare`, adjudicate with `helpers/adj.py` and `helpers/series.py`, then run `merge`.

## Manifest

Committed:

- `tools/library/audience/`: code, `CODER.md`, tests (21, passing) and `helpers/` (adjudication aids).
- `tools/library/audience/work/`: raw coder records with the full model responses (`gemini/` 38 batches,
  `claude/` 46 batches, about 1 MB) and the interim blind adjudications (`adjudicated.jsonl`, 213).

Not committed (gitignored, under `tools/library/out/audience/` in the main checkout):

| File | Notes |
|---|---|
| `packets.json` | Regenerable. sha256 `fb3ec006d76da7bd693887f8d2628a9a12fbfc8a3b05e37bbd997e5febe7d4e3`, 2.9 MB |
| `compare.json` | Regenerable with `compare` |
| `adjudicate*.txt` | Regenerable with `compare` |
| `adjudicate-key.json` | The blind key; do not read it while adjudicating |
| `run-*.log` | Run logs |
| `run1/` | Discarded run 1, 3.2 MB |
