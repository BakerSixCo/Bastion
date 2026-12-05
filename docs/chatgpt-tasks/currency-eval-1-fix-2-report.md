# Currency eval second review fixes

The eval has 30 questions, 23 for tuning and seven in the new holdout. The holdout covers cold injury and eye trauma, including superseded medical points. Retired the four-question water-only holdout at SHA-256 `e001bfdc164efd24226793f29ff94a4a36ff99e96cff256600e508984918773a` because it was read in review. Seed `2026120502` produces the new held-out digest `2a997c87cbfefbff8389ee51d779e1b3773e5f5e6860993d2edfefe131370cf4`.

Eight connected groups keep topics, current/older document pairs and exact document pages or Markdown lines together. They contain bleeding/chest/choking/CPR/animal exposure (11), cold injury (6), water (4), lost hiker/fire (3), snakebite (3), eye trauma (1), household cold-food storage (1), and heat illness (1).

The checker rejects issuer or distinctive title words and terms that announce a disagreement. It permits ordinary topic words such as “snakebite” in a natural question. The old frostbite question was rejected for “Alaska,” and the three old water prompts for “instructions” or “agree.” None of the revised prompts triggered the check.

Ranked cases accept any listed current source first. The clinical frostbite case accepts both the Alaska guideline and the Army cold-injury bulletin. Lay CPR accepts IFRC guidance as well as the Army passage. The altitude-boil tie requires both current sources side by side and keeps the older field-water passage below both with an older-guidance banner. Case provenance points to the merged review JSON and its inventory row numbers. The heat-illness case quotes the full medical-evaluation sentence from file p. 51.

## Earlier exclusions

- `epi-repeat-field` contrasted a prescribing and field repeat-use condition with a clinical drug table, without establishing replacement for the same role.
- `splint-straighten` contrasted routine splinting with an exception for absent circulation. The old wording did not present the same clinical condition.
- `ki-thyroid` compared a general caution with the narrower predisposition subgroup in the FAQ. The passages did not establish a same-population replacement.
- `ors-addition` compared recipes for different care settings and volumes without evidence of supersession on a matched use case.

## Verification

The split script reproduced both datasets and the committed digest. The PDFium/Markdown checker verified 68 citations on their stated pages or lines. An independent `pdftotext` pass verified all 63 PDF citations on 41 pages. The control-character test confirmed that a C1 bullet and a standard bullet normalize to whitespace. Printed table labels were separated from the hypothermia quote, and the HHS citation ends before its bullet list. No retrieval or device run was performed.
