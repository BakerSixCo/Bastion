# guide-test-1: test the guide screen before building it (plan, written before measuring)

Owner 12-07: "Can we test before spending this time to ensure it's what we want and will fucking work?" This plan
tests the design that the make-it-work trinity agreed on (`docs/kb-research/make-it-work-trinity-2026-12-07/consensus.md`)
on the PC, before any phone code. The bars below were fixed before any number was seen. They are not changed after.

## What is tested

- **The guide screen.** The 64 official pages in the pilot register are grouped under the register's 46 plain topic
  names and its subject areas. Tapping a topic opens its pages whole, word for word.
- **The filter.** Typed words find pages by their title, topic names and the publisher's headings only. Card text is
  never matched, and no model is used. Two variants are fixed now:
  - **A, any word:** list the pages whose title, topic names or headings hold any content word of the question, ranked
    by the summed IDF of the matched words, at most 5.
  - **B, all words:** list only the pages holding every content word. Otherwise list nothing and name the words that
    no page holds.
- **Content words:** `matcher.terms_of`, the same light stemming and function-word list as matcher-1.

## Questions (tuning set only; the sealed holdout is not read)

- **Lay questions:** 162 paraphrases in 79 groups (`paraphrases-tuning.jsonl`). The right page is the labelled
  answer's page.
- **Uncovered topics:** the `topic-*` families (27 groups), for example "What are the signs of malaria?".
- **Other near misses:** qualifier, symptom, negation, age and edibility questions. Reported, with no bar: whether a
  qualifier question lists its base page is an owner decision (the trinity split 2/1).

## Pass bars

1. **Lay questions:** the right page is among the first 5 listed for at least 80% of groups. A group passes only if
   every paraphrase in it passes.
2. **Uncovered topics:** no page is listed for at least 95% of groups (26 of 27).
3. **Browse:** every page is at most 2 taps from the guide screen. Checked by code on the prototype's data.
4. **"Is it what we want":** the owner tries the clickable prototype, built on the real pages.

If neither variant passes bar 1, the next lever is official aliases (MedlinePlus "also called" names, MeSH entry
terms). They would be tested as a separate round with the same bars, not tuned into this one.
