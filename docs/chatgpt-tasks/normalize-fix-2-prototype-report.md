# Guarded PDF normalization prototype

The host prototype recovered **130 document/prefix matches across 46 PDFs** and **3,294 page/prefix matches**, with zero measured losses. It retained all **138 baseline anchors** and preserved every checked digit and numeric-range spelling across **118 PDFs and 16,085 pages**.

## Kotlin-ready order

Use the output of the current `android/app/src/main/java/com/bastion/terminal/data/DocExtract.kt` `normalizePdf`, including the existing U+FFFD cleanup. Apply the following passes in order. The protection alternation comes first in each regex so a matched range is returned literally. Process page-cache copies separately in the host audit. The app retains its existing document-level normalization boundary.

```kotlin
val z = """\p{Zs}"""
val token = """[\p{L}\p{N}_]"""
val decimal = """\p{Nd}+(?:[.,\u066B\u066C]\p{Nd}+)*"""
val sign = """[+\-\u2212]?"""
val rangeDash = """[-\u2010-\u2015\u2212]"""
val sep = "(?:" + rangeDash + "|(?i:to))"
val roman = "(?<!" + token + ")[IVXLCDMivxlcdm]{1,15}" + z + "*" +
    rangeDash + z + "*[IVXLCDMivxlcdm]{1,15}(?!" + token + ")"
val numericRange = sign + decimal + z + "*" + sep + z + "*" + sign + decimal
val cardinal = "(?i:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|" +
    "thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|" +
    "fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|trillion)"
val endpoint = cardinal + "(?:" + z + "+" + cardinal + ")*"
val wordRange = "(?<!" + token + ")" + endpoint +
    "(?:" + z + "*" + sep + z + "*" + endpoint + ")+(?!" + token + ")"
val prefix = "(" + roman + "|" + numericRange + "|" + wordRange + ")|"
val rules = listOf("""\u00AD+""", """\p{Zs}+""",
    """[\u2010-\u2013\u2212]""", """[\u2014\u2015]""")
val rangeMarks = "+-\u2010\u2011\u2012\u2013\u2014\u2015\u2212/.\u2044,:\u066B\u066C"
    .map { it.code }.toSet()

var text = normalized  // Output of current DocExtract.normalizePdf.
for ((phase, rule) in rules.withIndex()) {
    val input = text
    text = Regex(prefix + rule).replace(input) { m ->
        if (m.groups[1] != null) {
            m.value
        } else {
            val start = m.range.first
            val end = m.range.last + 1
            val left = if (start > 0) Character.codePointBefore(input, start) else -1
            val right = if (end < input.length) Character.codePointAt(input, end) else -1
            val letters = Character.isLetter(left) && Character.isLetter(right)
            when (phase) {
                0 -> if (letters) "" else m.value
                1 -> {
                    val prevDigit = Character.isDigit(left)
                    val nextDigit = Character.isDigit(right)
                    val numeric = prevDigit && (nextDigit || right in rangeMarks) ||
                        nextDigit && left in rangeMarks
                    if (numeric) m.value else " "
                }
                2 -> if (letters) "-" else m.value
                else -> if (letters) " - " else m.value
            }
        }
    }
}
val result = text.replace(Regex("""[ \t]+"""), " ").trim()
```

Inline U+00AD deletion requires letters directly on both sides. All 54 observed corpus soft hyphens stay intact. An earlier wrap-joining prototype fused at least four independent source fragments in the forest guide. Further Xpdf review showed that some U+00AD marks hidden by OCR debris are meaningful month-range or compound punctuation. Roman and English-spelled ranges needed separate guards, with lowercase Roman ranges present in the kit. The padded ASCII long dash retains the visible transition between clauses while supplying an FTS4 separator.

`normalize2-vectors.json` contains 48 raw inputs and expected outputs. Its cases include actual legacy cleanup, source-visible ranges, apostrophes and combining marks, plus the revised discretionary-hyphen guards. The Java translation of the patterns and code-point checks passed all 48 with Temurin 21. Android regex initialization and actual Kotlin integration remain untested.

## Corpus and review

The baseline projects the existing app fix for U+FFFD onto the page-framed sort-by-position cache. This is a single horizontal-collapse pass after replacement. It preserves the result of the existing hyphen-wrap rule, whose input letter classification is the same with either U+FFFD or an ASCII space. The new pass runs once on that baseline. The shared cache is used read-only. The optional raw extractor path `--normalize2` requires a separate output directory.

Native SQLite 3.49.1 tested 5,643 candidate document/term pairs with quoted prefix MATCH. There were 127 distinct spellings among the 130 document/prefix gains. A page gain can coexist with an already searchable occurrence elsewhere in the file. The tokenizer emitted 17,543 additional exact alphabetic occurrences and removed zero. The term counts and exact occurrences are separate measures. Changes occurred on 3,905 pages in 88 files.

| Anchor corpus | Baseline | Prototype | Lost |
| --- | ---: | ---: | ---: |
| Kit coverage tuning | 56/59 | 56/59 | 0 |
| Kit coverage holdout | 38/38 | 38/38 | 0 |
| Kit questions | 44/44 | 44/44 | 0 |

The three existing positional-column misses `kc045`, `kc195` and `kc255` remain absent. The independent numeric check found zero pages with changes to ordered decimal digits, numeric expressions, decimal ranges, Roman ranges or English cardinal ranges. Total changed sites were 452 space runs, 553 short dashes, and 8,196 visible long-dash replacements.

Three reviewers checked all 200 deterministic sample contexts individually (IDs 1–66, 67–133, 134–200). The sample contains 40 space edits, 35 short dashes, and 125 long dashes. Reviewers observed zero newly joined words or reassigned quantities. Existing OCR and field-placement defects remain out of scope. In representative examples the new long dash is still visible beside its clause, an intact Roman range stayed unchanged, and numbers in nearby table cells stayed with their labels.

Four representative raw PDFs (forest plants, wood gas, Constitution Supplement, and home canning) produced byte-identical output to the linked comparison cache, with the pinned AAR and `--normalize2`. Eight focused Python tests passed. App compilation, launch, on-device retrieval, and final answer behavior are untested.

## Reproduce

```powershell
$out = Join-Path $env:TEMP bastion-normalize2-validated
python -B tools/pdftext/normalize2.py --output $out
python -B tools/pdftext/normalize2_measure.py --baseline (Join-Path $out baseline) --comparison (Join-Path $out comparison) --output (Join-Path $out measure)
python -B -m unittest discover -s tools/pdftext -p 'test_normalize2*.py' -v
```

The audit writes detailed document, term, anchor, and numeric results under the caller’s chosen output, and the comparison generator writes `sample.tsv` beside the caches.

## Per-document measurements

| PDF | Pages changed / total | Prefixes tested | Document prefix gains / losses | Page prefix gains / losses |
| --- | ---: | ---: | ---: | ---: |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 82 / 380 | 479 | 16 / 0 | 380 / 0 |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 85 / 92 | 853 | 15 / 0 | 223 / 0 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 62 / 193 | 106 | 13 / 0 | 63 / 0 |
| GPO-Constitution-Annotated-2022.pdf | 2259 / 2780 | 1150 | 6 / 0 | 1662 / 0 |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 46 / 268 | 134 | 6 / 0 | 40 / 0 |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 19 / 55 | 55 | 6 / 0 | 34 / 0 |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 12 / 32 | 57 | 6 / 0 | 21 / 0 |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | 14 / 36 | 50 | 6 / 0 | 16 / 0 |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | 9 / 14 | 51 | 6 / 0 | 15 / 0 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 36 / 723 | 110 | 4 / 0 | 26 / 0 |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 81 / 240 | 252 | 3 / 0 | 70 / 0 |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | 12 / 52 | 19 | 3 / 0 | 8 / 0 |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 393 / 482 | 293 | 2 / 0 | 281 / 0 |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | 24 / 44 | 82 | 2 / 0 | 16 / 0 |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 9 / 36 | 21 | 2 / 0 | 8 / 0 |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | 9 / 24 | 19 | 2 / 0 | 6 / 0 |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 5 / 48 | 10 | 2 / 0 | 5 / 0 |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 3 / 25 | 8 | 2 / 0 | 3 / 0 |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 28 / 356 | 166 | 1 / 0 | 36 / 0 |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 36 / 206 | 95 | 1 / 0 | 27 / 0 |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 80 / 338 | 129 | 1 / 0 | 16 / 0 |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 22 / 317 | 98 | 1 / 0 | 16 / 0 |
| Army-ATP-3-50.21-Survival-2018.pdf | 23 / 228 | 49 | 1 / 0 | 14 / 0 |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 39 / 173 | 92 | 1 / 0 | 14 / 0 |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 16 / 182 | 48 | 1 / 0 | 11 / 0 |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 9 / 259 | 114 | 1 / 0 | 11 / 0 |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | 19 / 125 | 7 | 1 / 0 | 8 / 0 |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 4 / 140 | 16 | 1 / 0 | 6 / 0 |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 13 / 174 | 28 | 1 / 0 | 5 / 0 |
| NIST-SP-811-Guide-to-SI-2008.pdf | 12 / 90 | 22 | 1 / 0 | 4 / 0 |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | 4 / 18 | 9 | 1 / 0 | 4 / 0 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 15 / 245 | 38 | 1 / 0 | 3 / 0 |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 3 / 81 | 3 | 1 / 0 | 3 / 0 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 4 / 34 | 9 | 1 / 0 | 3 / 0 |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | 4 / 24 | 7 | 1 / 0 | 3 / 0 |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 9 / 80 | 16 | 1 / 0 | 2 / 0 |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 2 / 136 | 6 | 1 / 0 | 2 / 0 |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | 2 / 3 | 3 | 1 / 0 | 2 / 0 |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | 2 / 10 | 8 | 1 / 0 | 2 / 0 |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | 2 / 12 | 4 | 1 / 0 | 2 / 0 |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 2 / 29 | 4 | 1 / 0 | 1 / 0 |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 2 / 23 | 4 | 1 / 0 | 1 / 0 |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | 1 / 10 | 2 | 1 / 0 | 1 / 0 |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | 1 / 2 | 2 | 1 / 0 | 1 / 0 |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | 1 / 6 | 2 | 1 / 0 | 1 / 0 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 10 / 240 | 16 | 1 / 0 | 1 / 0 |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 87 / 142 | 223 | 0 / 0 | 43 / 0 |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 51 / 258 | 110 | 0 / 0 | 28 / 0 |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | 18 / 133 | 56 | 0 / 0 | 20 / 0 |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 37 / 95 | 102 | 0 / 0 | 20 / 0 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 18 / 154 | 20 | 0 / 0 | 14 / 0 |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 10 / 136 | 34 | 0 / 0 | 13 / 0 |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 25 / 142 | 43 | 0 / 0 | 10 / 0 |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 18 / 492 | 45 | 0 / 0 | 8 / 0 |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 10 / 254 | 31 | 0 / 0 | 7 / 0 |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 7 / 144 | 5 | 0 / 0 | 7 / 0 |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | 8 / 106 | 28 | 0 / 0 | 6 / 0 |
| army-tm-3-34-46-electrical-systems.pdf | 10 / 268 | 13 | 0 / 0 | 5 / 0 |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 10 / 68 | 25 | 0 / 0 | 5 / 0 |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 8 / 202 | 18 | 0 / 0 | 3 / 0 |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 4 / 58 | 10 | 0 / 0 | 2 / 0 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 3 / 410 | 7 | 0 / 0 | 2 / 0 |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 1 / 32 | 6 | 0 / 0 | 2 / 0 |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 3 / 349 | 6 | 0 / 0 | 2 / 0 |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 6 / 177 | 16 | 0 / 0 | 2 / 0 |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | 3 / 49 | 4 | 0 / 0 | 2 / 0 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 3 / 25 | 7 | 0 / 0 | 2 / 0 |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | 6 / 28 | 16 | 0 / 0 | 2 / 0 |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 5 / 22 | 6 | 0 / 0 | 2 / 0 |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 1 / 64 | 3 | 0 / 0 | 1 / 0 |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 1 / 91 | 2 | 0 / 0 | 1 / 0 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 1 / 255 | 4 | 0 / 0 | 1 / 0 |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 1 / 75 | 2 | 0 / 0 | 1 / 0 |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 1 / 21 | 4 | 0 / 0 | 1 / 0 |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 2 / 364 | 6 | 0 / 0 | 1 / 0 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 1 / 290 | 2 | 0 / 0 | 1 / 0 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 1 / 153 | 2 | 0 / 0 | 1 / 0 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 4 / 17 | 8 | 0 / 0 | 1 / 0 |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | 2 / 74 | 4 | 0 / 0 | 1 / 0 |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 0 / 14 | 0 | 0 / 0 | 0 / 0 |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 0 / 92 | 0 | 0 / 0 | 0 / 0 |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 0 / 1 | 0 | 0 / 0 | 0 / 0 |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 0 / 1 | 0 | 0 / 0 | 0 / 0 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 0 / 156 | 0 | 0 / 0 | 0 / 0 |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 2 / 192 | 4 | 0 / 0 | 0 / 0 |
| cpsc-5123-portable-generator-hazards.pdf | 0 / 1 | 0 | 0 / 0 | 0 / 0 |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 0 / 2 | 0 | 0 / 0 | 0 / 0 |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | 0 / 1 | 0 | 0 / 0 | 0 / 0 |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 0 / 24 | 0 | 0 / 0 | 0 / 0 |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 0 / 15 | 0 | 0 / 0 | 0 / 0 |
| FDA-Potassium-Iodide-QA-2002.pdf | 0 / 9 | 0 | 0 / 0 | 0 / 0 |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 1 / 105 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 0 / 24 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 1 / 19 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 0 / 20 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 1 / 13 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 0 / 41 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 0 / 9 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 0 / 20 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 1 / 29 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 0 / 33 | 0 | 0 / 0 | 0 / 0 |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 1 / 29 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 1 / 41 | 2 | 0 / 0 | 0 / 0 |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 0 / 26 | 0 | 0 / 0 | 0 / 0 |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 2 / 252 | 4 | 0 / 0 | 0 / 0 |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 0 / 188 | 0 | 0 / 0 | 0 / 0 |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 0 / 275 | 0 | 0 / 0 | 0 / 0 |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 0 / 3 | 0 | 0 / 0 | 0 / 0 |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | 0 / 2 | 0 | 0 / 0 | 0 / 0 |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 0 / 172 | 0 | 0 / 0 | 0 / 0 |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | 0 / 8 | 0 | 0 / 0 | 0 / 0 |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 0 / 1 | 0 | 0 / 0 | 0 / 0 |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | 0 / 2 | 0 | 0 / 0 | 0 / 0 |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | 0 / 2 | 0 | 0 / 0 | 0 / 0 |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 0 / 14 | 0 | 0 / 0 | 0 / 0 |
| USGS-Topographic-Map-Symbols.pdf | 0 / 4 | 0 | 0 / 0 | 0 / 0 |
| USGS-US-Topo-Map-Symbols.pdf | 0 / 4 | 0 | 0 / 0 | 0 / 0 |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 4 / 28 | 9 | 0 / 0 | 0 / 0 |
