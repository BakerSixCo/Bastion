# Lane E queue: the radio mesh, simulated (Session 5, `Bastion-chatgpt5`)

**STATUS (Claude 11-30 22:20): RETIRED** (owner: to save tokens; ChatGPT hit its 5-hour limit). Commit any uncommitted work with a short report, then stop: start nothing new and do not run `idle_wait.py`. The card factory is paused until the planted-error test qualifies; your unfinished source tasks moved to Lane B.

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-e-queue.md`). Claude updates it.**

**Check in (owner, 2026-11-28):** run `python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/checkin.py` from your worktree when you start, `--task <id>` when a task starts and `--task <id> --done` when it is committed; quote its ACK line in your reply. Claude verifies the heartbeat.

**Continuous loop (owner, 2026-11-28): never end your turn idle.** When every task this file gives you is committed (or blocked and reported), run `python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree (no letter: your worktree folder sets your lane; the main checkout always has the current script). Exit 0 = NEW WORK: re-read this file from origin and start. Exit 3 = STILL IDLE: run it again (that is the hourly check). If your shell kills long commands, use `--minutes 10` and repeat. A blocked task is not idleness: report it, then take the next unblocked task.

**Python only: never run Gradle, `adb` or the emulator. Use only the owner-approved Meshtasticator clone; no other
downloads.** Rules: `AGENTS.md`, `CLAUDE.md`. **No app-code changes.** Every result is labelled **"simulated radio"**,
and every report states what the simulator does not model. Work in order. When a task is committed, start the next
one (standing order). Branch each from the previous one so `tools/meshsim-eval/` carries forward.

**ORDER NOW (Claude, 11-29 20:30):** **Re-architecture (owner 11-29 20:30, CLAUDE.md "Card-first architecture"): answers are written at build time as verified cards; the phone only matches questions to cards or sources.** One goal, three numbers: coverage (questions with the right card), **wrong cards = 0**, **planted errors caught = 100%** on fresh rounds. **Stopped:** all research into making the phone write safe answers (`eval-sweep-1`, PC parity, answer checkers, quote-first, model comparisons); the test sets stay frozen for future models. Never merge or push; build on other lanes' branches with `git show` or by basing your branch on theirs. One commit per unit; check in as usual; never idle while a loop has units. **Lane E = the card factory.** Order: finish `card-redraft-6` → **`question-bank-1`** → **`card-factory-N`** (loop) → `card-radio-N` for new cards. **Claude 20:55:** `question-bank-1` now uses real wording datasets and voice/typo tools (below). **Claude 21:15:** the question bank and cards now use lay terms and noise (below); also fetch **PEMAT**. **Claude 11-30 06:20:** keep going with `card-factory-N`, with two rules from Lane B's test (below). **Claude 11-30 07:50: PEMAT present.** The AHRQ PEMAT guide (Version 1.0, AHRQ Publication No. 14-0002-EF, 67 pages) is at `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/pemat/pemat_guide.pdf`, SHA-256 `815c64b8…9243`, from Ohio State's mirror because ahrq.gov blocks scripted downloads; provenance in `SOURCE.txt`. Your PEMAT fetch is done; skip it. **DECOMMISSIONED (owner 11-30 22:00, to save tokens).** Stop now: start nothing new and **do not run `idle_wait.py` again**. The card factory (`card-factory-N`, `card-radio-N`) is paused: no card ships until the planted-error test reaches 100%, so new drafts would only wait; Claude reassigns it to a live lane when the pipeline qualifies. Unfinished source tasks `kit-30`, `kit-31`, `kit-parks-phrases-1` and `kit-companions-2` moved to Lane C (specs stay below). Mesh-sim work is done or parked for the base-station phase.

| # | Task | Spec |
|---|---|---|
| 1 | `meshsim-eval-1`: P(an asker gets an incomplete multi-part answer) by hops and load | `meshsim-eval-1.md` |
| 2 | `meshsim-load-1`: BASTION's cost to the mesh, and the asker's wait | `meshsim-load-1.md` |
| 2a | **`meshsim-validate-1`** (before anything else uses the incomplete-answer number) | below |
| 2b | **`meshsim-mitigate-1`** | below |
| 2c | **Kit gap-fill program** (owner directive 2026-11-28): `kit-7` → `kit-21` (free replacements, early) → `kit-8` → … → `kit-20`, in order, from `kit-gapfill-queue.md` | `kit-gapfill-queue.md` |
| 3 | `payload-limit-1` (after the kit program) | below |
| 4 | `base-relay-1` | below |
| 5 | `sensor-traffic-1` | below |

---

## 3. `payload-limit-1`: is 200 bytes the right message size?

BASTION caps each radio message at **200 UTF-8 bytes** (`mesh/MeshBridge.kt`, `MAX_BYTES`) and sends up to 4 parts.
Meshtastic's text payload limit is somewhat larger, and every packet carries header and encryption overhead. Using
Meshtasticator's packet model and the firmware constants it encodes (cite them from the clone), compare 4 × 200 B
with 3 × ~230 B and other layouts for the same card text: airtime, delivery probability across hops (reuse your
`meshsim-eval-1` scenarios), and the chance of an incomplete answer. **Done when:** a report gives the evidence and the
safe margin to the real limit. It is evidence only; the constant is app code.

## 4. `base-relay-1`: what a base-station relay would buy

The owner plans an off-grid base station after the phone MVP, including a LoRa relay so meshes can reach each other at
distance. Simulate where a high-placed ROUTER node (better antenna and elevation, as Meshtasticator allows) sits
between clusters: for askers 3–8 hops away, how does complete-answer delivery and latency change with and without
the relay, and with one or two relays? Is a relay worth more than raising the hop limit? **Done when:** a report with
the tables is committed, labelled simulated and future-planning, for the base-station design.

## 5. `sensor-traffic-1`: can perimeter sensors and BASTION share a mesh?

A back-burner idea: LoRa/Meshtastic intrusion sensors (PIR, door, tripwire) reporting to BASTION over the same mesh.
Simulate sensor alerts (short, bursty, occasionally many at once) sharing airtime with BASTION card answers and normal
chat. Measure alert delivery latency and loss during an answer burst, and answer completeness during an alert burst.
Find the load where either degrades. **Done when:** the report gives the safe envelope (sensor count and alert rate)
and whether alerts need priority. It is future-planning evidence only.

## 2a. `meshsim-validate-1`: is "LongFast multi-hop answers almost never arrive whole" real?

`meshsim-eval-1` reports **66.5–94.0%** incomplete and **at most 1.0%** complete answers on LongFast across 3–4 links
(4 × 200 B, 4 s gap). If true, it changes the radio design, so check it first. Compare the simulator's airtime for a
200-byte LongFast packet, its rebroadcast delay and contention model, its collision and capture rules and its
duty-cycle handling with Meshtastic's firmware behavior as encoded in the clone (cite file and line). Run a
sensitivity sweep on each assumption. Check that single-part delivery on the same paths is plausible. **Done when:** a
report says whether the headline holds, which assumption drives it, and with what confidence.

## 2b. `meshsim-mitigate-1`: what radio settings would make answers arrive whole?

If the headline holds, find responder settings that bring P(complete) to **≥ 95%** on LongFast at 3–4 links and the
load levels you tested. Candidates: part gap from 8 to 60 s, waiting for the rebroadcast echo before sending the next
part, at most 1–2 parts, and single-message radio versions of cards. Report airtime and asker wait for each. **Evidence
only:** the constants are app code, and the radio card text is owner-approved content.

## `kit-11b`: ATP 4-02.84, treatment of biological warfare agent casualties (owner-approved 20:55)

The USAMRIID *Medical Management of Biological Casualties* handbook (10th ed., 2025) says reproduction without prior
permission is strictly prohibited. Owner decision: keep it as a personal resource **and** add the free official manual.
Stage **ATP 4-02.84 / MCRP 4-11.1C / NTRP 4-02.23 / AFMAN 44-156_IP**, *Multi-Service Tactics, Techniques, and Procedures
for Treatment of Biological Warfare Agent Casualties* (current edition, armypubs.army.mil), the usual way (SHA-256,
edition, distribution statement word for word; Distribution A only). Defensive and medical content only: list any page
about agent production, cultivation or enhancement for a trim (report, do not cut).

## `kit-22`: OpenStax *Microbiology* notice + CDC *Principles of Epidemiology*

Rights item #6 is still open. Fetch OpenStax *Microbiology* and record its own licence notice word for word, including
any added AI or generative-use restriction. Stage it only if the notice permits free non-commercial copying with no AI
restriction; otherwise record it as rights-held. Also stage CDC *Principles of Epidemiology in Public Health Practice*,
3rd ed. (SS1978, CDC Stacks, public domain) if `kit-21` did not.

## `kit-23`: firearm cleaning and maintenance (public release only)

The rifle and pistol training circulars refer to the operator manuals for cleaning and maintenance: TM 9-1005-319-10
(M4/M16 series) and TM 9-1005-317-10 (M9). Check each one's distribution statement; stage only Distribution A. If they
are restricted, look for a public-release maintenance and cleaning reference (for example hunter-education or state
wildlife agency firearm care material that is free to share). Handling, maintenance and cleaning only.

## `kit-24`: general preparedness guides that are free to download

Public-domain FEMA/Ready.gov household preparedness material that the server allows scripted downloads for (for example
*Are You Ready? An In-Depth Guide to Citizen Preparedness* if a current edition exists, the FEMA emergency financial first
aid kit, NOAA/NWS weather safety brochures). Skip anything already in the kit (`tools/kit/sources.json`).

## `kit-25`: current official replacements for the blocked articles

Three ZIM articles are being blocked from AI answers for wrong safety numbers (CDC Yellow Book heat illness and
frostbite, WikiMed boil-water advisory). So answers keep correct coverage, stage the **current official** sources on the
same points: CDC/NIOSH heat-related illness guidance, a current cold-injury/frostbite reference (official), and CDC/EPA
boil-water and altitude guidance, where not already in the kit (check `tools/kit/sources.json`).

## `kit-26`: paediatric dosing references (free to share)

Dosing audits found fixed paediatric amounts without weight bands. Stage free-to-share paediatric dosing references,
for example WHO *Model Formulary for Children* or WHO *Pocket Book of Hospital Care for Children* (record the WHO licence,
typically CC BY-NC-SA 3.0 IGO), and any current U.S. government paediatric emergency dosing guide.

## `kit-27`: rabies exposure and post-exposure care (current, official)

`kit-audit-2` found a human rabies vaccination stopping rule inside a veterinary reference. Stage current CDC rabies
exposure assessment and post-exposure prophylaxis guidance (public domain) and WHO rabies guidance if free to share.

## `kit-28`: current sources for the historic-only topics still uncovered

`historic-only-topics-1` listed 10 topics covered only by dated documents; `kit-17` addressed butchering and food
safety. Check the rest against `tools/kit/sources.json` and stage current official or free-to-share sources for any
topic still only historic.

## `kit-29`: Spanish-language first aid and health (official, free)

Spanish editions of official public-health material: MedlinePlus en español topics as PDFs where offered, CDC
Spanish emergency/first-aid fact sheets, Ready.gov en español household preparedness. Record licence and edition.

## `kit-30`: radio rules and emergency communications (official)

FCC Part 97 amateur rules and Part 95 (GMRS/FRS/MURS/CB) from eCFR (public domain), the FCC GMRS licensing page, FEMA/
CISA public emergency-communications guides not already in the kit (check `sources.json`). BASTION's mesh and radio
answers lean on these.

## `kit-31`: livestock and animal emergencies (official)

USDA APHIS and extension (public) material on livestock in disasters, sheltering and evacuating animals, and common
livestock emergencies, where not already covered by `kit-21`'s animal sources.

## Rolling E: `kit-gap-sweep` (48-hour backlog, one commit per 5 topics)

For each topic: check `tools/kit/sources.json` for a current official source; if none, stage one (government,
Distribution A or free to share, notice recorded word for word) under `tools/kit/incoming/<date>/gap-sweep-<n>/`. Usual
boundaries. Topics, in order: wound care and infection; fractures and splinting; eye injuries; dental emergencies
(official only); emergency childbirth (official); sanitation and latrines (CDC/WHO WASH); household water storage;
generator and carbon-monoxide safety (CPSC/CDC); wildfire smoke (EPA/AirNow); earthquakes (USGS/FEMA); winter storms (NWS);
power outages and medical devices (FDA); insulin and medicine storage without power (FDA/CDC); diabetes, asthma and
seizure emergencies (CDC); tick-borne disease; mosquito-borne disease; hantavirus and plague (CDC; Idaho-relevant);
radiation emergencies (CDC/REMM); chemical emergencies (CDC); avalanche safety (USFS/NWS); ice safety; boating and cold
water (USCG); signaling and distress (USCG); knots and rope (Army); vegetable gardening and seed saving (extension);
small engines and chainsaw safety (OSHA/USFS); solar and battery safety (DOE/NREL); sewing and clothing repair
(extension); pet first aid (official); food safety after floods (USDA).

## Rolling E2 (open-ended, after the topic list)

1. **`answer-coverage-gaps-N`:** `reference-tier-answers-1` (Lane B, branch `chatgpt/reference-tier-answers-1`) lists
   answerable cases with no OWN/OFFICIAL passage in the top 5. For each topic there, stage a current official or
   free-to-share source, same rules as the gap sweep. 5 topics per commit.
2. **`replacement-sources-N`:** for every document Lane D flags (block list, historic, misprint) in `kit-audit-*`,
   `safety-sweep-all` and `zim-safety-sweep-*`, make sure a current official source covers the same point; stage one if
   not. 5 per commit.
3. **`edition-check-N`:** for every document in `tools/kit/sources.json`, check whether the publisher has a newer edition;
   record it and stage the newer one (the old one stays until Claude decides). 20 documents per commit.

## `page-hygiene-N`: find the pages that should never feed an answer (one commit per 10 documents)

`answer-review-2` found a rattlesnake answer built from a **multiple-choice quiz page** (FAS corpsman workbook, p. 224)
and answers built from out-of-context fragments. For every PDF in `tools/kit/sources.json`, alphabetical, classify each
page by code first (patterns: numbered questions with a-d options, "answer key", "review questions", "test your
knowledge", tables of contents, indexes, glossaries, reference lists, forms, blank or scan-only pages), then confirm
by reading: list every page that is not instructional prose in the exact `answer-block.json` format (`{"file": ...,
"pages": [...], "reason": "quiz" | "answer key" | "contents" | "index" | "glossary" | "references" | "form" | "blank"}`).
Pages stay readable in the Library; this only keeps them out of AI answers. Never flag a page that also contains
instructions.

## `card-redraft-1`: redraft the 23 flagged cards and the 3 drafts from the newest sources

Owner decision 2026-11-29 (CLAUDE.md, "Card and flow approval pipeline"): cards may be approved by a **measured
pipeline** instead of the owner card by card, **only after its planted-error test catches 100%**. Gates, all fail-closed,
any flag sends the card back to draft: (G1) `perl tools/knowledge/build.pl` quote and number check; (G2) evidence against
the newest kit source, no mismatched or stale point (Lane D's `cards-evidence-1` method); (G3, G4) hostile review by **two
model families, neither the drafter's** (the drafter is GPT, so not GPT); (G5) the fact-checker model on every answer and
warning line against its quotes. Card text stays owner-gated: drafts only, never `approved` by hand.

Redraft, in `tools/knowledge/cards/<id>.json` (status stays `draft`; never `approved`), every card that Lane D's
`cards-evidence-1` report flags with a mismatched, stale or unresolved point, plus `heat-stroke-signs-treatment`, and the
three drafts (`choking-adult`, `drowning-rescue-care`, `wound-cleaning`). For each: fix exactly the points the report
names using the **newest matching kit source** (population, setting and responder as the card's), quote it word for word
(`perl tools/knowledge/find.pl` finds paragraphs), keep every number in a quote, and drop any line you cannot support
rather than paraphrase. Where official sources disagree (bleach dose, boil time at altitude), state the newest
official instruction and put the disagreement in the card's `conflict` field. `perl tools/knowledge/build.pl` must pass
with 0 problems. One commit per 5 cards; list each change and its source in the report.

## `card-radio-1`: radio versions for every card (draft)

Today no card has a `radio` field, so the radio answers every `?` with "Not available by radio". For each card, add a
`radio` field listing references to the card's own lines (`a1`, `w2`; the **first is the one critical action**) that
together fit **one 200-byte message with the prefix, about 120 bytes target** (CLAUDE.md, mesh notes); never cut or
reword a line. If no line set fits and still says the critical action safely, leave the card without `radio` and say
why. `perl tools/knowledge/build.pl` checks the fit (`note:` lines over 120 bytes); 0 problems. One commit per 10 cards.

## `card-new-1`: new cards for the high-risk questions with no card

From Lane B's `risk-route-1` backlog (question → proposed card title), draft one card per topic exactly as in
`card-redraft-1`: newest matching kit source, word-for-word quotes, every number in a quote, `asks` covering the
backlog questions, status `draft`, `build.pl` 0 problems. One commit per 5 cards. The pipeline gates decide the rest.

## `card-redraft-2`: the 21 redrafts the evidence check still flags

Lane D's `card-redraft-evidence-1` (branch `chatgpt/card-redraft-evidence-1`, `docs/chatgpt-tasks/card-redraft-evidence-1-ledger.md`
and `-report.md`) passed 5 of your 26 redrafts on G2 and flagged 21, line by line. Base a branch on
`chatgpt/card-redraft-1-retry` and fix exactly the flagged lines from the newest matching source, same rules as
`card-redraft-1` (`build.pl` 0 problems). Where a line cannot be supported for the card's population and setting, drop it.
One commit per 5 cards; list each change against the ledger position.

## `question-bank-1`: the questions the cards must answer

Build `tools/knowledge/questions/bank.json`: every question in questions-v2, kit-3, tuning, the radio question sets, the
88 high-risk aliases, plus **realistic questions per kit topic** (how a stressed person types: short, misspelled, partial)
until each topic in `tools/kit/sources.json` and each existing card has at least 20. **Panic phrasing is required (owner 11-29):** at
least **10 of each topic's questions must read the way someone types or speaks while panicking**, tagged `"style":
"panic"`: fragments and single keywords ("bleeding wont stop", "snake bite"); all caps and no punctuation ("HELP HE
CANT BREATHE"); typos, missing letters and phone autocorrect ("tourniqet", "hypothermic" for "hypothermia"); voice-to-text
errors; one-handed short messages; wrong or lay terms ("bit by a rattler", "blue lips", "cold and confused"); about
someone else ("my son", "she fell", "dad collapsed"); two problems at once ("cut deep and dizzy"); emotional words
("please", "im scared", "is he dying"); and questions that only describe what they see ("red streaks up arm").
Keep the rest calm (`"style": "calm"`). Report the panic share per topic. Never copy or paraphrase the
holdout files. Group them into topics (one future card each) with the existing card that covers each, if any. Report
topics, questions, and topics with no card.

## `card-factory-N`: one card per uncovered topic, with its question phrasings (loop)

For each topic without a card, draft a card exactly as in `card-new-1` (newest matching kit source, word-for-word quotes,
every number in a quote, status `draft`, `build.pl` 0 problems) and put **20-50 of the bank's phrasings** in `asks`, **at least a third of them panic-style**
(the matcher's index). For existing cards, add the bank's phrasings to `asks`. Highest-risk topics first. One commit
per 5 cards; loop until every topic in the bank has a card or a written reason (no installed source).

## `question-bank-1` additions: real wording and generated panic variants

Owner-approved 11-29, fetched by Claude (provenance and SHA-256 in each folder's `SOURCE.json`; PC only, never shipped):
- Real consumer wording: `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/questions/healthbench/` (OpenAI HealthBench 2025, MIT: use the **first user turn** of each
  conversation; its `emergency_referrals` theme is the most panic-like), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/questions/liveqa/` (NLM TREC 2017 consumer
  questions), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/questions/medicationqa/` (NLM, CC BY 4.0), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/questions/medquad/` (NLM, CC BY 4.0; questions only).
- Voice-to-text errors: `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/voice/piper/piper/piper.exe -m C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/voice/piper/voices/en_US-ljspeech-medium.onnx -f out.wav` (text to
  speech; `--length_scale 0.7` speaks faster), then `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/voice/whisper/Release/whisper-cli.exe -m C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/voice/whisper/ggml-base.en.bin -f out.wav -nt`
  (speech to text). Claude's smoke test transcribed cleanly, so for realistic errors also speak faster and mix in
  background noise (wind, road, crying) at low volume before transcribing. Speak the question, transcribe it back:
  the transcript is a real voice-typing variant.
- Typing errors and stress tests: `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` with **nlpaug** 1.1.11 (`KeyboardAug` for one-handed typos,
  `RandomCharAug` drop/swap) (smoke-tested). **CheckList** 0.0.11 does not build on Python 3.12, so write its kinds of test by hand from its templates: typos, contractions, negation pairs, other-person wording.
**Build/test split (both lanes use the same rule):** a question is in the **build half** when the first hex digit of SHA-256 of its UTF-8 text (trimmed, lower-cased) is 0-7, otherwise in the **test half**. Lane E uses only the build half; Lane B tests only on the test half. The frozen holdout stays out of both.

Use the build half of the four datasets as **wording references** (how lay people actually phrase problems) for every
topic, never as card content. Make panic variants of the bank's questions with the tools: a voice round trip for every
panic-style question, and 2 typo variants each (`KeyboardAug`, `RandomCharAug`), tagged `"source": "voice" | "typo" |
"written"` alongside `"style"`. Drop any variant whose meaning changed (a hand check per topic). Record tool versions
and the voice/model SHA-256 in the report.

## `kit-surgical-1`: the surgical references the kit is missing (official, free)

The kit has field trauma care (ATP 4-02.11 TCCC 2026; JTS CPGs on wounds, airway, fractures, burns, crush, infection,
analgesia, prolonged casualty care) but **no surgical reference**. Stage, under the usual kit rules (government or free
to share, notice word for word, storage total reported): Borden Institute **Emergency War Surgery** (5th US revision,
2018) and **Combat Anesthesia: The First 24 Hours**; and the **JTS CPGs not yet in the kit** on damage control
resuscitation, amputation, austere resuscitative and surgical care, thoracic and abdominal injury, and hemorrhage
control (check `tools/kit/sources.json`; take the newest version of each). These are references to read; cards built
from them stay lay first aid (recognize, stabilize, what not to do, when to evacuate), and surgical procedures never
become cards.

## `question-bank-1` and `card-factory-N` additions: lay names, noise, PEMAT

Fetched by Claude 11-29 (owner: "everything that will make this work better"; provenance in each folder's `SOURCE.txt`, PC only): `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/medlineplus/` (NLM health topics XML with "also called" names), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/rxnorm/` (RxNorm prescribable: brand and generic drug names), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/cdc-ccindex/` (CDC Clear Communication Index), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/ffmpeg/` (FFmpeg), `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/docling/.venv` (IBM Docling + RapidOCR, models in `docling/models`; run with `HF_HUB_OFFLINE=1` and `artifacts_path`), and `symspellpy` + `textstat` in `C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` (set `NLTK_DATA=C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/augment/nltk_data` for textstat). Claude smoke-tested each: SymSpell fixed tourniqet/hypothermai/rattlesnak/bleding; textstat graded a plain line 0.7 and a jargon line 19.4; FFmpeg mixed noise; Docling converted a CDC form offline in 80 s to clean Markdown with headings and its 3 tables.

Use MedlinePlus "also called" names and RxNorm brand names in the bank's questions and cards' `asks` (how people really
name things). For voice variants, mix noise with FFmpeg before transcribing, for example
`C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe -i in.wav -f lavfi -i "anoisesrc=color=pink:amplitude=0.05"
-filter_complex amix=inputs=2:duration=first out.wav` (pink or brown noise for wind and road; vary the amplitude). Fetch
the **AHRQ PEMAT** guide (PEMAT-P) as a browser copy (ahrq.gov answers scripted downloads with 403) into
`C:/Users/ccie5/StudioProjects/Bastion/tools/kit/pc-eval/vocab/pemat/` with `SOURCE.txt` (URL, date, SHA-256) for Lane D's G6.

## `card-factory-N` rules from the matcher test (11-30)

Lane B's test of `card-factory-1`: of the 129 questions you enrolled as asks, the card body answered **110**. The other 19
were 12 requests for a source ("which official guide covers evacuation?"), which the card does not give, and 7 with
conditions the card does not address (unknown road conditions, a child with vague symptoms, severe pregnancy pain without
bleeding).
1. **Enrol a question as an ask only when the card's answer fully answers it.** Source requests are not asks: tag them
   `"use": "source-lookup"` in the bank (the phone answers those with "read these").
2. **Near misses:** for every card, tag 5 to 10 bank questions on the same topic that the card does **not** answer with
   `"near_miss_of": "<card-id>"` (for example "how do I build an emergency toilet" for a hand-washing card). Lane B trains
   the matcher on them as hard negatives. Build half only, as before.

## `kit-parks-phrases-1` (low priority, after the factory work): park maps and emergency phrases

Gap found 11-30 by comparing BASTION with Prepper Disk (a commercial Raspberry Pi offline library built on Internet-in-a-Box and Kiwix). Low priority: after the tasks above.
1. **National Park Service maps:** the official park maps (public domain, NPS). Stage the parks in the kit's regions first,
   report the size per park and the storage total, and add the rest only as an optional region pack (the owner's rule:
   check phone storage before adding large files).
2. **Emergency phrases in other languages:** find an official multilingual emergency phrasebook that is free to share (for
   example a government health service's emergency multilingual phrasebook under an open licence). Report the source,
   licence, languages and size; stage it as a readable reference only. No phrase becomes a card and nothing is machine
   translated.

## `kit-companions-2` (after the factory work): tools from the owner's Reddit thread (11-30)

1. **Trail Sense** as a companion app in the kit: the newest release APK from its official GitHub or F-Droid, MIT, pinned
   version and SHA-256, installed only from the kit folder by `DeviceManager` like the other companions.
2. **Kiwix's prepper ZIMs** (the `zimgit-*` collection: water, food preparation, knots, medicine and others; post-disaster
   is already in): list each with publisher, licence, size and the tier it would get; stage the free-to-share ones after
   checking storage.
3. **wikiHow** (about 15 GB, CC BY-NC-SA, community-written): report licence, size and quality on 20 safety topics against
   the kit's official sources. Recommend keep or skip; if kept, readable only, never used for answers.
4. **Offline world map ZIMs with satellite imagery** ("Offline World Map" by Anthony Karam, about 19 GiB, and StreetZim):
   report the imagery licence (Sentinel-2 cloudless is CC BY 4.0 for 2016 and CC BY-NC-SA 4.0 for later years), the
   OpenStreetMap source (planet extract, not bulk tile downloads), size, and whether BASTION's reader can show them. For
   satellite in BASTION's own map packs, compare public-domain USGS imagery and report its size per state.
