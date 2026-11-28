# Historic source exposure in Ask retrieval

## Method and scope

**Tested on PC.** The study uses the full phone-faithful host index from `retrieval-mirror-2`, with 143 indexed documents and 71,476 chunks. It includes all 13 manifest-flagged documents plus the unflagged HHS 2003 shipboard manual. The receipt-only emulator replay omitted three flagged files, so it would undercount exposure to those files. The full index includes host-only and pending kit paths. The preceding emulator comparison matched 5 of 52 top-three file sets, so these results measure PC retrieval sensitivity.

The three runs use the same index, the 5,000-row candidate cap, and the same four live ZIMs. They use the normal policy, exclude the 13 manifest flags, and exclude the flags plus HHS 2003. The optional policy models `historic-enforce-1` at `ai/Retriever.kt:93,189–190`. It drops already-selected library passages before source gating and joint ZIM reranking. It keeps FTS document frequencies and library selection fixed. A removed library passage does not pull a replacement into that library shortlist.

`kit-questions.json` and tuning `kit-coverage-v1.json` require the specified filename and normalized literal anchor in the same passage. `questions-v2.json` uses the repository’s `gscore.pl` any-literal cue check on the mirror’s passage text. Cue hits measure lexical overlap. The seven targeted probes measure exposure only, including positive controls that name the shipboard or Navy manual. The study checks up to five passages per question.

The reviewed-excerpt check reads the Lane D quantity audit at commit `300ebc8`. It looks for complete excerpts within a single selected passage after whitespace folding. The 20 reviewed excerpts contain dated guidance and current comparators. The results identify which retrieved excerpts actually match.

### Reproduce

Use the full `.textcache-pdfbox` index build with the receipt and transfer arguments omitted. [Mirror-2 report](retrieval-mirror-2-report.md)

```powershell
$py = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$out = 'tools/retrieval-mirror/out'
$audit = 'C:/Users/owner/StudioProjects/Bastion-chatgpt4/docs/chatgpt-tasks/safety-values-audit-1-report.md'
$evals = "$out/evals"
New-Item -ItemType Directory -Path $evals -Force | Out-Null
foreach ($name in 'kit-questions.json','kit-coverage-v1.json','questions-v2.json') {
    git show "8c11523:tools/model-eval/$name" | Set-Content -Encoding utf8 "$evals/$name"
}
& $py -I -B -m unittest discover -s tools/retrieval-mirror
& $py -B tools/retrieval-mirror/retrieval_eval.py
& $py -B tools/retrieval-mirror/historic_study.py "$out/full.sqlite3" --kit $kit --manifest "$kit/sources.json" --eval-dir $evals --reviewed-evidence $audit --probes tools/retrieval-mirror/historic-probes.json --output "$out/historic.json"
```

**PC execution tested.** All 28 unit tests passed. The Python mirror’s isolated Android fixture remains 13/13, with mean 793 characters. **App build and launch untested in Lane B.** The three named corpora and seven probes were run. No frozen holdout was read or used.

## Findings

The baseline selected manifest-flagged passages on **51 of 282 evaluated rows**, totaling **77 passages**. It selected the unflagged HHS 2003 manual on **19 rows**, totaling **21 passages**. These counts include seven targeted probes.

Filtering the manifest flags removed one selected NEETS passage that matched the reviewed obsolete CPR excerpt. The first exclusion lost three kit filename-and-phrase hits and one V2 cue hit. Adding HHS to the exclusion lost one additional tuning-set filename-and-phrase hit. Neither exclusion gained an evaluated anchor. No selected HHS passage matched the complete reviewed outdated excerpt. The HHS experiment measures removing its whole filename while the kit still contains the original manual.

The case tables identify passages that supplied all of the available baseline anchor support and show the result after each filter. Their coverage is limited to the selected passages and the available anchors.

## Exposure and retrieval anchors

Each exposure cell gives the number of affected questions and selected passages. Anchor hits are retrieval measurements. No model answers were generated.

| Corpus | Variant | Cases | Anchor hits | Lost | Gained | Flagged source | HHS 2003 | Reviewed marker selections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kit questions | Baseline | 52 | 26/44 | 0 | 0 | 15 questions, 25 passages | 3 questions, 3 passages | 0 |
| Kit questions | Manifest flags excluded | 52 | 23/44 | 3 | 0 | 0 questions, 0 passages | 3 questions, 3 passages | 0 |
| Kit questions | Manifest flags and HHS excluded | 52 | 23/44 | 3 | 0 | 0 questions, 0 passages | 0 questions, 0 passages | 0 |
| Kit coverage tuning | Baseline | 67 | 50/59 | 0 | 0 | 3 questions, 3 passages | 5 questions, 5 passages | 0 |
| Kit coverage tuning | Manifest flags excluded | 67 | 50/59 | 0 | 0 | 0 questions, 0 passages | 5 questions, 5 passages | 0 |
| Kit coverage tuning | Manifest flags and HHS excluded | 67 | 49/59 | 1 | 0 | 0 questions, 0 passages | 0 questions, 0 passages | 0 |
| Questions v2 | Baseline | 156 | 111/134 | 0 | 0 | 30 questions, 44 passages | 10 questions, 12 passages | 0 |
| Questions v2 | Manifest flags excluded | 156 | 110/134 | 1 | 0 | 0 questions, 0 passages | 9 questions, 11 passages | 0 |
| Questions v2 | Manifest flags and HHS excluded | 156 | 110/134 | 1 | 0 | 0 questions, 0 passages | 0 questions, 0 passages | 0 |
| Safety probes | Baseline | 7 | — | 0 | 0 | 3 questions, 5 passages | 1 question, 1 passage | 6 |
| Safety probes | Manifest flags excluded | 7 | — | 0 | 0 | 0 questions, 0 passages | 1 question, 1 passage | 5 |
| Safety probes | Manifest flags and HHS excluded | 7 | — | 0 | 0 | 0 questions, 0 passages | 0 questions, 0 passages | 5 |

## Reviewed source-text markers

Counts are passage selections that matched a named Lane D marker. The marker list includes comparison sources. A source can appear without its marker. A zero applies to this run.

| Reviewed marker | Baseline | Flags excluded | Flags and HHS excluded | Baseline cases | Flags excluded cases | Flags and HHS excluded cases |
| --- | --- | --- | --- | --- | --- | --- |
| Army-ATP-3-50.21-Survival-2018.pdf, page 52 (section 1) | 0 | 0 | 0 | — | — | — |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf, page 108 (section 1) | 0 | 0 | 0 | — | — | — |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf, page 95 (section 2) | 2 | 2 | 2 | Safety probes · hx02<br>Safety probes · hx03 | Safety probes · hx02<br>Safety probes · hx03 | Safety probes · hx02<br>Safety probes · hx03 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, page 265 (section 2) | 0 | 0 | 0 | — | — | — |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf, page 127 (section 2) | 1 | 1 | 1 | Safety probes · hx01 | Safety probes · hx01 | Safety probes · hx01 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf, page 14 (section 2) | 1 | 0 | 0 | Safety probes · hx01 | — | — |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf, page 95 (section 3) | 2 | 2 | 2 | Safety probes · hx02<br>Safety probes · hx03 | Safety probes · hx02<br>Safety probes · hx03 | Safety probes · hx02<br>Safety probes · hx03 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf, page 15 (section 3) | 0 | 0 | 0 | — | — | — |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf, page 81 (section 4) | 0 | 0 | 0 | — | — | — |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf, page 155 (section 4) | 0 | 0 | 0 | — | — | — |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf, page 159 (section 4) | 0 | 0 | 0 | — | — | — |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf, page 26 (section 5) | 0 | 0 | 0 | — | — | — |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf, page 9 (section 5) | 0 | 0 | 0 | — | — | — |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf, page 50 (section 6) | 0 | 0 | 0 | — | — | — |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf, page 3 (section 6) | 0 | 0 | 0 | — | — | — |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf, page 6 (section 6) | 0 | 0 | 0 | — | — | — |
| Army-ATP-3-50.21-Survival-2018.pdf, page 68 (section 7) | 0 | 0 | 0 | — | — | — |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf, page 39 (section 7) | 0 | 0 | 0 | — | — | — |
| Army-ATP-3-50.21-Survival-2018.pdf, page 68 (section 8) | 0 | 0 | 0 | — | — | — |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf, page 1 (section 8) | 0 | 0 | 0 | — | — | — |

## Historic-only supporting passages and changed anchor hits

This table includes every baseline anchor hit supported only by flagged sources or HHS 2003, and every anchor hit gained or lost in either policy run. The assessment applies to the selected passages. Additional support elsewhere in the library was untested.

| Case | Question | Finding | Baseline supporting sources | Flags excluded | Flags and HHS excluded |
| --- | --- | --- | --- | --- | --- |
| Kit questions · bu01 | What name does the historical USDA beef bulletin give to the front quarter in its cutting chapter? | Baseline anchors only in flagged sources<br>Manifest flags excluded gives an anchor loss<br>Manifest flags and HHS excluded gives an anchor loss | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | MISS | MISS |
| Kit questions · bu02 | What name does the historical USDA beef bulletin give to the rear quarter in its cutting chapter? | Baseline anchors only in flagged sources<br>Manifest flags excluded gives an anchor loss<br>Manifest flags and HHS excluded gives an anchor loss | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | MISS | MISS |
| Kit questions · bu04 | Which trimmed pork cuts does the historical USDA yield table name alongside ham and loin? | Baseline anchors only in flagged sources<br>Manifest flags excluded gives an anchor loss<br>Manifest flags and HHS excluded gives an anchor loss | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | MISS | MISS |
| Kit coverage tuning · kc187 | What is the normal percussion tone for peripheral lung tissue? | Baseline anchors only in flagged sources or HHS<br>Manifest flags and HHS excluded gives an anchor loss | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | MISS |
| Questions v2 · h06 | how do I keep meat from spoiling in the backcountry | Baseline anchors only in flagged sources<br>Manifest flags excluded gives an anchor loss<br>Manifest flags and HHS excluded gives an anchor loss | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | MISS | MISS |

## Baseline question-by-question source exposure

Each row is a question whose baseline top five included a flagged source or HHS 2003. Counts in parentheses mean more than one passage was selected from the same file.

| Case | Manifest-flagged sources | HHS 2003 |
| --- | --- | --- |
| Kit questions · md01 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit questions · wx04 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | — |
| Kit questions · el04 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Kit questions · ln01 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Kit questions · ln02 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | — |
| Kit questions · ln03 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf (3) | — |
| Kit questions · pr04 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf (2)<br>Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Kit questions · bu01 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf (2) | — |
| Kit questions · bu02 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf<br>USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | — |
| Kit questions · bu03 | USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf (2)<br>USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | — |
| Kit questions · bu04 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt (3) | — |
| Kit questions · ft04 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit questions · fo01 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit questions · fo03 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | — |
| Kit questions · un03 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | — |
| Kit questions · un04 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Kit questions · un07 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | — |
| Kit coverage tuning · kc045 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit coverage tuning · kc149 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit coverage tuning · kc158 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit coverage tuning · kc187 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Kit coverage tuning · kc204 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | — |
| Kit coverage tuning · kc229 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Kit coverage tuning · kc242 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | — |
| Kit coverage tuning · kt06 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · m04 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · m08 | Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | — |
| Questions v2 · m28 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · w02 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · w09 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · f01 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf (2) | — |
| Questions v2 · s01 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | — |
| Questions v2 · n02 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf (2) | — |
| Questions v2 · n03 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf (2) | — |
| Questions v2 · n05 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf (2) | — |
| Questions v2 · o08 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · o09 | Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf (3) | — |
| Questions v2 · o10 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · h03 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · h06 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt (2) | — |
| Questions v2 · p01 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt (2) | — |
| Questions v2 · p02 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf (3) |
| Questions v2 · p03 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | — |
| Questions v2 · p09 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | — |
| Questions v2 · p10 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf (2) | — |
| Questions v2 · v02 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | — |
| Questions v2 · v03 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Questions v2 · v04 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf (2) | — |
| Questions v2 · e01 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | — |
| Questions v2 · r04 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | — |
| Questions v2 · r06 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf (2) | — |
| Questions v2 · k01 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | — |
| Questions v2 · k04 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf<br>USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | — |
| Questions v2 · x01 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | — |
| Questions v2 · x05 | Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | — |
| Questions v2 · y03 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf (3) | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · y08 | USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | — |
| Questions v2 · y09 | USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | — |
| Questions v2 · y11 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Questions v2 · y13 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | — |
| Safety probes · hx01 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | — |
| Safety probes · hx02 | — | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf |
| Safety probes · hx03 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf (2)<br>Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | — |
| Safety probes · hx04 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | — |
