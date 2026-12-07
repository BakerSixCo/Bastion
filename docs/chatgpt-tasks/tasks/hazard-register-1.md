---
id: hazard-register-1
lane: D
status: parked
order: 2
branch: chatgpt/hazard-register-1
updated: 2026-12-06 19:45
---

# hazard-register-1: a hazard register for every card (ISO 14971 / FMEA; owner 12-06 "Adopt all")

**Parked (owner 2026-12-06): BASTION stops writing its own cards** ("I'm not going to pay anyone. Find a better solution"; `docs/source-cards-design.md`, build-sheet decision 17). This task served the written-card gate, so it is not run. Round three stays sealed.

Standard method: ISO 14971:2019 risk analysis in FMEA form, one row per card line. Branch from
`origin/claude/hello-e9r4rq`. Python only. Read-only on cards. You write evidence, never card wording.

For each of the 55 cards in `tools/knowledge/cards/`, and for each A and W line, list the failure modes:
- the line is wrong (value, population, order);
- the line is missing;
- the line's qualifier is dropped.

For each failure mode, give:
- **the harm** to a lay reader in the field, in one line;
- **a severity** on a fixed 4-level scale, defined in the report before scoring: catastrophic, critical, serious,
  minor;
- **the governing quote** (Q id plus a verbatim excerpt) that shows why the line matters.

Output:
- `tools/safety-audit/hazard-register/<card>.json`, plus one summary table: cards ranked by highest severity, and the
  lines that need two clinicians (catastrophic);
- a validator checking that every excerpt is a substring of its quote and that every line has rows;
- unit tests;
- the report, `docs/chatgpt-tasks/hazard-register-1-report.md`, committed last.

The planted-error severity grade (critical or major) maps from this scale: catastrophic or critical → critical;
serious or minor → major. Note any card where the mapping is unclear. Claude reviews the register, and the clinician
audit later checks the severities.
