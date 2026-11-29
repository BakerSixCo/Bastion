# Kit gap-fill program (owner directive 2026-11-28)

**Owner approval (2026-11-28):** every category below is approved for the kit, **including firearms, trapping, tactical
material and defensive biological medicine**. The owner approves fetching these sources. **Governing rule: "We should
not create coverage gaps."** Nothing is removed from the kit or from AI answers unless current coverage of the same
content is already in place.

## Rules for every kit task

- **Sources:** government, public-release (Distribution A) or free-to-share only. Record publisher, edition, licence or
  distribution statement and SHA-256 through `tools/kit` (manifest entry, `kit.py verify`, text-layer check), exactly as
  `kit-4`/`kit-5` did. Staging goes in `tools/kit/incoming/<date>/<batch>/` (git-ignored). Claude moves accepted files
  into the kit.
- **Hard boundaries:** firearms content only for safe handling, maintenance, marksmanship and law. **Exclude
  manufacturing, conversion, suppressors and explosives.** Biological content only defensive and medical (diagnosis,
  treatment, protection, decontamination). **Exclude agent production, cultivation and enhancement.** A document that
  contains excluded material is trimmed (`kit.py trim`) or held, and the report says which pages.
- **HTTP 403 and other browser-only sources:** record the URL as "deferred for browser copy". **Claude** fetches it
  with the built-in browser (the sessions have no browser).
- **Notice first (owner, 2026-11-28):** before calling any work "rights-held", fetch it and record **its own**
  copyright or licence notice, verbatim, from the file. If the notice already permits free, non-commercial copying
  with attribution (for example Hesperian's "encourages others to copy… provided… free or at cost", a CC BY licence,
  or a CC BY-NC-SA licence with no added AI restriction), stage it like any free-to-share document, **with no
  email**. Only a notice that says "all rights reserved", requires permission, or restricts AI use makes a work
  rights-held. **Then prefer a free replacement**: an email is the last resort, and the owner sends it (drafts in
  `docs/kit-rights-requests.md`). Never send anything.
- **If the agent's own policy declines a fetch,** record it as "agent declined", give the URL, and move on. Claude
  handles it.
- **Life-safety content** (cards, flows, the hand-curated critical tables) stays draft → hostile review → owner
  approval, and is **Claude's**, never a lane's. **Lane D audits every new document** with its safety comparators.
  Historic and SOF answers are **fallback** (`historic-fallback-1`), not exclusion.
- **Packs:** firearms, trapping and tactical documents also go in their own packs (`data/PackTemplates`): `mesh_ok`
  **off**, `in_ask` on by default (no gap), so the owner can switch a category off later.
- **Storage:** record bytes per batch. The emulator (about 2.4 GB free) gets test subsets only; the full kit is for the
  real phones.

## Tasks (Lane E runs the fetch tasks after `meshsim-validate-1` and `meshsim-mitigate-1`; others as marked)

| Task | Scope | Lane |
|---|---|---|
| `kit-7` | **Pin all 8 owner-gated documents** with provenance (closes kit-6's gaps). Produce the requested ATP 6-02.53 tactical-radio trim plan (ranges + printed labels, per `docs/library-plan.md`). Flag the SOF Medical Handbook (2001) `historic` (→ fallback). | E (+ C for the trim ranges) |
| `kit-8` | **Firearms:** Army TC 3-22.9 Rifle and Carbine, TC 3-23.35 Pistol, ATF P 5300.4 Federal Firearms Regulations Reference Guide + Notice of Corrections (403 → Claude), a state hunter-education manual (most are commercial copyright: find a state that publishes its own free, otherwise draft a rights request). | E |
| `kit-9` | **Trapping:** AFWA Best Management Practices (introduction + species guides), USDA APHIS Wildlife Damage Management technical series (beaver, coyote), foothold- and cage-trap reviews, state trapping regulations for the owner's regions. | E |
| `kit-10` | **Tactical fieldcraft:** public Army doctrine on patrolling, camouflage, security and field craft (Distribution A, current editions). | E |
| `kit-11` | **Defensive biological:** USAMRIID handbook is pinned in kit-7. OpenStax Microbiology: rights request (its terms restrict AI ingestion), and also source CDC/WHO infection-prevention and outbreak-control guidance so the topic has coverage either way. | E + Claude |
| `kit-12` | **Health gaps:** SAMHSA survivor tips (403 → Claude), NIA Caregiver's Handbook (405 → Claude), CDC infant-feeding-in-emergencies toolkit (403 → Claude). Rights requests: *Where There Is No Dentist*, *A Book for Midwives* (Hesperian), *Where There Is No Animal Doctor* (CVM), FAO *Primary Animal Health Care*, WHO *Psychological First Aid*. | E + Claude |
| `kit-13` | **Water:** CDC rainwater and finding-clean-water pages (403 → Claude), Peace Corps M0009 hand-dug wells (403 → Claude). | E |
| `kit-14` | **Trades:** Army TMs (carpentry TM 3-34.47, concrete and masonry, plumbing TM 3-34.70, welding TC 9-237, machine tools TC 9-524), Navy NAVEDTRA Steelworker, Utilitiesman, Builder, Construction Electrician, Construction Mechanic, vehicle fundamentals, fabric and leather repair, tanning. | E |
| `kit-15` | **Beekeeping** (current extension and USDA), **Bowditch** NGA Pub. 9 (check its third-party sections), long-term food storage, managing the dead after disasters (PAHO: rights request), **CERT** Basic and Hazard Annex manuals (403 → Claude). | E |
| `kit-21` | **Free replacements for the four rights-held works** (Claude-researched 2026-11-28; verify each notice and edition on fetch): **dead-body management** → Army **ATP 4-46** *Mortuary Affairs in Theaters of Operations* (Aug 2022, multi-service, marked public release; confirm on armypubs), CDC *Interim health recommendations for workers who handle human remains after a disaster* (public domain), OSHA human-remains fact sheet; **psychological first aid** → Army **ATP 6-22.5** *A Leader's Guide to Soldier Health and Fitness* (2016, public release; it supersedes FM 6-22.5), **FM 6-22.5** *Combat and Operational Stress Control Manual* (2009, public release, dated → fallback), plus the SAMHSA tips already in kit-12 (the NCTSN/NCPTSD *PFA Field Operations Guide* is © 2006 with an adapt-on-request note, so not free); **animal care** → JTS **K9 CPGs** (provider responsibilities 2026, normal clinical parameters 2025, airway 2025; DoD, public), Army **FM 4-02.18** *Veterinary Service TTP* (2004, public release, dated → fallback), Winrock *Goat* and *Sheep Health Handbook* (Thedford, USAID-hosted: verify the licence), UK DFID goat-keeper and small-ruminant manuals (check the Open Government Licence), and CVM's own free PDF downloads (check the notice: *Where There Is No Animal Doctor* may already be free); **microbiology** → OpenStax *Microbiology*: its official preface states **CC BY 4.0**, so check the PDF's own notice for any AI restriction before deciding an email is needed; apply the cultivation boundary with `kit.py trim` (page evidence from Lane C); plus CDC **Principles of Epidemiology in Public Health Practice**, 3rd ed. (SS1978, public domain, CDC Stacks) for outbreak control. **FAO's 1994 animal-health manual is NOT free**: its notice routes reproduction to FAO's Publications Division, so the replacements above cover it. | E |
| `kit-11b` | ATP 4-02.84 (treatment of biological warfare agent casualties): **owner download, optional** (owner 2026-11-28 21:30). ChatGPT declined it and Anthropic's safeguards stopped Claude's helper; the kept USAMRIID handbook covers recognition, treatment, protection and decontamination. If the owner saves it to `tools/kit/incoming/2026-11-28/kit-11b-claude/`, Claude pins it and Lane D audits it. | owner |
| `kit-16` | **Education and civics:** McGuffey Readers, Ray's Arithmetic, Robert's Rules (1915), Federalist Papers (Gutenberg returned 503 before: retry, then Claude). | E |
| `kit-17` | **Replace weak or outdated:** current USDA FSIS and extension butchering, curing and field-dressing guides, and state-agency hunting and fishing technique. These cover the 10 historic-only topics from `historic-only-topics-1`. | E |
| `kit-18` | **Language:** DLI Language Survival Kits and Peace Corps courses, **Spanish first**, text (PDF) only, no audio. | E |
| `kit-19` | **Never sourced, research then fetch:** chronic illness without normal supplies (diabetes, blood pressure, asthma, seizures), WHO IMCI (sick children, dehydration), outbreak control (cholera, dysentery, quarantine); shelter and winterizing, fire-starting, cordage and knots, signaling (**first check what the now-pinned Army Survival manual already covers**); soil and composting, grain and root-cellar storage, goats, cattle and pigs, soap and candles, scratch cooking, pet care. | E (+ B to check coverage with the mirror) |
| `kit-20` | **Regional coverage** beyond Idaho and the Pacific Northwest: **waiting for the owner to name the regions.** | E |
| `kit-audit-N` | After each batch lands: run the safety-values, dosing and first-aid comparators on its new documents, and report contradictions. | D |
| `kit-text-N` | After each batch lands: phone-faithful PdfBox text, glued tokens, splice and pair risk, text-layer rejects. | C |
| `kit-device-N` | After Claude accepts a batch: a test subset on the emulator, with the eval baselines unchanged. | A |
| Claude | 403 browser copies, rights-request drafts, accepting batches into the kit, `kit.py trim`, the critical tables (canning times, dose tables) curated as verified Markdown, card-style: draft → hostile review → owner. | Claude |

**Each `kit-N` report**, per category: what was staged (file, bytes, SHA-256, edition, licence or distribution), what was
deferred and why (403 → Claude, rights, agent declined, superseded, unavailable), and the storage impact.
