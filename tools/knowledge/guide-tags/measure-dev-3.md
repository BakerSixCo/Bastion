# Measurements 3: the hybrid's threshold, the tags' order (tested on the PC, 12-09, after guide-challenge-2)

guide-challenge-2 showed the tag search finds the right page more often but lists a page for more uncovered topics.
Its threshold (meaning floors plus the hidden not-covered entries) was tuned on Gemini's dev set, where it looked
better than the hybrid's (86 vs 81 of 120 left empty), and did not hold on fresh topics. So the revision takes the
threshold from the certified names-only hybrid: nothing is listed unless the hybrid lists something, which makes the
uncovered results equal to the hybrid's on any set. The tags then order the pages. No setting was tuned; the two
orders were fixed before measuring, and "tags order" is chosen because it found more on the dev set.

`GUIDE_TAGS_ONLY=revised python -I guide_tags.py measure dev-gemini.jsonl`. Columns: dev covered right page in first
5 (typed / spoken) | dev uncovered nothing listed (typed / spoken) | tuning lay exact, same-topic of 87 | tuning
uncovered nothing listed of 27 | covered subject of 95.

```
  shipped hybrid (names only)        | 87/171 88/171 (= 175/342) | 51/60 30/60 | 85, 86 | 17 | 86
  final (tags gate)                  | 145/171 150/171 (= 295/342) | 52/60 34/60 | 85, 86 | 18 | 86
  revised: hybrid lists, tags order  | 102/171 127/171 (= 229/342) | 51/60 30/60 | 85, 86 | 17 | 88
  revised: hybrid lists, fused order | 102/171 125/171 (= 227/342) | 51/60 30/60 | 86, 86 | 17 | 88
```

Next: guide-challenge-3, a fresh sealed set by the same writers, with `revised("tags")` as the primary.
