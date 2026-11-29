# BASTION knowledge cards

Verified answers prepared on the PC, so the phone does not have to write them. The phone's model
only picks which card a question is about (`ai/CardRouter.kt`); the card's text is shown exactly
as written here, with its source and quote. Owner requirement 2026-11-24: never a wrong answer,
and everything is critical in an emergency.

## One card = one JSON file in `cards/`

```json
{
  "id": "water-boil-time",
  "kind": "fact",
  "title": "How long to boil water to make it safe",
  "asks": ["how long do I boil water", "boil creek water how long", "is boiling enough to make water safe"],
  "answer": [
    "Bring the water to a rolling boil for 1 minute.",
    "Above 5,000 feet (1,000 m), boil for 3 minutes."
  ],
  "warnings": ["Boiling does not remove chemicals, heavy metals or salt."],
  "quotes": [
    { "doc": "EPA-Emergency-Disinfection-of-Drinking-Water-2026.md",
      "text": "Bring water to a rolling boil for at least one minute. At altitudes above 5,000 feet (1,000 meters), boil water for three minutes." }
  ],
  "status": "draft",
  "drafted_by": "claude-fable-5-2 (max)",
  "reviewed_by": "",
  "approved_by": ""
}
```

- `kind`: `fact` (a short answer) or `protocol` (ordered steps: `answer` is the steps, in order).
- `asks`: ways people ask it, slang included. The router searches these.
- `answer` and `warnings`: what the phone shows, one line per item, nothing added.
- `quotes`: every claim in `answer`/`warnings` must rest on a quote. `doc` is a file in
  `tools/kit/docs/`; `text` must appear in it **word for word** (spacing and quote marks aside).
- `status`: `draft` → `reviewed` (a second model checked it against the quotes) → `approved`
  (the owner signed it off). **Only `approved` cards reach the phone.**

## Find passages locally (no AI tokens)

    perl tools/knowledge/find.pl "rattlesnake bite do not cut suck" -n 8 [-doc JTS-CPG]

Searches every kit document (text cached in `tools/kit/.textcache/`, same extraction as the
verifier, so its paragraphs can be quoted directly) and prints the best paragraphs with document
and page. Drafters and reviewers use it instead of reading whole manuals.

## Owner review page

https://claude.ai/artifact/H8nmtGzCwuGvoh54FEj2dz (private to the owner; source `review/card-review.html`).
Each card shows exactly what the phone shows, its source sentences, the second model's review and
any conflict; the owner picks Approve, Needs fix or Reject. `review/sync.pl export` packs reviewed
cards for the page (each with a content fingerprint); `review/sync.pl import <dir>` applies the
owner's decisions to the card files. A decision for a card that changed since is ignored.

## Card approval pipeline

Run from the repository root with Python and the existing Perl card verifier. PDF-backed quotes
also use `pdftotext`. Pass the installed kit document folder when the worktree has no local copy.

    python -I tools/knowledge/pipeline/run.py --kit-docs ../Bastion/tools/kit/docs
    perl tools/knowledge/review/sync.pl fingerprint tools/knowledge/cards

The runner accepts card files or directories as positional arguments. With no arguments it checks
`tools/knowledge/cards/`. It runs G1 on a temporary copy of each card and writes the G1 result and
a verdict to `tools/knowledge/pipeline/results/G1/` and `results/verdict/`. Use `--results` to
evaluate a separate batch with its own gate inputs and outputs. Exit 0 means every evaluated card
is ready. Exit 1 means at least one card needs fixes. Exit 2 means the run could not proceed.

Gate reviewers supply `results/G2/<id>.json` through `results/G5/<id>.json` using the card's
`sync.pl` fingerprint.

```json
{
  "pass": true,
  "reasons": [],
  "by": "reviewer or tool version",
  "card_version": "0123456789abcdef"
}
```

- G1 checks the card against its quoted documents with `build.pl`.
- G2 checks each item against the newest matching installed evidence. Run
  `python -I tools/knowledge/pipeline/evidence_gate.py --kit-manifest ../Bastion/tools/kit/sources.json`
  to import the existing Lane D ledger for matching cards and kit manifest. Scope, unresolved
  evidence, and unavailable sources require review.
- G3 and G4 use different non-GPT model families independent of the drafter. Supply each model's
  family and version in `by`.
- G5 checks all answer and warning lines against the quotes using the selected fact checker.

A passing result has an empty `reasons` list. Use specific blocking reasons on failures.
Missing, stale or invalid results produce `needs-fix`. Every gate must pass for the current
fingerprint before the verdict reports `ready`. `review/sync.pl export` adds the current verdict
as `gate.status` and `gate.notes` for the owner review page. A card edited after the last run
requires a new verdict.

The owner can review ready cards through the review page. Pipeline approval requires the
standalone release stamp `Card pipeline v1 passed the planted-error test` in the owner's
`docs/chatgpt-tasks/QUEUE.md`. After the stamp, the separate `pipeline/approve.py` command reruns
the gates for explicitly selected original cards and records `approved_by` and the complete
verdict for those that pass.

## Build

    perl tools/knowledge/build.pl            # verify every card, write the app's cards file
    perl tools/knowledge/build.pl -v         # also print each card's check

`build.pl` checks every quote against the document text (`pdftotext` for PDFs), rejects a card
whose numbers in `answer`/`warnings` are not in its quotes, and writes only approved, verified
cards to `android/app/src/main/assets/knowledge/cards.json`. A failed check is an error, never a
warning.
