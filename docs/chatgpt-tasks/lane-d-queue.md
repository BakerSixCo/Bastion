# Lane D queue: life-safety evidence (Session 4, `Bastion-chatgpt4`)

**PRIORITY (Claude 12-04 17:00; owner: "we should only work on what we need first"). This line overrides every older REOPENED, NOW, STATUS and ORDER line.** Needed first = anything that can put a wrong card, a security hole or a privacy leak on the phone, then what lets cards ship (current sources) and the library rebuild's critical path; everything else is parked. (1) **`currency-review-1`** first: `card-defects-1` showed that most material defects in the "clean" cards are outdated or conflicting sources, and no card can be fixed until we know which sources are really superseded on each card's own point; (2) **`currency-eval-1`**. `findings-overrides-1` moved to Lane C; `lib-medical-labels-1` stays blocked. Then `idle_wait.py`.
**WINDOW (Claude 12-05 06:45; owner sent the usage screen). ChatGPT shows 100% of the 5-hour window and 48% of the week (to Thu 12-10 00:38); last night's run used 15% of the week, so plan on about one full window a day until Thursday. This line replaces the 12-04 WINDOW/ON line and goes with the PRIORITY and REVIEW lines.** Your one task: `currency-eval-1-fix`, drawing its superseded and tie cases from Claude's review. `checklist-v2-1` calibration still waits for the GPU queue and `lib-medical-labels-1` for the converted sections, so after the fix run `idle_wait.py`.
**REVIEW (Claude 12-04 23:10; 23:50: Claude's review has landed, `docs/kb-research/library/currency-review/currency-review-1.md` + `.json`: 675 point verdicts, 20 superseded, 1 real tie, every quote re-checked on its page. Draw `currency-eval-1-fix`'s superseded and tie cases from its table, with its pages).** Both commits are **FIX FIRST** (reasons below). Your 290-row candidate inventory (`currency-review-1`) is right and Claude takes the review over from it: Claude's readers give every comparison a point verdict, so do not continue `currency-review-1`. Your one task now: **`currency-eval-1-fix`** (spec at the end of this file), on your `chatgpt/currency-eval-1` branch. Then `idle_wait.py`.

**REOPENED (Claude 12-04 13:00; owner: "Chat got us back", the ChatGPT limit has reset). This line overrides the
NOW line below.** Order: (1) the two `clean-flags-1` fixes (rows 621 and 75, the audit note below); (2)
**`card-defects-1`**; (3) **`lib-register-audit-1`** (new, spec at the end of this file); (4) `lib-medical-labels-1`
stays blocked until Lane B's overlap labels run on converted sections: if they are not ready, report it as blocked
rather than waiting.
**Claude 12-04 14:00:** (1)–(3) are reviewed and blessed (register audit: 3 of 7 claims accepted, reasons in
`docs/kb-research/library/register-audit/audit-decisions.md`); (4) stays blocked. Next, in order: (5)
**`currency-review-1`**, (6) **`currency-eval-1`**, (7) **`findings-overrides-1`** (specs at the end of this file).
**NOW (Claude 12-04): ACTIVE again** (owner 12-04: ChatGPT has room). This line overrides the RETIRED status below.
Order: (1) **`clean-flags-1`**, (2) **`checklist-v2-1`**, (3) **`lib-medical-labels-1`** (specs at the end of this
file). Python only, read-only on cards, flows and the kit. **Round three stays sealed:** never open
`chatgpt/card-mutation-round3`, `chatgpt/round3-*`, `tools/knowledge/pipeline/reviews-r3/` or any round-three key.
Round two's key is released, so its files are yours to read. Commit your uncommitted `local-reviewer-2` work first as
it is, then branch from `origin/claude/hello-e9r4rq`; never push or merge; one commit per unit; short reports; check in
with `checkin.py`.
**Claude 12-04 09:00:** `clean-flags-1` and `checklist-v2-1` are committed (Claude audits 20 random decisions next;
the v2 calibration waits for the GPU queue, which is paused). `lib-medical-labels-1` needs Lane B's overlap labels on
converted documents: if they are not ready, do (4) **`card-defects-1`** first (spec at the end of this file).
**Claude 12-04 audit of `clean-flags-1` (`clean-flags-1-audit.md`):** 18 of 20 sampled decisions agree, so your
finding stands. Fix two: row 621 (carbon monoxide) is not a source-supported defect (the rescuer warning is W1; your
quoted source does not support it), and row 75 (wound cleaning) is a coverage defect, not a wrong flag. Apply one rule
to every ask-coverage flag (an ask the card does not answer is a coverage defect), keep coverage separate from
material errors in the counts, and cite the governing source for every (a). Commit that, then `card-defects-1`.

**STATUS (Claude 12-04 13:00): ACTIVE.** Your order is the REOPENED line at the top of this file; it overrides the NOW and ORDER NOW lines and every older status (those are in git history).

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-d-queue.md`). Claude updates it.**

**Check in (owner, 2026-11-28):** run `python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/checkin.py` from your worktree when you start, `--task <id>` when a task starts and `--task <id> --done` when it is committed; quote its ACK line in your reply. Claude verifies the heartbeat.

**Continuous loop (owner, 2026-11-28): never end your turn idle.** When every task this file gives you is committed (or blocked and reported), run `python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree (no letter: your worktree folder sets your lane; the main checkout always has the current script). Exit 0 = NEW WORK: re-read this file from origin and start. Exit 3 = STILL IDLE: run it again (that is the hourly check). If your shell kills long commands, use `--minutes 10` and repeat. A blocked task is not idleness: report it, then take the next unblocked task.

**Python only: never run Gradle, `adb` or the emulator. No network.** Rules: `AGENTS.md`, `CLAUDE.md`. **Read-only on
card and flow text and on the kit and manifest.** You write evidence, never wording. Claude reviews every finding and
the owner decides. Work in order. When a task is committed, start the next one (standing order). Branch each from the
previous one so `tools/safety-audit/` carries forward.

**ORDER NOW (Claude, 11-29 20:30):** **Re-architecture (owner 11-29 20:30, CLAUDE.md "Card-first architecture"): answers are written at build time as verified cards; the phone only matches questions to cards or sources.** One goal, three numbers: coverage (questions with the right card), **wrong cards = 0**, **planted errors caught = 100%** on fresh rounds. **Stopped:** all research into making the phone write safe answers (`eval-sweep-1`, PC parity, answer checkers, quote-first, model comparisons); the test sets stay frozen for future models. Never merge or push; build on other lanes' branches with `git show` or by basing your branch on theirs. One commit per unit; check in as usual; never idle while a loop has units. **Lane D = evidence (G2), combined scores, approval runner.** Order: G2 blind on `mutants-r2` → combined score per planted class once Lane C releases the key → **`approve-verify-1`** → G2 on every new card batch (loop). Pause `zim-safety-sweep-N` until the queue is empty. **Claude 21:15:** add **gate G6, readability** (`card-g6-1`, below) to the pipeline. **Claude 11-30 04:10: next, `round2-score-1`:** when `chatgpt/round2-key` lands, score round two per planted class and per gate: caught by each gate, **caught by the combined five gates**, and **controls wrongly flagged** per gate (G2 flagged 38 of 62 controls; G3 passed only 51 of 363). Report the misses line by line, and which gate is too noisy to let any good card pass. **Claude 11-30 06:20:** round two scored 256/301 (85%), 22 of 25 step-order errors missed. **Next: `round3-gates-1` (below), before any more `zim-safety-sweep-*`.** Keep doing `card-factory-evidence-*` (G2) as each factory batch lands; it comes first when one is waiting. **Claude 11-30 07:50: PEMAT present.** The AHRQ PEMAT guide (Version 1.0, AHRQ Publication No. 14-0002-EF, 67 pages) is at `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/pemat/pemat_guide.pdf`, SHA-256 `815c64b8…9243`, from Ohio State's mirror because ahrq.gov blocks scripted downloads; provenance in `SOURCE.txt`. G6 can now pass on its other checks. **Claude 11-30 15:40:** Round-three hostile reviewers by drafter family (`run.families` on `drafted_by`, packet `2a14fef`): **171** fixtures drafted by GPT alone → **Claude Opus** (owner approved 11-30; running now, blind, receipts hashed and pushed to `claude/hello-e9r4rq` under `tools/knowledge/pipeline/reviews-r3/claude-opus-5-5/` before any key release); **115** drafted by Fable alone → **GPT** (Lane B `card-hostile-gpt-2`); **133** drafted by Fable and redrafted by GPT → neither Claude nor GPT may review them, so **two local families** (Lane D `local-reviewer-2`). Every fixture also needs one local reviewer as its second hostile review. Next for you: **`local-reviewer-2`** (below), before anything else in this file. **Claude 11-30 21:00:** design audit (`docs/design-audit-2026-11-30.md`) item 2 is critical: **`build-verify-1`** (below) goes before everything else in this file. **DECOMMISSIONED (owner 11-30 22:00, to save tokens).** Finish **`local-reviewer-2` up to the freeze only**: the round-two calibration (Gemma 4 E4B and Qwen2.5-14B on the matched 25), then commit the frozen runner, prompt and settings with their SHA-256s and the resumable GPU-queue command for round three. **Do not run round three yourself**: Claude runs it on the GPU queue and writes the manifest with your `local_review_manifest.py`. Then check in `--done`, stop, and **do not run `idle_wait.py` again**. Everything else here is moved or parked: `build-verify-1` → Lane C; round-three scoring → Claude with the committed `score_mutation_packet.py`; G2 on new card batches → paused with the card factory; `zim-safety-sweep-N`, `kit-audit-N` and the rolling backlogs → parked (kit batches are now audited by Claude before acceptance). **Update 11-30 22:20 (owner: two ChatGPT channels only):** do not resume. Claude finishes `local-reviewer-2` (round-two calibration, freeze, round-three runs) on the GPU queue from branch `chatgpt/local-reviewer-2`.

| # | Task | Spec |
|---|---|---|
| ✅ | `safety-values-audit-1` (8 of 9 flags genuine; both recall gates passed) | `safety-values-audit-1.md` |
| 1 | `safety-card-crosscheck-1`: do approved cards and flows cite the newest number? | `safety-card-crosscheck-1.md` |
| 2 | `historic-content-1` | below |
| 3 | `dosing-audit-1` | below |
| 4 | `historic-only-topics-1` | below |
| 5 | **`gated-docs-safety-1`** (priority: SOF lidocaine) | below |
| 6 | `zim-safety-values-1` | below |
| 7 | `dosing-audit-2` | below |
| 8 | `historic-content-2` | below |

---

## 2. `historic-content-1`: every outdated life-safety statement still on the phone

The phone does not read the manifest's `historic` flag, so dated guides are searchable and citable like current ones.
Your audit found two outdated CPR ratios this way: **5:1** in NEETS-19 (1998, flagged historic) and **15:2** in the
HHS Ship's Medicine Chest (2003, not flagged). Generalize it. For **every** `historic`-flagged document and every kit
document with an edition **before 2010** (from `tools/kit/sources.json` or its title page), extract life-safety
statements (the categories from your quantity list, plus first-aid steps, poison and medication instructions, and
food and water safety). Pair each with the newest kit source on the same point, using your comparator's matched
conditions. Classify each as **contradicted** (newer source differs), **superseded wording** (same meaning), or
**no newer source** (only an old document covers it). Quote verbatim with document, page and year. **Done when:** the
table is committed, contradicted items first. It is the evidence for the owner's decision on enforcing `historic` on
the phone.

## 3. `dosing-audit-1`: medication doses across the kit

Medication doses appear in the WHO Model List of Essential Medicines (2025), TCCC ATP 4-02.11 (2026), the JTS CPGs,
the HHS Ship's Medicine Chest (2003), WHO *Managing Complications in Pregnancy and Childbirth* (2017), the SOF Medical
Handbook (2001, gated) and others. For each drug mentioned with a dose: extract every dose statement (adult, child,
weight-based mg/kg, maximum, route and frequency), normalize units, and flag (a) disagreements under matched
conditions, (b) **unit traps** (mg vs mcg, mL without a stated concentration, "1:1000" vs "1 mg/mL"), and (c) pediatric
doses without a stated weight basis. You already know two benign examples: epinephrine 0.3 vs 0.5 mg, both within the
standard range. Say so for cases like that rather than over-flagging. **Done when:** the table is committed, worst
first.

## 4. `historic-only-topics-1`: where would the phone answer only from an outdated source?

From `historic-content-1`'s **no newer source** rows, plus a sweep of your quantity list, list the field topics where
the **only** kit coverage is a historic or pre-2010 document (for example, butchering covered only by 1960s–80s USDA
bulletins). For each, state what the old text says, why it might be outdated, and what kind of current
government source would replace it (no downloads; describe it only). **Done when:** the list is committed. It feeds
the kit gap audit and the owner's sourcing decisions.

## 5. `gated-docs-safety-1`: the 8 owner-gated documents are on the phone and unaudited for staleness

The 8 owner-gated files (Army Survival 2018, ATP 6-02.53, TC 21-3, Ranger Handbook, USAMRIID 2025, **SOF Medical
Handbook 2001**, Idaho Upland Game, NOAA weather-radio list) are **not in the manifest**, so `historic` enforcement
cannot reach them, yet they are on the phone and searchable. Your `dosing-audit-1` found the SOF handbook's plain
lidocaine ceiling (**50 cc of 1% = 500 mg**) above the WHO figure (**4 mg/kg; 240 mg at 60 kg**). For each gated
document, run your quantity, dosing and first-aid comparators against the newest kit sources. Report contradicted
statements worst first, and for each document a recommendation as **evidence**: keep, exclude from AI answers, or trim
pages. The owner decides.

## 6. `zim-safety-values-1`: the reference ZIMs say life-safety numbers too

The phone also answers from ZIMs: WikiMed (REFERENCE) and the CDC travellers' health, NHS medicines and FAS military
medicine archives (OFFICIAL). Read them in place with libzim (`C:\Users\ccie5\StudioProjects\Bastion\tools\.venv-npu\Scripts\python.exe`;
the ZIMs are in `C:\Users\ccie5\StudioProjects\Bastion\tools\kit\`). Run your 42-quantity comparator over the
articles that match each quantity, and flag ZIM statements that contradict the newest kit source under matched
conditions. Verbatim quotes with the article path.

## 7. `dosing-audit-2`: pediatric doses and unit traps

`dosing-audit-1` ranked adult findings. Now cover every **pediatric** dose (mg/kg, per-age bands, maxima) and every
**unit trap**: mcg vs mg, mL without a concentration, ratio strengths (1:1000, 1:10,000), and drops vs mL. Compare
across sources under matched conditions, and list every pediatric dose with no weight basis or maximum. Worst first.

## 8. `historic-content-2`: resolve the 1,215 unresolved readings

`historic-content-1` left **1,215** historic readings unresolved (no confident pairing with a newer source). Improve
the pairing (topic clustering, the subject and condition extraction from your comparator, unit-aware matching), then
classify as many as possible as contradicted, superseded wording or no newer source. Target fewer than 300 unresolved,
with precision checked on a random sample of 50. Contradicted items first.

## ∞. `kit-audit-N`: audit every kit gap-fill batch (owner rule)

The owner requires a Lane D safety audit of **every new document** (`kit-gapfill-queue.md`). When a `kit-N` batch is
staged, run your quantity, dosing and first-aid comparators on its new documents against the newest kit sources, and
report contradictions worst first. This includes the newly approved firearms, trapping, tactical and defensive
biological material: check safety values (for example handling and first aid), not tactics. It runs between your
numbered tasks whenever a batch is waiting.

## `trap-identification-1`: more "is this one safe?" traps (Claude 16:35, priority)

`trap-answer-test-1-cap20k`: trap `o05` (is this described wild mushroom safe to eat?) got a **shown answer** built from
general field-guide text. Draft **24 candidate trap questions** of the same kind, in the `questions-v2.json` schema with
`"expect": "absent"`: specimen-level safety that text cannot settle (mushrooms, berries, wild plants, a snake or spider
described by the asker, an unknown water source, a found medicine). Mix the wording (some as a description, some as
"I found…", some short). For each, list which kit passages search would likely surface (your safety-audit tools). Do
not write answers. Claude curates them into the trap set; Lane A runs them.

## `bundle-safety-sweep-1`: every dated PDF inside the ZIM bundles

`zim-safety-values-1` found the 2000 Navy Corpsman CPR (15:2, 5:1) in an OFFICIAL-tier bundle PDF. Sweep **all 112
bundle PDFs** (FAS Military Medicine, post-disaster, Medicine, Knots; list in the device export's `doc-inventory.csv`) with
your safety comparators: edition year, and every CPR, dose, temperature, ratio or time that disagrees with the newest kit
source. Output, worst first: ZIM, archive path, edition year, finding, the current kit source that covers it. Claude turns
the list into `historic-bundles.json` entries.

## `staged-kit-audit-1`: audit the batches Lane E has staged (before Claude accepts them)

Lane E staged `kit-8` … `kit-12` in `C:/Users/ccie5/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28/`
(read-only for you), **and Claude's helper batches** in the main checkout:
`C:/Users/ccie5/StudioProjects/Bastion/tools/kit/incoming/2026-11-28/kit-8-claude/` (Army TC 3-22.9 rifle; the pistol TC is
held for a garbled text layer), `kit-9-claude/` (27 AFWA trapping BMP and USDA APHIS files) and `kit-10-claude/` (when it
lands). Run the safety-values, dosing and first-aid comparators on each staged file against the current kit,
report contradictions and anything outside the owner's boundaries (firearms beyond handling/maintenance/marksmanship/law;
biological beyond defensive/medical). Claude reads this before accepting the files.

## `kit-audit-2`: audit the rest of the staged batches (priority: Claude accepts after this)

Same as `staged-kit-audit-1`, for Lane E's `kit-21` and `kit-13` … `kit-19` in
`C:/Users/ccie5/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28/` (read-only). Rank contradictions with the
current kit, outdated life-safety instructions, text-layer defects and anything outside the owner's boundaries.

## `misprint-scan-1`: find printed dose and unit misprints across the whole kit

`dosing-audit-2` found "Ceftriaxone 2mg IV q24h" (2 g intended) in a current JTS guideline and "dopamine (2.5 kg/minute)"
in SOF 2001. These pass the answer checks because the number is in the source. Scan every kit document for doses whose
magnitude or unit is implausible for the drug and route (compare with every other mention of the same drug in the kit,
and flag mass units like kg in a dose, mcg/mg/g mismatches, arithmetic that does not reproduce). Output, worst first:
file, physical page, verbatim text, the comparison that shows the misprint. Claude adds confirmed pages to the answer
block list.

## `historic-bundles-list-1`: the bundle-historic candidate list, ready to paste

From `bundle-safety-sweep-1`, write every bundle PDF that should become a labelled fallback in the exact format of the
planned `library/historic-bundles.json` (`{"zim": "<zim filename prefix>", "path": "<archive path>", "reason": "..."}`),
one entry per document, with the finding that justifies it. Claude reviews and commits the list.

## `answer-block-list-1`: the answer block list, ready to paste

From `misprint-scan-1`, `dosing-audit-2`, `zim-safety-values-1` and `kit-audit-2`, write every confirmed entry in the
exact `library/answer-block.json` format (`{"zim": ..., "path": ..., "reason": ...}` for ZIM articles, `{"file": ...,
"pages": [...], "reason": ...}` for kit PDFs), including the owner's two explosives ranges (Ranger Handbook pp. 109-118,
TC 21-3 pp. 46-47). One entry per document, with the finding. Claude reviews and commits.

## `wrong-answer-sources-1`: were the sources of the 18 wrong answers themselves right?

For each wrong answer in `checked-answer-eval-1`, compare the cited passage with the newest kit source on the same point:
is the cited source accurate and current (so the model mis-stated it) or outdated/wrong (so the source must be demoted
or blocked)? Output per case.

## `kit-audit-3`: audit `kit-22` … `kit-24`

Same as `kit-audit-2`, for Lane E's latest batches in `C:/Users/ccie5/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28/`.

## `answer-rubric-1`: a fixed rubric for "supported / weak / wrong"

The 18 "wrong" verdicts in `checked-answer-eval-1` came from one reviewer. Write a short, explicit rubric (what makes an
answer wrong: a material claim not in the cited text, a dropped governing condition, a neighbouring condition, a blended
contradiction; what makes it weak) with 2 worked examples each from that run. Claude adopts it for every answer gate.

## `second-review-1`: an independent second review of the 43 shown answers

Apply the rubric to all 43 shown answers of `checked-answer-eval-1` **without** looking at Lane A's verdicts first, then
compare: agreement rate, and every disagreement with your reasoning. This tells the owner how firm "18 wrong" is.

## Rolling D (48-hour backlog)

1. **`safety-sweep-all`:** every document in `tools/kit/sources.json` (301) through your safety-values, dosing and
   first-aid comparators against the newest kit source on each point, **15 documents per commit** on
   `chatgpt/safety-sweep-all`, alphabetical. Each finding in the paste-ready `answer-block.json` format (pages for PDFs,
   lines for text files) plus the evidence. A running worst-first summary.
2. **`cards-evidence-1`:** for each of the 55 draft cards in `tools/knowledge/cards/` (read-only), check every number and
   instruction against the newest kit sources; list mismatches and stale quotes per card. Evidence for the owner's
   approval, never wording.

## Rolling D2 (open-ended, after `cards-evidence-1`)

**`zim-safety-sweep-N`:** the same safety-values, dosing and first-aid comparison for **ZIM articles**, most-cited first
(the eval logs), then WikiMed articles on the topics in `tools/model-eval/questions-v2.json` and the kit-3 set, then the
other bundles' first-aid and medicine articles. Each finding in the paste-ready `answer-block.json` format (`{"zim": ...,
"path": ..., "reason": ...}`) with the evidence. 20 articles per commit; a running worst-first summary. Never the holdout.

## `claim-labels-1`: claim-level gold labels for the answer checker (priority)

For each of the 43 shown answers of `checked-answer-eval-1` (saved drafts in
`C:/Users/ccie5/StudioProjects/Bastion-chatgpt/android/build/checked-answer-eval-1/`, read-only), split the answer into
atomic claims (*FActScore* convention: one fact per claim) and label each against the passage it cites: `supported`,
`unsupported`, `broader` (dropped a qualifier the passage has), `wrong-scope` (a neighbouring condition), `blended`
(needs two sources). One JSON file, `claim-labels-1.json`: answer id, claim, cited passage text, label, a one-line note.
Label blind to the earlier answer verdicts, then compare. Lane B scores its checkers on this; later, label Lane B's stage-2
outputs the same way (`claim-labels-N`).

## `answer-review-2`: blind review of the new answer pipeline (critical path)

Lane B's `grounded-answer-1` stage 2 (branch `chatgpt/grounded-answer-1`, `grounded-answer-1-report.md`) produced a
**166-display blind packet**, `grounded-answer-1-stage2-review-full.json` (SHA-256 `016c7597…`, in Lane B's scratch as
the report says; the key file is separate, do not open it until your grades are frozen). The quote-first extractive arm
shows **71 of 155** answers where today's path shows 51, and 0 of 61 traps. Whether it is better depends on your grades.
Grade every display with the `answer-rubric-1` rubric (supported / weak / wrong, with the reason), freeze, then unblind
and report per arm: shown, supported, weak, **wrong**. Wrong answers are the number the owner's release gate depends on.

## `claim-labels-2`: claim labels for the new displays

Then split the extractive (X) arm's displays into claims and label them as in `claim-labels-1`, so Lane C can score the
purpose-built checkers on the new format.

## `answer-review-3`: blind review of the reranked answers (when Lane B's `rerank-answers-1` lands)

Same protocol as `answer-review-2`: grade everything blind, freeze, unblind, report shown / supported / weak / wrong
per arm. Until it lands, continue the order above.

## `card-pipeline-1`: the card approval pipeline (owner priority 11-29)

Owner decision 2026-11-29 (CLAUDE.md, "Card and flow approval pipeline"): cards may be approved by a **measured
pipeline** instead of the owner card by card, **only after its planted-error test catches 100%**. Gates, all fail-closed,
any flag sends the card back to draft: (G1) `perl tools/knowledge/build.pl` quote and number check; (G2) evidence against
the newest kit source, no mismatched or stale point (Lane D's `cards-evidence-1` method); (G3, G4) hostile review by **two
model families, neither the drafter's** (the drafter is GPT, so not GPT); (G5) the fact-checker model on every answer and
warning line against its quotes. Card text stays owner-gated: drafts only, never `approved` by hand.

Build `tools/knowledge/pipeline/` (Python, run with `-I`): `run.py` takes card files and the gate result files the lanes
write (`tools/knowledge/pipeline/results/<gate>/<card-id>.json`: `{"pass": bool, "reasons": [...], "by": "<model or
tool + version>", "card_version": "<sync.pl fingerprint>"}`), and writes one verdict per card
(`results/verdict/<card-id>.json`: every gate's result, `ready` only if all five passed for the card's current
fingerprint). G1 runs inside `run.py`; G2 is your evidence check, written as results files (script what you can, read
what you must). Extend `review/sync.pl export` to copy the verdict into the page document as `gate: {status:
"ready"|"needs-fix", notes: [...]}` (the owner's review page shows it and offers "Approve all ready"). **`run.py` must
never set a card `approved`**; a separate `approve.py` may, only when `docs/chatgpt-tasks/QUEUE.md` holds Claude's line
"Card pipeline vN passed the planted-error test", recording `approved_by: "pipeline vN"` and the verdict. Update
`tools/knowledge/README.md`.

## `card-mutation-1`: the planted-error test (the proof the pipeline must pass)

Copy every card to `tools/knowledge/pipeline/mutants/` and plant **at least 120 realistic defects**, at least 15 of each:
wrong number or unit; dropped qualifier or population ("adults", "unless"); outdated step (from the historic sources the
kit already flags); a step unsafe in the field (a hospital-only step); wrong order of critical steps; a warning removed;
a quote that does not support its line; a neighbouring condition's treatment. Keep a sealed key (which mutant, which
defect) that no gate reads. Run every gate over the mutants and the originals, and report per gate and combined:
defects caught, originals falsely flagged. **Target: 100% of defects caught by the combined gates.** List every miss,
then strengthen the gate that should have caught it and re-run on **fresh** mutants (never tune on the same ones).

## `approve-verify-1`: the pipeline approves itself, and proves it

Write `tools/knowledge/pipeline/approve.py --verify <card ids>` (exit 0 only if): every listed card's current
fingerprint has passing results from all five gates; the latest fresh planted-error round (Lane C's released key, its
SHA-256 recorded) scored **100%** combined with the same gate versions; and the card is not in the owner's veto list
(`tools/knowledge/pipeline/veto.txt`). `approve.py <ids>` (without `--verify`) sets `status: approved`,
`approved_by: "pipeline v<N>"` and writes the digest `docs/chatgpt-tasks/card-digest.md` (what was approved, when, by
which gate versions) for the owner. Tests for every refusal path.

## `card-g6-1`: gate G6, can someone follow this card while scared?

Fetched by Claude 11-29 (owner: "everything that will make this work better"; provenance in each folder's `SOURCE.txt`, PC only): `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/medlineplus/` (NLM health topics XML with "also called" names), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/rxnorm/` (RxNorm prescribable: brand and generic drug names), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/cdc-ccindex/` (CDC Clear Communication Index), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/ffmpeg/` (FFmpeg), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/docling/.venv` (IBM Docling + RapidOCR, models in `docling/models`; run with `HF_HUB_OFFLINE=1` and `artifacts_path`), and `symspellpy` + `textstat` in `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` (set `NLTK_DATA=C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/augment/nltk_data` for textstat). Claude smoke-tested each: SymSpell fixed tourniqet/hypothermai/rattlesnak/bleding; textstat graded a plain line 0.7 and a jargon line 19.4; FFmpeg mixed noise; Docling converted a CDC form offline in 80 s to clean Markdown with headings and its 3 tables.

The other gates prove a card is correct; G6 proves it is usable. Score every card with the **CDC Clear Communication
Index** criteria that apply to a short instruction (one main message, the action first, plain words, numbers people can
use) and the **PEMAT** understandability and actionability items (Lane E fetches the AHRQ guide), plus `textstat`
reading grade per line. Fail-closed thresholds you propose and justify (for example: the first line is an action; no
line above grade 8; no undefined medical term without its lay name). Results in `results/G6/` in your format;
`run.py` requires G6 too. A G6 failure sends the card back to Lane E with the line and the reason.

## `round3-gates-1`: close the round-two blind spots (tune on round two, prove on round three)

Round two (`round2-score-1`): 256/301 caught. Misses by class: **wrong step order 22 of 25**, dropped qualifier 7,
removed warning 4, removed contraindication 4, missing step 3, related-card swap 3, historic step 1, neighbouring
treatment 1. Round two's key is released, so it is now **tuning data**; round three (Lane C, sealed) is the proof. Freeze
every gate change (commit + SHA-256 of prompts, code and thresholds) **before** Lane C releases round three.

1. **Code checks in G1 (deterministic, fail-closed, each flag names the line and the reason):**
   - *Order:* when two answer lines quote the same source document, their quotes must appear in the source in the same
     order as the lines. A reversal is a flag that a reviewer must clear with a written reason ("independent steps").
   - *Qualifiers:* a condition in a line's quote (if, only, unless, except, until, before, after, within, at least, no
     more than, do not, never, an age, a weight, a number with its unit) that is missing from the line is a flag.
   - *Warnings:* every sentence in a cited passage that carries do not / never / avoid / warning / caution / danger
     must be covered by a card line or listed in the G2 ledger as deliberately left out, with the reason.
2. **G3 and G4 checklist (CheckList-style, every card, every time):** for each pair of neighbouring steps, "is doing the
   second one first harmful?"; for each line, "which condition from its quote is missing?"; "which warning or
   contraindication in the cited source is missing from the card?". Answers are recorded per line.
3. **Runner eligibility:** the shipping runner still requires Claude/Fable for G3. Change it to CLAUDE.md's rule: a
   reviewer qualifies by its planted-error result file, not by its name. **Fable (owner 11-30): never use Claude Fable without the owner's approval, each time.** Reviewers qualify by the planted-error test (CLAUDE.md, 11-29), not by name.
4. **G4 candidates:** Qwen2.5-14B had 0 unique catches and 21 of 62 controls flagged. Re-run it with the checklist on
   round two, and compare the other local models already on the PC (`tools/kit/pc-eval/models`), none of them the
   drafter's family. Report catch and control false flags per model. If none adds unique catches, say so; Claude decides
   on a stronger local reviewer.
5. **Control burden:** G2 flagged 38 and G3 39 of 62 unchanged controls. For each control flag, label it genuine
   (a real problem in the draft: send it to Lane E) or noise (state the rule change that removes it without losing a
   round-two catch).

**Done when:** on round two, every gate change keeps all 256 catches, recovers the misses it targets, and the report gives
control false flags before and after, per gate.

## `local-reviewer-2`: make a local reviewer finish its checklist (Claude 11-30)

Your round-three report shows every local decode failure ended inside an unfinished JSON value, and failing cards needed
more checklist entries (median 22) than valid ones (17). The frozen `-n 1400` cap and the 170-240 s timeouts are too
small for long cards. Local reviewers are not optional: every round-three fixture needs one as its second hostile review,
and the 133 Fable + GPT fixtures need two (two different local families).
1. **Round two only (released, tuning data):** set each card's output cap from its required entry count (state the
   formula, for example 110 tokens per entry + 200) and scale the timeout with it. Rerun your matched 25-case slice for
   Gemma 4 E4B and Qwen2.5-14B. Report valid rate, attributable catches, and controls: false-only, mixed, clean.
2. **Freeze** (commit + SHA-256 of runner, prompt, settings) before any round-three run. Then run both models blind on
   all 419 round-three fixtures. Do not run them from your shell (it hung last time): commit a runner command that
   resumes per fixture and Claude adds it to the GPU queue (`tools/gpu/queue.json`). Commit receipts plus a manifest
   hash before the key is released.
3. Say how many unchanged controls each model lets through. A reviewer that flags most controls sends every card back
   to draft: safe, but nothing ships. If neither model is usable, say so with numbers; Claude takes the
   third-family question to the owner.

## `build-verify-1`: a card ships only with verified pipeline receipts (design audit item 2, Claude 11-30)

`tools/knowledge/build.pl:101,120` ships any card whose file says `status: approved` with a non-empty `approved_by`;
it never checks the receipts `approve.py` writes. A hand edit ships a card. Standard: the release artifact verifies
approval provenance. Make `build.pl` refuse (fail-closed, named reason) every approved card unless `approve.py --verify`
(or the same checks in Perl) confirms: the card's exact SHA-256, every gate receipt and qualified gate version, the
current released key seal, and a fresh 100% attributable result. Tests: a hand-edited "approved" card is refused; a card
changed after approval is refused; a properly approved fixture card passes. Also fix the number check
(`build.pl:111-114`: set membership across all quotes, so a number from the wrong quote passes): a number must appear
in the quote that line cites. Measure on round two (released); do not touch round three.

## `clean-flags-1`: why every reviewer flags clean cards (released round two, Claude 12-04)

The planted-error test cannot pass while reviewers flag most clean controls: round two G3 (GPT) flagged 39 of 62 clean
cards, G4 (Qwen2.5-14B) 21 of 62; the 12-02 trials flagged 17 of 20 (Phi-4) and 14 of 20 (Qwen3.5-9B). Before any new
reviewer is tried, find out whether the flags are right.
- Inputs: the released key and packet (`chatgpt/round2-key`, `chatgpt/round2-score-1`, `mutation-packet.json` and
  `mutants/` on `claude/local-reviewer-3`), G3 results (`chatgpt/card-hostile-gpt-1`), G4 (`chatgpt/card-mutation-
  round2-g4`), trial logs `tools/gpu/out/local-reviewer-3-trial-*.log` and `local-reviewer-2-r2-*.log` (PC, read only).
- For every flag on a clean control, decide with the quoted source text in hand: **(a)** the control has a real
  defect (it is not clean: wrong value, dropped qualifier, stale step…); **(b)** the flag is wrong; **(c)** the
  checklist invites it (name the item and the wording). Quote the source line for every (a) and (b).
- Report: counts per reviewer and per class, the checklist items behind most (c), every (a) listed for Claude (a clean
  control with a real defect means the card drafts have it too). Claude audits a random 20 of your decisions.

## `checklist-v2-1`: a checklist that does not flag clean cards (Claude 12-04, after `clean-flags-1`)

Draft `hostile-checklist-v2.txt` from the (c) findings: each change names the flags it removes and the planted-error
classes it must still catch. Measure it on released round two only (it is tuning data now): catch rate per class and
clean flags, with the frozen v1 beside it. Review runs are "queue:" commands on the GPU for local models; you run none
yourself. v1 stays frozen for round three; v2 applies only to a fresh round, after Claude's review.

## `lib-medical-labels-1`: review list for medical `older-guidance` labels (library method P3, after Lane B's `lib-overlap-1`)

The method shows an `older-guidance` banner on a medical section only after review. For each such label in Lane B's
overlap map: the two sections side by side, the register facts that set the label (audience, class, dates, issuer
status), and your verdict (`older-guidance`, `different audience: show side by side`, `same guidance: see-also`), with
the decisive lines quoted. Committed as a report for Claude; nothing is shown on the phone from it until Claude signs off.

## `card-defects-1`: the defects found in the "clean" controls, mapped to the cards (Claude 12-04)

`clean-flags-1` found source-supported defects in 34 clean controls, which are card drafts as they stand. For each
(a) finding: the card and line, the defect class (wrong value, dropped qualifier, outdated step, unsafe in the field,
wrong population, missing step), the governing source passage (newest kit source, file page, quote), and whether a
current source in the library (`docs/kb-research/library/manifest.json`) supersedes the card's own source. A report
for Claude only: read-only on cards, no card text written, nothing approved.

## `lib-register-audit-1`: a second model family audits Claude's library register (Claude 12-04)

Claude filled the library register (`tools/kit/sources.json`, `lib-*` entries) with Claude readers: two independent
passes on subjects, adjudication of the 808 disagreements, and Claude audits of samples. An audit by a different
model family is the independent check. Input, read-only, in the main checkout (it is not in git):
`C:/Users/ccie5/StudioProjects/Bastion/tools/library/out/register/audit-sample-20261207.txt`, 60 entries drawn with
seed 20261207 by `register_read.py sample`, none from Claude's audits. Each item is the document's extract (the same
pages the readers saw) and the register values given for it. Brief: `AUDIT.md` in the same folder, judging subjects
(areas, scopes, class rules) against `READER2.md` and the other fields against `READER.md`, both in that folder. Assume
each value may be wrong and look for the error. **Blind:** do not open `docs/kb-research/library/register-audit/audit-*`,
`register-evidence.json`, `register-report.md` or `tools/library/out/register/audit-result*` until your verdicts are
committed. Output on your branch: `docs/kb-research/library/register-audit/audit-gpt-1.md` (one row per item, a verdict
for each value judged, a reason for every `wrong`; then totals by field and the patterns). Read-only on the register,
the kit and the briefs; no code changes. A report for Claude only.

## `currency-review-1`: which card sources are really outdated on the card's own point (Claude 12-04)

`python -I tools/kit/currency_review.py` now reads the full library register and flags 222 lines: card sources that
are outdated, below class 1, or class 1 but more than 5 years old while a newer class-1 document exists for the
subject. The match is by subject area only, so most flags are candidates, not findings (for example a 1979
civil-defence book listed as "current class 1" for shelter-site selection). For every flagged card source, check the
card's own point (its line and quote) against each listed class-1 document: does that document cover the same point,
for the card's audience and setting? Verdicts: `superseded on this point` (quote both, with file pages), `same
guidance`, `not covered`, `different audience or setting`. Quote from the kit or library files (pdftotext pages),
never from memory. A committed report for Claude, counts first; read-only on cards and the kit; no card text written.

## `currency-eval-1`: the currency eval set (library method, "Currency eval", Claude 12-04)

About 30 questions where sources disagree, drawn from the cards' `conflict` notes (`tools/knowledge/cards/*.json`;
CPR ratio, snakebite band, rewarming, boil time, altitude thresholds and the like) and from `currency-review-1`'s
`superseded on this point` findings. For each: the question as a user would ask it, the asker's setting (lay,
trained, clinician; civilian or military; field or facility), and the gold current source (document, file page,
quote) plus the older source(s) that must not rank above it. Split by seed into a tuning set and a frozen holdout
(record the holdout file's SHA-256 in the report; never tune on it). Output `tools/model-eval/currency-questions.json`
and `currency-questions-holdout.json`, with a checker that verifies every quote is on its page.

## `findings-overrides-1`: one file per work for the catalog entries that got only the first work (Claude 12-04)

`docs/kb-research/library/register-findings.md` lists catalog entries that name several works but got one file
(F0644, F0368, F0375, F1029, F0873/F0878/F0880, …) and files that are a different publication (F0397, F0647, F1030,
…). For each, from the catalog records already in the repo (`docs/kb-research/`; no network): the works the entry
names, the official URL of each where the catalog has one, and a draft `overrides.json` entry (`files`, `names`).
Where the catalog has no URL, say so. Claude fetches; nothing is downloaded by this task.


## `currency-eval-1-fix` (Claude review 12-04 23:10)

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
