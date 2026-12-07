---
id: lay-sources-1
lane: B
status: parked  # Claude is building this on claude/lay-sources-1 (owner 12-07: "as quickly and as accurately as possible")
order: 1
branch: claude/lay-sources-1
updated: 2026-12-07 06:55
---

# lay-sources-1: public-facing official sources for the source-card pilot (owner 12-06: "Proceed")

Source cards (`docs/source-cards-design.md`) use **lay-audience sources only for medical topics**. The library has 11
first-aid documents, and only one of them (FEMA P-2064 "Are You Ready?") is written for the public. This task finds
and records the pilot's public-facing sources. It is P1 of the design and the trinity's first prep step
(`docs/kb-research/source-cards-trinity/consensus.md`).

Branch from `origin/claude/hello-e9r4rq`. Python only. The phone kit is frozen until the library rebuild finishes
(owner 12-05): **do not touch `tools/kit/`**. The pilot lives in its own folder.

## Scope

- **Topics:** the 55 titles in `tools/knowledge/cards/*.json`. The goal is at least one lay source per medical topic,
  and two independent publishers where they exist.
- **Size:** 20 to 50 sources in all.
- **Publishers:** US federal only for the pilot:
  - CDC, including NIOSH;
  - FEMA / Ready.gov;
  - NOAA / NWS;
  - NPS, USFS, EPA, FDA;
  - NLM MedlinePlus **health-topic summaries only**. The A.D.A.M. encyclopedia is copyrighted, so never use it.
- **Format:** prefer the publisher's own HTML pages to PDFs (GPT's point in the trinity). Plain HTTP GET with the
  default user agent; never spoof one. If a site refuses scripts, list the URL as blocked instead of working around it.
- **Audience:** as the publisher states it (the public, workers, parents). Record the wording you relied on.

## Output

- **`tools/knowledge/source-pilot/register.json`**, one entry per source, in the register's field names plus:
  - `rights`: `{basis, attribution, thirdParty}`, where `basis` is, for example, "17 U.S.C. 105, US government work"
    and `thirdParty` lists any elements credited to others (images, quoted partner text). Those elements are never
    carded.
  - `retrieved`: when you fetched it.
  - `lastReviewed`: the date printed on the page (CDC prints "Last reviewed").
  - `recheckBy`: `lastReviewed` plus 12 months, or `retrieved` plus 12 months if no date is printed.
  - `audience`, with `audienceEvidence` (the quoted wording).
  - `topics`: the card titles it covers.
- **The snapshots:** raw HTML (or PDF) in `tools/knowledge/source-pilot/files/` (gitignored: add the rule), each
  named by SHA-256, which is recorded in the register.
- **`tools/knowledge/source-pilot/test_register.py`:** checks the schema and SHA-256 of every file, and fails on a
  source with no `rights.basis`, no audience evidence, or a non-federal publisher.

## Report

Write `docs/chatgpt-tasks/lay-sources-1-report.md`, with:
- a table of topic, then lay sources, then publishers;
- the topics with no lay source;
- any blocked URLs;
- for 5 sources, the exact rights and audience wording you quoted.

One commit per unit; never push or merge; check in with `checkin.py`.
