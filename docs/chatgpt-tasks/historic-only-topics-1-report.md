# Historic-only kit topic coverage

**Tested on Windows with Python 3.12.** 10 narrow field topics had only historic or pre-2010 substantive coverage in the checked kit documents. The 42-quantity sweep read 145 documents. Forty selectors extracted a dated, non-historic reading directly. Source-page review found newer textual coverage for the other two, potassium iodide age dosing and snakebite ice. The verified gaps concern narrower conditions or procedures.

This evidence is scoped to the local kit’s PDF, Markdown and text documents, including the owner-gated ones. The phone can also search ZIM archives and user imports. Those sources and on-device retrieval were outside this run. A match in the text indicates a source is present. An absence in the text is bounded by terminology, searchable layers and extract layout.

## Historic-only topics verified in the kit

| Topic | Historic evidence | Why the reference may need replacement | Current government source type |
|---|---|---|---|
| Ipecac specifically after poison ingestion | Q1 | The gated 2001 SOF handbook discusses the emetic as a field response. HHS mentions it in supplies. Newer sources address poison ingestion and substance-specific care without an equivalent ipecac regimen. The dated field protocol needs verification for the named product and exposure. | Federal poisoning first-aid guidance with a drug-specific position on ipecac and poison-center triage. |
| Months of room-temperature storage for home-cured smoked lamb | Q2 | The 1967 USDA bulletin explicitly discusses ordinary-temperature storage of its own smoked lamb cuts. The process and packaging have no like-for-like newer kit source. Current smoker and jerky advice covers different products or handling. | USDA FSIS or state agriculture guidance on small-scale lamb curing, validated shelf stability, packaging and storage. |
| Field transport after tooth avulsion | Q3 | The gated 2001 SOF handbook and HHS 2003 p. 122 discuss transport media. Search variants for avulsion, knocked-out tooth, replanting and storage found no newer substantive passage. Dentition, delay and storage medium affect whether an older general instruction transfers. | Current federal or DoD dental-trauma guidance for avulsion, immediate field assessment and delayed transport. |
| Diving ear barotrauma and return-to-dive restriction | Q4 | The gated 2001 SOF handbook is the only dive-specific field management passage located. HHS 2003 p. 313 mentions ear trauma. Newer kit matches concern blast or ventilator barotrauma. The older return criterion warrants specialty review because ear level and suspected decompression injury differ. | Current U.S. Navy or federal occupational-diving medical guidance on differential diagnosis, evacuation and return-to-dive decisions. |
| Internal chilling of fresh beef carcasses after slaughter | Q5 | The 1973 USDA bulletin attributes an interior cooling threshold and deadline to packer experience with bone sour. Newer sources contain consumer refrigeration temperatures, a chilling step for canning, and a rabbit-specific process. The old observation needs a modern carcass-specific cold-chain authority. | USDA FSIS or state meat-inspection guidance with validated post-slaughter carcass cooling and measurement for small operations. |
| Farm dressing and cut breakdown of beef, lamb/mutton and pork | Q6–Q8 | The 1967, 1973 and 1981 USDA manuals provide species-specific dressing, chilling and cut breakdown. Newer kit content covers home-canning preparation, wild-game or rabbit dressing, poultry, and retail cooking. A modern equivalent for these three domestic species was unconfirmed. Sanitation, inspection and chilling practices need current field context. | USDA or state agriculture livestock-harvest material on hygienic dressing, species-specific cuts, cooling and inspected alternatives. |
| Species- and product-specific drying endpoints before storage | Q9 | The 1984 Peace Corps handout gives grain, legume, vegetable and fruit moisture values and texture cues, including a dried-fruit endpoint. The undated NCHFP overview has generic drying material. Seed-viability moisture and texture of a different product do not establish food-storage endpoints. Product, measurement method, packaging and storage conditions matter. | USDA or state agriculture food-preservation guidance with product-specific drying endpoints, water activity and storage conditions. |
| On-farm cream pasteurization for butter | Q16 | The 1924 USDA bulletin gives a time-temperature process followed by cooling and churning. Other kit dairy evidence discusses using pasteurized products. It supplies no like-for-like on-farm processing procedure. The process needs review for current dairy sanitation, thermal verification and storage. | State dairy regulator or federal dairy extension guidance on validated cream processing, sanitation and storage. |
| Post-drying treatment for insect eggs in stored grains and legumes | Q17 | The 1984 Peace Corps handout assigns a separate post-drying treatment for stored-food pests. Newer generic produce drying does not cover this product-and-pest combination. Treatment suitability depends on commodity, moisture, infestation and intended storage. | USDA or state grain-storage and pest-management guidance for small lots of dried grains and legumes. |
| Routine private household well testing | Q10 | The 2002 EPA booklet gives an annual test and example analytes. The later kit has post-flood advice and military water-supply surveillance. It lacks a comparable routine private-well testing schedule located in the searchable documents. Local contaminants, sampling instructions and interpretation require current context. | EPA/CDC private-well testing guidance with local public-health and certified-laboratory pathways. |

## Resolved candidate exclusions

| Prior candidate | Evidence of other coverage or condition differences |
|---|---|
| Snakebite ice | Modern Army TCCC 2026 covers the same general action, Q11. |
| Age-specific potassium iodide | Army Nuclear/Radiological Casualties 2014 provides a textual table, Q18. AFRRI 2022 PDF p. 39 has a newer image table, previously verified visually. The broad selector did not bind those rows automatically. |
| Latrine distance from billeting | Army Unit Field Sanitation, through C2 2025, PDF p. 80 covers the same siting condition, Q12. |
| Field-latrine cleaning interval | Army Unit Field Sanitation p. 112 covers daily cleaning, Q13. |
| Fresh pork cooking | USDA FSIS 2026 explicitly covers whole cuts and separately addresses ground pork, Q15. The old text grouped fresh pork with other smoked products. |
| Butchering as a whole | USDA 2015 covers immediate chilling for home canning, Q14. The Peace Corps 2014 rabbit manual p. 64 gives species-specific chilling and its 2015 poultry manual adds newer species coverage. The retained gap is specific to beef, lamb and pork methods. |
| Radiological shelter duration | Newer FEMA 2022 and 2023 cover sheltering. The older ORNL comparison had interleaved columns and scenario qualifiers. Exact alignment remained unresolved in the historical audit. |
| The broader first-aid and poisoning topics | Newer Army or WHO/JTS sources cover coral injuries, suspected heart attack, pressure-point bleeding control, and poisoning in broader or different conditions. The retained medical entries are specific to avulsion, dive-related ear barotrauma, and ipecac. |

## Verification

The scan used the inherited 42 quantity selectors and the corpus loader on the local kit. It revisited the prior no-newer matches with targeted synonyms and adjacent product or clinical scopes. The independent reviewer sweeps and source checks found newer evidence for several machine misses. The findings use exact historical excerpts with source, edition and page or text line. Every quoted span was rechecked at its original source offset. The smoked-lamb excerpt was read from the original PDF with local pypdf because the preferred cache interleaves columns. No replacement sources were downloaded.

Python scanning and source validation were tested. Android build, launch, live retrieval and complete recall across unreadable or image-only pages were not tested. Reproduce the broad sweep with the inherited audit CLI and the local kit path. The prior comparison contexts and unresolved items are in [the historical audit](historic-content-1-report.md).

## Verbatim source evidence

**Q1. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 411 · 2001 · owner-gated · PdfBox cache · offset 253

```text
Syrup of ipecac - effective in some cases
```

**Q2. USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf** · PDF p. 17 · 1967 · historic · direct pypdf · offset 1937

```text
If smoked
lamb cuts are to be stored at ordinary
room temperatures for several months,
they should be cooled and wrapped in
paper and muslin.
```

**Q3. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 283 · 2001 · owner-gated · PdfBox cache · offset 1452

```text
If tooth has been saved, transport avulsed tooth in any clean liquid medium (saline, milk, and saliva).
```

**Q4. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 447 · 2001 · owner-gated · PdfBox cache · offset 523

```text
Middle ear barotrauma: Remove from dive status until asymptomatic.
```

**Q5. USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf** · PDF p. 19 · 1973 · historic · PdfBox cache · offset 344

```text
Packers have practically solved the

problem of bone sours by chilling the

fresh, warm carcass to an internal tem-

perature of less than 40° F. within 24

hours.
```

**Q6. USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf** · PDF p. 21 · 1973 · historic · direct pypdf · offset 979

```text
There is no one best method for cut-
ting a beef carcass.
```

**Q7. USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf** · PDF p. 12 · 1967 · historic · PdfBox cache · offset 931

```text
Cutting the Carcass
```

**Q8. USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt** · line 752 · 1981 · historic · original text · offset 33694

```text
The carcass can be cut into retail
cuts after it has been chilled for 24 to 48 hours.
```

**Q9. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · historic · PdfBox cache · offset 897

```text
Grains (such as maize, rice, etc.): Fresh food moisture content: 25-35%. Dried food moisture content: 12-
15%. Food, when dry, will appear brittle, glassy, semi-transparent. Will crack when hit with a hard object. 
When shaken in a jar with dry salt, will not cause the salt to clump. 
 
Legumes (such as beans, peas, etc.): Fresh food moisture content: 30-40%. Dried food moisture 
content: 18%. When dry, is hard, brittle, cracks clean when broken, rattles when stirred or shaken. 
Slightly smaller than fresh. 
 
Vegetables (such as yams, cabbage, etc.): Fresh food moisture content: 70-85%. Dried food moisture 
content: 18%. Dry food is tough to brittle while retaining natural color. Root vegetables are leathery when 
dry. 
 
Fruits (such as bananas, papaya, etc.): Fresh fruit moisture content: 70-85%. Dry fruit moisture content: 
10-14%. Dried fruit is leathery, pliable, tough, slightly darkened. Will fall apart after squeezing together.
```

**Q10. EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf** · PDF p. 11 · 2002-01 · PdfBox cache · offset 1072

```text
Have the well tested once a year for coliform bacteria, nitrates, and other
contaminants
```

**Q11. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 179 · 2026-03-23 · PdfBox cache · offset 2453

```text
Do not apply ice

or use a TQ, as they are not effective and can cause additional harm.
```

**Q12. Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf** · PDF p. 80 · 2025 · PdfBox cache · offset 2651

```text
Built at least 100 feet from border of the unit billeting areas but within a reasonable distance for

easy access for troops.
```

**Q13. Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf** · PDF p. 112 · 2025 · PdfBox cache · offset 2147

```text
Latrines should be

policed and cleaned daily.
```

**Q14. USDA-Complete-Guide-to-Home-Canning-2015.pdf** · PDF p. 22 · 2015 · PdfBox cache · offset 779

```text
Fresh home-slaughtered red meats and poultry should be chilled and canned without delay.
```

**Q15. USDA-FSIS-Meat-Food-Safety-2026.md** · line 27 · 2026 · original text · offset 1545

```text
Beef, Pork, Veal and Lamb Steaks, Chops and Roasts
145 degrees F (62.8 degrees C) and allow to rest for at least 3 minutes
```

**Q16. USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf** · PDF p. 19 · 1924 · historic · PdfBox cache · offset 1192

```text
The cream should be 
stirred occasionally while being heated, and should be brought to a 
temperature of from 145° to 150° F., and held at that temperature 
for 25 or 30 minutes. It should then be cooled as quickly as pos- 
sible to 50° F., or lower, and held at that temperature for at least 
three hours before being churned
```

**Q17. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 120 · 1984-09 · historic · PdfBox cache · offset 1746

```text
necessary to pasteurize grains and some legumes and vegetables to kill insect eggs.
```

**Q18. Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf** · PDF p. 76 · 2014 · PdfBox cache · offset 2091

```text
Children and adolescents 3 to 18 years of age with thyroid exposure ≥ 0.05 Gy (5 rad) 65 mg per day 

Infants 1 month to 3 years of age with thyroid exposure ≥ 0.05 Gy (5 rad) 32 mg per day 

Neonates from birth to 1 month with thyroid exposure ≥ 0.05 Gy (5 rad) 16 mg per day
```
