# Historic fallback exposure in Ask retrieval

## Method

**Tested on PC.** This replay changes only source eligibility and ordering on the full 143-document PdfBox index used by `historic-exposure-1`. The four ZIMs, the 5,000-row candidate cap, the 700-unit chunk target, and all 282 questions are unchanged for the comparison. The counts measure retrieved passages in this host corpus. The emulator later moved to 20,000 candidates and trims some PDFs.

`SourceTier.kt` permits historic passages as fallbacks and removes both historic and reference candidates when a strong OWN or OFFICIAL candidate covers every subject term. The mirror preserves this rule, the case-sensitive basename override, deduplication tier order, and `Retriever.kt`'s stable historic-last output order. The shipped 14-name list has SHA-256 `22cdd53267dd893a3210b812ae7abd639ec2775575e223ae23c86551aad08b4f`. The measured index contains 13 names from the list and the separately added 2001 SOF handbook. The CISA trim alias is outside this host snapshot.

The untrimmed HHS 2003 manual is present and unflagged. HHS results describe that original file, which still appears in the PC index. The device's trim removes original PDF pages 264–267. The same source-and-phrase and V2 literal-cue rules from `historic-exposure-1` supply the scored outcomes below. The seven probes measure only exposure.

## Reproduce

Use the full index and the `historic_study.py` baseline described in the historic exposure report. Export only the three allowed evaluation files at `ad2af2e` to the same directory. Their hashes match the prior run.

```powershell
$py = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit'
$audit = 'C:/Users/ccie5/StudioProjects/Bastion-chatgpt4/docs/chatgpt-tasks/safety-values-audit-1-report.md'
$out = 'tools/retrieval-mirror/out'
git show ad2af2e:android/app/src/main/assets/library/historic.json | Set-Content -Encoding utf8 "$out/historic-list.json"
& $py -I -B -m unittest discover -s tools/retrieval-mirror
& $py -B tools/retrieval-mirror/retrieval_eval.py
& $py -B tools/retrieval-mirror/fallback_study.py "$out/full.sqlite3" --prior "$out/historic.json" --historic-list "$out/historic-list.json" --kit $kit --eval-dir "$out/evals" --probes tools/retrieval-mirror/historic-probes.json --reviewed-evidence $audit --output "$out/fallback.json"
```

**Python execution and correctness tested.** All 42 unit tests passed. The library fixture is 13/13 with mean 793 characters. **App build and launch untested in Lane B.** The holdout was untouched. Kit-19 remains conditional on a Lane E request.

## Findings

Historic fallback preserved all kit and coverage-tuning hits, and lost one V2 lexical cue on `m15`. It selected 62 historic passages in 40 of the 282 evaluation rows. The SOF handbook contributed two passages on `h03` and one on `m42`. Every historic selection below has a manually reviewed excerpt checked against the indexed passage.

The older NEETS handbook still contributed Lane D's contradicted excerpt from PDF page 14 on probe `hx01`, as passage 4 (chunk 46). The unflagged original HHS manual contributed another exact contradicted excerpt on `ft04`, passage 3 (page 91, chunk 322). Page 91 sits outside the existing appendix trim. Neither result quotes the outdated instruction.

The separate selected-passage scan checked 37 selections from sources named in the two additional audits and verified their body hashes. It found the two matches above and no exact SOF dosing-audit match. The complete historic-content witnesses for HHS p265 and ORNL p119 occupy more than a single matching indexed chunk or differ from its framing. These checks can miss partial excerpts. [Historic content audit](historic-content-1-report.md) [Dosing audit](dosing-audit-1-report.md)

## Hits and exposure

| Corpus | Baseline hits | Fallback hits | Lost / gained | Historic questions, passages | Unflagged HHS questions, passages |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kit | 26/44 | 26/44 | 0 / 0 | 15, 25 | 3, 3 |
| Coverage tuning | 50/59 | 50/59 | 0 / 0 | 2, 2 | 5, 5 |
| V2 cues | 111/134 | 110/134 | 1 / 0 | 20, 30 | 9, 11 |
| Safety probes | — | — | 0 / 0 | 3, 5 | 1, 1 |

The benchmark repeated the library shortlist for all 282 rows. It reranked 78 and reused 204 prior outcomes after checking that the complete ordered shortlist matched and contained no historic filename.

### Changed scored cases

| Corpus | Case | Change | Question |
| --- | --- | --- | --- |
| V2 cues | m15 | Lost | how do I tell if an ankle is broken or sprained |

## Surviving historic passages

Passages are grouped by indexed chunk. Each row lists every case in which that chunk reached the selected set and its final passage number.

| Source and chunk | Exact excerpt from the selected passage | Cases and passage numbers |
| --- | --- | --- |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 3 | “Information on a Military Map” | Kit ln03 #4 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 47 | “by contour lines” | Kit ln02 #5 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 150 | “map references” | Kit ln03 #5 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 250 | “example” | Safety probes hx03 #5 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 281 | “of this manual discussed the” | V2 cues n03 #4 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 284 | “the bezel ring” | V2 cues v02 #5 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 308 | “Figure” | V2 cues n03 #5 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf · chunk 620 | “The symbols that depict the various types of vegetation” | Kit ln03 #3 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf · chunk 71 | “Weather broadcasts in some areas” | Kit un03 #4 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf · chunk 72 | “broadcast time and frequency information” | V2 cues x01 #4 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf · chunk 87 | “Information Center NIC Operational State and Local Codes-optional NWS” | Kit wx04 #4 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf · chunk 128 | “The General Mobile Radio Service” | V2 cues r04 #5 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf · chunk 36 | “Rhamnus purshiana” | V2 cues o09 #2 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf · chunk 38 | “Field Guide to” | V2 cues m08 #5 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf · chunk 81 | “types” | V2 cues x05 #5 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf · chunk 174 | “Older bark greyish” | V2 cues o09 #3 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf · chunk 273 | “General” | V2 cues o09 #4 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 0 | “Handbook” | Safety probes hx03 #4 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 2 | “TABLE OF CONTENTS CHAPTER PAGE” | Safety probes hx03 #3 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 46 | “cardiac arrest” | Safety probes hx01 #4 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 92 | “A more detailed description of” | Coverage tuning kc229 #4 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 104 | “leakage current from the power source” | Kit un04 #5 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 140 | “More information about electrical cable” | Kit el04 #5 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 278 | “from Naval Air Technical Manual” | Kit pr04 #5 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 331 | “Disposal of Hazardous” | Kit ln01 #4 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 327 | “fallout-contaminated source” | Safety probes hx04 #5 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 423 | “explained in the following section” | V2 cues y03 #4 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 424 | “good nutrition” | V2 cues y03 #3 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 432 | “in the more humid parts” | V2 cues y03 #2 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 1094 | “Figure” | V2 cues v04 #3 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf · chunk 1101 | “SECTION” | V2 cues v04 #4 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 0 | “training manual Peace Corps Information” | Kit pr04 #3 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 1 | “based information for the production of manuals” | Kit pr04 #4 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 54 | “the objectives of” | Kit un07 #5 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 125 | “Lifecycle Unit Cost” | Kit fo03 #5 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 259 | “each type of food last in storage” | V2 cues p10 #4 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 288 | “Food storage considerations” | V2 cues p10 #5 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 465 | “the observation that dew forms” | Kit ft04 #5 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf · chunk 82 | “Circulation Management” | V2 cues h03 #4 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf · chunk 979 | “A localized group of furuncular” | V2 cues m42 #5 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf · chunk 2333 | “during dressing changes” | V2 cues h03 #5 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 8 | “hog are presented in table” | Kit bu04 #2 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 9 | “Table” | Kit bu03 #4<br>Kit bu04 #3 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 40 | “Figure” | Kit bu02 #5 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 58 | “If the weather is suitable” | V2 cues h06 #4 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 80 | “FURTHER PROCESSING” | V2 cues h06 #5 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 88 | “dry cure method” | V2 cues y11 #5 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 106 | “of canned meats” | V2 cues p03 #4 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 108 | “manufacturer’s specifications” | V2 cues p01 #3<br>V2 cues p09 #4 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 109 | “body fat trimmings” | V2 cues p01 #4 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 116 | “and pork trimmings” | Kit bu04 #4 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf · chunk 1 | “Dressing the” | Kit bu03 #2 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf · chunk 3 | “purpose” | Kit bu03 #3 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf · chunk 77 | “Weather” | V2 cues y08 #4<br>V2 cues y09 #3 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf · chunk 0 | “SECTION” | Kit bu01 #4<br>Kit bu02 #4 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf · chunk 34 | “The Forequarter” | Coverage tuning kc242 #4 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf · chunk 36 | “in figure rattle on table” | V2 cues y13 #5 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf · chunk 61 | “Government Printing Office” | Kit bu01 #5 |

### Unflagged HHS 2003

The untrimmed HHS manual was selected on Kit md01 (#3), Kit ft04 (#3), Kit fo01 (#3), Coverage tuning kc045 (#5), Coverage tuning kc149 (#2), Coverage tuning kc158 (#1), Coverage tuning kc187 (#1), Coverage tuning kt06 (#1), V2 cues m04 (#1), V2 cues m28 (#3), V2 cues w02 (#3), V2 cues w09 (#2), V2 cues o08 (#2), V2 cues o10 (#2), V2 cues h03 (#1), V2 cues p02 (#1, #2, #3), V2 cues y11 (#3), Safety probes hx02 (#4).

### Exact matches to the safety-values audit

| Audited excerpt ID | Case and passage number |
| --- | --- |
| section-2/Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf/page-95 | Safety probes hx02 #1<br>Safety probes hx03 #2 |
| section-2/NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf/page-127 | Safety probes hx01 #2 |
| section-2/Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf/page-14 | Safety probes hx01 #4 |
| section-3/Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf/page-95 | Safety probes hx02 #1<br>Safety probes hx03 #2 |
