# Lane D queue: life-safety evidence (Session 4, `Bastion-chatgpt4`)

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-d-queue.md`). Claude updates it.**

**Python only: never run Gradle, `adb` or the emulator. No network.** Rules: `AGENTS.md`, `CLAUDE.md`. **Read-only on
card and flow text and on the kit and manifest.** You write evidence, never wording. Claude reviews every finding and
the owner decides. Work in order. When a task is committed, start the next one (standing order). Branch each from the
previous one so `tools/safety-audit/` carries forward.

| # | Task | Spec |
|---|---|---|
| ✅ | `safety-values-audit-1` (8 of 9 flags genuine; both recall gates passed) | `safety-values-audit-1.md` |
| 1 | `safety-card-crosscheck-1`: do approved cards and flows cite the newest number? | `safety-card-crosscheck-1.md` |
| 2 | `historic-content-1` | below |
| 3 | `dosing-audit-1` | below |
| 4 | `historic-only-topics-1` | below |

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
