# PAIR proximity risks from cross-column PDF extraction

`pair-splice-risk-1` is an offline comparison of the current shared PdfBox cache, the stream-order comparison cache, and Xpdf text layout. The six examples below show a number crossing the page's subject boundary and falling inside the current two-line window. They are extraction evidence.

## Ranked source evidence

The line indices are one-based within the physical PDF page and include blank lines. The positional column quotes use the current host cache. The separated quotes show the distinct source fragments, corroborated with Xpdf layout. The ranges in this table are quoted source fragments.

| Rank and physical PDF page | Source column assignments | Current positional excerpt | Stream-order check |
| --- | --- | --- | --- |
| 1. Wrong medication association, JTS Airway Management in Trauma p28 | Xpdf L56 left has `Etomidate (Second Line): 0.3 mg/kg IV/IO`. Xpdf L59 right has `Succinylcholine` in the pediatric blockade column. | L53 `Etomidate (Second Line): 0.3 mg/kg IV/IO 4. Neuromuscular blockade -`. L55 `Unstable patients require reduced dosage of` is followed by `Succinylcholine` from the other column. | Current value `0.3` and subject prefix `succinylcholin` are 2 lines apart. Stream L88 and L91 are 3 apart. The other occurrence of the value is at L50, with a larger separation. |
| 2. Wrong medication association, JTS Traumatic Brain Injury p20 | Xpdf L61 far-right has `Mannitol`. Xpdf L63 adjacent left has `Hydromorphone 0.5–2mg IV/IO`. | L61 puts `Mannitol` on the line immediately above L62 containing `Hydromorphone 0.5–2mg IV/IO`. The same neighborhood contains several additional bare `2` values. | The drug-value fragment is at stream L137 and mannitol at L146. The nearest occurrence of bare value `2` is 7 lines from the subject, compared with 0 for the closest scalar in positional text. |
| 3. Wrong food-processing conditions, USDA historic beef processing p32 | Xpdf L36 left `Corned beef is generally made from`. Right L36–38 begins `regular manner at a temperature of 130°` and continues `to 140° F. for 70 to 80 hours or until` in the dried-beef section. | L64 `Corned beef is generally made from to 140° F. for 70 to 80 hours or until`. | Stream L139 holds the right-column values, at least 14 lines from the `corned` and `beef` prefixes together. Current distance is 0. |
| 4. Wrong protective duration, FEMA Are You Ready p13 | Xpdf L38–42 left covers landslide avoidance. Right is a separate detonation shelter block containing `Stay inside for 24 hours`. | Landslide subject at L47, followed by L48 `close to cliffs, or near drainage ways or • Stay inside for 24 hours unless local`. | Current distance for `landslid` and `24` is 1. Stream L105 has the duration and the nearest `landslid` prefix is L89, 16 lines away. |
| 5. Wrong temperature context, FEMA Are You Ready p15 | Xpdf L17–24 left is perishable food. Right L18–21 is lightning protection. | L22 `temperatures 40 degrees or higher for two lightning rods, or a lightning protection`. | The value is at stream L24 and the rods phrase at L79. The current subject prefixes `lightning` and `rod` share the value line. |
| 6. Wrong duration context, FEMA Are You Ready p14 | Xpdf L37–39 left is handwashing. Right L41–43 is outage lighting. | L49 `Wash your hands often with soap and • During a power outage, only use flashlights`; L50 `water for at least 20 seconds, especially for lighting. Avoid using candles, as they`. | The handwashing value is at stream L46, at least 51 lines from `flashlight`. Current distance is 1. |

Ranks prioritize a drug, then a food-processing or protective instruction, followed by cases with a more conspicuous mismatch between the subject and unit. They express review priority.

## What the code and replay show

- Code-reviewed `android/app/src/main/java/com/bastion/terminal/ai/CheckedAnswer.kt:60–74,168–192,212–216`. The PAIR loop collects scalar values from each line and admits them if all subject prefixes are present in the combined passage label and ±2-line window. It can also use the restated question. Numeric comparison canonicalizes digit groupings and decimals and compares the values without binding a unit, medication, table cell, or column.
- Tested the page-level proximity predicate in Python with the same decimal normalization, a neutral label, explicit subject prefixes, and no restatement. For all six examples the target value is present in both page extracts. The proximity predicate admits it with positional sorting and misses it with stream order. The source layout confirms separate columns.
- App compilation, launch, retrieval, passage construction, the restatement path, and the final checked-answer decision are untested. The result demonstrates an evidence-selection failure mode under the stated window conditions.

## Repeatable screen

The screen checks flagged pages from the column audit, uses the Xpdf gutter to attribute both fragments to opposite columns, and requires unique phrase locations in the layout and both extracts. It requires a current distance of at most two lines and a stream distance above two. The fixed subject vocabulary and uniqueness checks trade recall for reviewable rows. The six hand-reviewed cases were found through direct source and cache inspection and illustrate that coverage limit.

Host execution screened 640 flagged pages and yielded two narrow candidates, an Army field-sanitation concentration on p52 and a WHO/ICRC clinical-assessment duration on p232. These automated leads share broad source topics across their columns. The screen by itself cannot assign ownership or establish a clinically incorrect pairing. Three focused tests passed, including a test that rejects a broken fraction's isolated denominator.

```powershell
$kit = 'C:\Users\owner\StudioProjects\Bastion\tools\kit'
$pages = Join-Path $env:TEMP 'bastion-column-order-audit\column-order-pages.tsv'
$layout = Join-Path $env:TEMP Bastion-LaneC-column-layout-1
$stream = Join-Path $env:TEMP bastion-column-order-stream
$out = Join-Path $env:TEMP bastion-pair-splice-candidates.tsv
python -B tools/pdftext/pair_splice.py --kit $kit --page-audit $pages --layout-dir $layout --stream-dir $stream --output $out
python -B -m unittest discover -s tools/pdftext -p test_pair_splice.py -v
```

The app review can assess whether unit and subject checks should require a common source column or verified cell before accepting a value. The actual retrieved passage must be the unit of an on-device regression check.
