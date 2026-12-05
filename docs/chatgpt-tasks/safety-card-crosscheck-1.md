# Task safety-card-crosscheck-1: do the approved cards and flows state the newest numbers? (branch `chatgpt/safety-card-crosscheck-1`)

**Lane D (Session 4), after `safety-values-audit-1`. Python only; never Gradle, `adb` or the emulator.** Branch from
your audit branch:

```powershell
git fetch origin
git switch -c chatgpt/safety-card-crosscheck-1 chatgpt/safety-values-audit-1
```

Rules: `AGENTS.md`, `CLAUDE.md`. **Read-only on card and flow text**: it is owner/Claude-only life-safety content.
You must not edit, draft or propose wording for any card or flow. The output is evidence; Claude reviews it and the
owner decides.

## Why

The build checks (`tools/knowledge/build.pl`, `flows.pl`) prove every number in a card or flow is **in its cited
source**. They cannot tell whether that source is the **newest**. The 15:2 CPR case shows how an outdated but
correctly quoted number would pass every check.

## Do

1. For each quantity in your `safety-values-audit-1` table, find every card (`tools/knowledge/cards/`) and flow
   (`tools/knowledge/flows/*.json`) that states it. The built outputs are
   `android/app/src/main/assets/knowledge/{cards,flows}.json`. Record the card or flow id, the verbatim line, and the
   source it cites.
2. Compare each stated value with the **newest authoritative** kit source from your audit, and say whether the cited
   source is that newest one, an older one, or a `historic`/gated one.
3. Flag: **(a)** the value differs from the newest source; **(b)** the value matches but cites an outdated or
   `historic` source; **(c)** a life-safety quantity with no card or flow at all (a coverage gap, listed but not
   drafted).

## Done when

`docs/chatgpt-tasks/safety-card-crosscheck-1-report.md` is committed with the table of flags, each with verbatim card
and source text, document, page and year, worst first. Nothing in `tools/knowledge/` or `assets/` is modified.
