# Research brief: what knowledge BASTION should carry, and the latest free government source for each

Two researchers (Fable and ChatGPT) do this independently from this same brief; neither sees the other's work until
both are done. Claude then compares the two, verifies every source, and merges one list for the owner to approve
once. Write as a world-class research librarian and field expert would: complete, exact, every claim checkable.

## Why BASTION exists (the owner's scenarios)

BASTION is an offline Android phone app (no internet, ever, in the field) carrying a reference library, maps and
off-grid messaging. The owner built it for a range of situations, and the library must serve all of them:

1. **A trip:** backpacking, hunting or camping with friends: injuries, navigation, weather, water, lost person.
2. **A regional disaster:** hurricane, wildfire, flood, earthquake, winter storm; grid and phones down for days to
   weeks; evacuation or shelter in place.
3. **Collapse:** nuclear war, pandemic, long grid failure; no hospitals, no supply chain; a small community must
   survive for months to years: fallout, medicine without doctors, food production, water, sanitation, security,
   power, communications, repair, governance.
4. **Rebuild:** after an extinction-level event, the survivors must rebuild civilization, and the library must
   carry the knowledge forward to **future generations**: teaching literacy and mathematics, science, medicine,
   agriculture, materials and manufacturing, energy, engineering, law and governance, history.

Think through what a person or community actually needs to know at each horizon, from the first hour to the next
century. Then check your coverage against established frameworks (for coverage only, not as sources):
- FEMA Community Lifelines (safety and security; food, hydration, shelter; health and medical; energy;
  communications; transportation; hazardous materials; water systems);
- the Army's survival priorities (ATP 3-50.21) and the rule of threes;
- WHO essential health services and public health functions;
- civilization-rebuild references: Lewis Dartnell's *The Knowledge* (2014), the Long Now Foundation's *Manual for
  Civilization*, the Global Village Construction Set;
- the Library of Congress Classification top-level classes, as a completeness check for the generational tier.

## Owner's rules for sources (2026-12-02)

- **Only the latest free resources from government entities.** US federal first. Also allowed, labelled by issuer
  type: US state agencies and land-grant Cooperative Extension services; other national governments (UK NHS, Canada,
  Australia, New Zealand…); intergovernmental bodies (WHO, FAO, IAEA, UN). Each entry says which.
- **Latest edition only**, verified on the issuer's own site or publication index (Army Publishing Directorate,
  JTS guideline list, eCFR, GPO govinfo, the agency's page). Record the edition date and what it supersedes.
- **Free and shareable**: US federal works are public domain; for others, quote the licence (e.g. WHO CC BY-NC-SA
  3.0 IGO) and say whether an offline copy may be passed on.
- **Encyclopedia sources first.** For every topic, first the broad, encyclopedia-type government reference that
  covers the whole topic (examples of the kind meant: MedlinePlus, CDC A-Z pages, NWS JetStream, USGS Water Science
  School, an agency's online handbook). Then, where life or safety depends on exact steps, numbers or doses, the
  government's dedicated authoritative guide on that subject (e.g. a clinical practice guideline, a technical
  bulletin, a field manual). Say which role each source plays.
- **It must work offline.** For each source: format (PDF, HTML site, ZIM), approximate size, and how it gets onto the
  phone (download the PDF; an existing Kiwix ZIM of the site; or a site that would have to be captured).

## Owner addendum (2026-12-02, sent to both researchers)

1. **Find the obscure, high-value government references** a specialist would know, the kind of thing the Emergency
   Response Guidebook (DOT/PHMSA, hazardous materials) is: specialized handbooks, pocket guides, field guides, job
   aids, data tables and databases that rarely show up in general lists but are decisive in their niche. Search each
   domain specifically for them rather than stopping at the well-known agency pages. The ERG itself belongs in the
   list (latest edition, verified). Add a section "Specialist references" to `knowledge-map.md`.
2. **BASTION is phone-only:** there is no PC in the field. Every source must be usable on the phone alone. A web
   database or interactive tool counts only if an offline copy exists or can be made (PDF, ZIM, downloadable data);
   say which, or list it as a gap.

## What to deliver

Write `knowledge-map.md` and `sources.json` (paths in your task instructions).

1. **Topic tree:** domain → topic → subtopic (three levels). Tag each topic with its horizons (trip, disaster,
   collapse, rebuild, generations) and a priority: **life-critical** (wrong or missing costs lives soon),
   **essential** (needed to survive or rebuild), **enrichment** (valuable, not urgent). Be complete; err on the side
   of listing a topic, then rank it.
2. **Sources per topic** (`sources.json`, one object per source): `topic` (tree path), `role` (encyclopedia |
   authoritative-guide), `issuer`, `issuerType` (us-federal | us-state | extension | foreign-government |
   intergovernmental), `title`, `pubNumber`, `edition` (as printed or on the index page), `supersedes`, `url`
   (the issuer's own), `verified` (the date you checked it on the issuer's site, or `false` if you could not), `format`,
   `sizeMB` (approximate), `offline` (how it gets onto the phone), `licence`, `why` (one line: why this source, why
   this edition).
3. **Gaps:** topics with no adequate government source. For each, name the best free non-government option
   separately, clearly marked **not for inclusion without the owner's OK**.
4. **Coverage check against what we had:** after your draft, read the archive's topic index
   (`tools/archive/2026-12-02/index/TOPICS.md`; every topic line is in `topics.tsv` beside it). List any topic it
   covers that your tree missed, add it to the tree marked `from-archive`, and list archived sources that have a
   newer or better government replacement.
5. **Your method and its limits**, in a short closing section.

## Rules

- **Never from memory.** Every edition, date and URL is checked on the issuer's site; anything you could not check
  says `verified: false`. A wrong "latest edition" is the failure this project is trying to stop.
- Read-only web lookups on government and issuer sites are allowed for this task. Download nothing larger than 5 MB;
  install nothing; do not touch the kit, the app, the phone or other folders.
- No AI-written medical or safety content: this is a map of sources, not advice.
- Be honest about uncertainty; "I could not find a current government source for X" is a valid, useful result.
