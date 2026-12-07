# Claude (Opus 5.5), sealed before the others answered

**1. Method.** Mostly yes. Copying text (extractive) instead of rewriting it (abstractive) is the established choice
when a reader acts on the text without checking it: rewriting adds unsupported statements (Maynez et al., ACL 2020).
A curated reference shelf that dates and attributes each source is also how consumer health information is normally
judged (DISCERN and HONcode-style criteria: source, date, balance). Changes:
- **Build the question set first.** Make coverage of real field questions the target, not the number of sections
  carded. Cards exist to answer questions people ask in the field; a section nobody asks about adds only matching
  risk.
- **Prefer lay-audience sources.** Military and trained-audience text assumes kit and training. Rank it below lay
  sources and label it.
- **Measure readability without rewriting.** Score each source (PEMAT, a reading-grade formula). Where independent
  current sources agree, show the more readable one first.

**2. Prepare, in order:**
1. Pick the pilot sources: current, lay or trained audience, free to share. Check each edition against the issuer's
   own index on the PC.
2. Parse quality: compare each section's text with the PDF text layer, sample the heading tree, and check tables cell
   by cell.
3. Fill the register fields every gate reads (audience, current, authority class).
4. Write the question sets independently of the cards: a frozen tuning set and a sealed holdout.
5. Build the builder, gates and planted-defect test.
6. Write the asks and check their relevance.
7. On the phone: card renderer, page view, banners and menu.
8. Run the evals on a device.
9. Add release checks to the phone check script.

**3. Model-labelled relevance.** Acceptable as a bound, with safeguards. Relevance labelling by LLMs has been shown to
track human preference labels closely (Thomas et al., 2023, Bing; UMBRELA, 2024, on TREC). That holds for relevance
only, never for medical correctness, which is never asked. Safeguards:
- the three families label blind and independently;
- only unanimous labels count, and any disagreement means no automatic match;
- some holdout questions are near-misses (the same topic but a different situation, population or region), because
  that is where errors hide.

**4. Risks:**
- a match on the right topic for the wrong situation (snake species, child versus adult, cold versus heat);
- official guidance that has since changed but is still marked current;
- sections that assume equipment a lay person lacks;
- parse errors (merged columns, shifted table cells);
- figures that carry the meaning.

Do not build: summaries, stitching several sections together, "key point" extraction, translation, or any model
choosing which source is right.

**5. Radio.** Right. Few units will fit, and that is the honest result. A pointer ("see BASTION card X") does not help
radio-only users, so do not send one.

**ADOPT WITH CHANGES:** build the question set first and measure coverage of it, preferring lay-audience sources.
