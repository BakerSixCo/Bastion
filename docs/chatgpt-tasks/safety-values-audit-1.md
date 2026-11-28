# Task safety-values-audit-1: every life-safety number in the kit, and where sources disagree (branch `chatgpt/safety-values-audit-1`)

**Lane D (PC-light), Session 4, worktree `C:\Users\ccie5\StudioProjects\Bastion-chatgpt4`. Python only: never run
Gradle, `adb` or the emulator.**

```powershell
git fetch origin
git switch -c chatgpt/safety-values-audit-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md`. No network, no `pip install`. **This task ships nothing and writes no card or flow
text.** It produces evidence for Claude and the owner. Life-safety judgment stays with them. Stay off the
owner/Claude-only zones.

## Why

BASTION must never show a wrong answer. The checked-answer pipeline accepts a number if it appears in a cited
source, so **an outdated number in a trusted kit document is a wrong-answer path that no check catches.** Two have
been found by hand so far:

1. CPR: `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` p265 teaches **15:2** (pre-2005). Every current kit
   source says **30:2**.
2. Activated charcoal: `Army-ATP-3-50.21-Survival-2018.pdf` gives about **1 gram**, while
   `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf` gives **30–100 grams** (adult 25–100 g is standard).

The NPU conflict scan (`C:\Users\ccie5\StudioProjects\Bastion\tools\npu\out\conflicts.md`) produced about 42 flags,
which Claude judged ~95% false positives; it found the charcoal case and missed most of the signal. This task does it
systematically, code-first.

## Do

1. **Quantities**, at least these (add more with a one-line reason each):
   - CPR: compression:ventilation ratio, compression depth, compression rate, breaths-first vs compressions-first
   - choking steps for a conscious and an unconscious casualty
   - tourniquet time limits and conversion
   - water treatment: bleach drops per gallon/litre by concentration, boiling time (including altitude), iodine
     dose, chlorine contact time
   - ORS recipe; daily water need at rest and in heat; heat-stress work/rest/water
   - hypothermia rewarming (warmed-fluid temperature, afterdrop); frostbite rewarming water temperature
   - canning: pressure by altitude, acidification (vinegar 5%, lemon juice, citric acid), key process times
   - safe internal cooking temperatures; refrigerator/freezer temperatures; food after a power outage (hours, °F)
   - potassium iodide dose by age; activated charcoal dose
   - adult anaphylaxis epinephrine dose; naloxone dose
   - snakebite first-aid do's and don'ts (tourniquet, ice, cutting, suction)
   - radiation: shelter-in-place duration after a nuclear detonation
   - acetaminophen and ibuprofen maximum daily adult dose
2. **Extract, code-first,** over every kit document. Include owner-gated and `historic` documents, because they are
   on the phone and can be cited; mark them. Text: `C:\Users\ccie5\StudioProjects\Bastion\tools\kit\.textcache\*.txt`
   (PDF pages split on `\f`). If Session 3 has populated `.textcache-pdfbox\`, prefer it, since it matches the
   phone. Find candidate sentences per quantity, **keep only verbatim sentences** (substring-checked against the page),
   parse numbers and units, and normalize units (°F/°C, mL/oz/drops, g/mg). Record the population and conditions
   (adult or child, concentration, altitude) so unlike things are not compared.
3. **Group and flag:** within a quantity, flag a disagreement only when the normalized values differ beyond a stated
   tolerance **and** the population and conditions match. For each flag give every verbatim quote with document,
   page, edition year (from `tools/kit/sources.json` or the title page), tier and `historic`/gated status, and say
   which source is newer.
4. **Recall test, the gate:** the audit must surface both known cases above, with no special-casing. If it misses
   either, the method is not working; fix the method, not the test. Report precision against `conflicts.md` (how
   many of your flags are genuine on your own reading, against its ~5%).

## Files you may change

New files under `tools/safety-audit/` (extractor, tests) and your report. Nothing under `android/`. No card or flow
files. No edits to the kit or manifest.

## Done when

`docs/chatgpt-tasks/safety-values-audit-1-report.md` is committed. It has: the quantity list; the method; the recall
test passing; a table of flagged disagreements, worst first (verbatim quotes, doc, page, year, tier, which is newer);
and a short list of "no disagreement found" quantities with the sources checked. Claude reviews every flag; the owner
decides what changes.
