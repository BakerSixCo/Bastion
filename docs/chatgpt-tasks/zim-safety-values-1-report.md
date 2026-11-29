# Life-safety values in the installed ZIMs

The offline audit confirmed an obsolete adult CPR protocol in a FAS Corpsman PDF and a heat-stroke temperature conversion error in the CDC Yellow Book. It also found a frostbite bath range that permits warmer water than the newest Army kit reference. The findings concern the quoted source passages. App retrieval and device behavior were untested.

## Verified findings, highest consequence first

**1. Adult CPR in the Navy Hospital Corpsman handbook.** `irp.fas.org_en_military-medicine_2026-10.zim`, `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, PDF p. 20, printed p. 4-20, August 2000. The single-rescuer section prints `compressions to ventilations is 15 to 2, and it is`. Its rate continues on the next two extracted lines.

```text
performed at a rate of 80 to 100 compressions per
minute.
```

The two-rescuer section prints `the compression-ventilation ratio is 5 to 1, with a pause`. The next section separately introduces pediatric CPR.

`Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf`, PDF p. 95, gives the adult rate and the matching single-rescuer ratio.

```text
Perform compressions at a rate of 100 to 120 compressions per minute.
```

```text
If you are performing CPR alone, do cycles of 30 chest
compressions to two rescue breaths (mouth-to-mouth or mouth-to-mask).
```

The p. 95 two-rescuer text gives the option `the ratio can be 30:2 or continuous chest compressions with ventilation being delivered by the other`. Both older ratios differ. The compression-rate bands meet at 100 per minute. Fetched origin's `android/app/src/main/assets/library/exclude.json:39` targets the separate `ships.pdf` path. Inspection of `BundleExclusions.kt:12` and `LibraryStore.kt:286` and `:337` traced the rule to bundle PDF import and rescan. This Corpsman path falls outside that rule.

Two related passages need separate handling. Corpsman Part 2 PDF p. 21 prints `a 5-to-1 ratio.` for infants and children. A same-scope newer local kit peer was unresolved. Part 3, `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, PDF p. 213, has `15 to 2` as a quiz option. An answer key was unverified.

**2. Heat-stroke temperature conversion.** `wwwnc.cdc.gov_en_all_2024-11.zim`, `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/extremes-of-temperature`, decoded offset 8025. The field-recognition paragraph includes marked alteration of mental status and prints `≥104°F (≥41°C)`. 104°F converts exactly to 40°C. The newest peer, Army ATP 4-02.11 (2026), PDF p. 189, prints `typically above 104°Fahrenheit or 40°Celsius`. The conversion error is in one display unit of the same archived temperature statement. The comparison retains the field setting and the accompanying signs.

**3. Frostbite water-bath range.** The same CDC article prints `rapid rewarming in water heated to 104°F–108°F (40°C–42°C)` for a frozen digit or limb and advises protecting rewarmed skin from refreezing. `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`, PDF p. 51, gives `98-104 °F (37-40 °C)` for a field water bath after deciding to rewarm, and repeats the Fahrenheit range for hospital water-bath rewarming. The bands share the 104°F endpoint. The CDC upper endpoint is 2°C higher. Army p. 50 gives the narrower `98.6-102.2 °F (37-39 °C)` under a separate time-to-care condition. WikiMed `Frostbite` overlaps the Army band.

**4. Retired adult CPR checklist in the already excluded archive path.** `irp.fas.org_en_military-medicine_2026-10.zim`, `irp.fas.org/doddir/milmed/ships.pdf`, HHS *The Ship’s Medicine Chest* (2003), PDF pp. 264–265. The exercise on p. 264 specifies an adult manikin. Page 265 contains `15 chest compressions followed by 2 ventilations` and `cycles (one minute) of 15:2`. The matched newer adult peer is Army ATP 4-02.11 (2026), PDF p. 95, quoted above. The local archive still contains these bytes. The fetched exact-path rule covers this archive PDF's bundle import and rescan.

**5. Water-boiling altitude cutoff drift.** `wikipedia_en_medicine_nopic_2026-10.zim`, `Boil-water_advisory`, says `At altitudes above 2,000 metres (6,600 ft), boiling should be extended to 3 minutes`. The newest explicit, internally consistent domestic emergency cutoff found was `CDC-Make-Water-Safe-During-an-Emergency-2024.pdf`, PDF p. 1, with `At elevations above 6,500 feet,` and `boil for 3 minutes.` The displayed thresholds differ by 100 ft and 2,000 m is approximately 6,562 ft. Treat this as a cutoff and rounding difference. The CDC Yellow Book's `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection` discusses travel preparation in a separate setting.

## Automated candidates and direct coverage

The query plan covers 42 selector quantities using three phrases per quantity. Each phrase contributes up to eight full-text hits per archive. Title lookup runs across the same phrase set. Article locators are deduplicated by archive and path. For each eligible reading, the automated comparison requires the same encoded conditions and unit and checks the latest dated kit peers. Kit inventory was 145 files including gated and historic sources. The quantity comparator found readings for 22 selectors in HTML, with 18 comparison-eligible HTML readings.

| Installed archive | Tier | Candidate HTML articles read | HTML readings |
|---|---|---:|---:|
| `wikipedia_en_medicine_nopic_2026-10.zim` | Reference | 414 | 150 |
| `wwwnc.cdc.gov_en_all_2024-11.zim` | Official | 99 | 7 |
| `nhs.uk_en_medicines_2026-09b.zim` | Official | 53 | 0 |
| `irp.fas.org_en_military-medicine_2026-10.zim` | Official | 0 | 0 |

The direct FAS PDF supplement scanned 830 text-bearing pages and produced 37 readings across the Ships and two Corpsman PDFs. The three 1982 *US Army Special Forces Medical Handbook* parts under `irp.fas.org/doddir/milmed/sfhandbook-pt1.pdf`, `sfhandbook-pt2.pdf` and `sfhandbook-pt3.pdf` yielded zero text-bearing pages across 407 pages. The archive index records this edition as March 1982. The separate 2001 kit handbook's dosing defect has no confirmed archive counterpart. Image-only pages and additional PDFs outside the six selected paths remain unaudited by this run.

Eight automated flags were reviewed. The two CPR ratio flags were confirmed. The other six were rejected.

| Candidate locator | Why excluded from confirmed findings |
|---|---|
| WikiMed `1992–1993_Jack_in_the_Box_E._coli_outbreak` | The food-temperature selector associated a hamburger passage with a poultry peer. |
| WikiMed `Snakebite` | `while once recommended` occurs in a sentence that calls the historical practices harmful or of no use. |
| WikiMed `Vaccine_storage`, two readings | Cold-box and vaccine storage readings were compared with household food refrigeration. |
| CDC `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/zoonotic-exposures-bites-stings-scratches-and-other-hazards` | The tourniquet clause is governed by `should not`. |
| FAS `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, PDF p. 215 | The timed-release line is a multiple-choice distractor. |

Four NHS Medicines articles were also directly inspected at `www.nhs.uk/medicines/paracetamol-for-adults/`, `paracetamol-for-children/`, `ibuprofen-for-adults/` and `ibuprofen-for-children/`. No dangerous matched contradiction was confirmed in those four. Adult oral paracetamol's daily cap agrees with the corresponding passages of `WHO-ICRC-Basic-Emergency-Care-2018.pdf`, PDF p. 236, and JTS Prolonged Casualty Care (2021), PDF p. 33. Dose spacing differs across the settings. The pediatric material includes formulation, age and weight qualifiers the broad local comparator could not resolve. WikiMed `Cardiopulmonary_resuscitation` uses the historical-looking ratio under pediatric two-rescuer conditions, separate from the adult findings.

## Reproduction and validation

Run from the Lane D worktree in PowerShell.

```powershell
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$python = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
& $python -B tools/safety-audit/zim_values.py $kit
$env:BASTION_AUDIT_KIT = $kit
& $python -IB -m unittest discover -s tools/safety-audit -v
```

- **Compile and run tested.** The offline Python CLI exited 0 reading all four installed ZIMs. It used the local retrieval mirror's HTML decoder and PDFium for identified attachments. It writes its audit to standard output.
- **Correctness tested.** The scanner checks retained quotes against original decoded offsets. Direct readings independently checked the priority evidence and newer peers. The unit suite verifies the quantity query coverage, path deduplication, dated comparisons, and exact quote/page locators. All 34 tests passed against the installed kit, including the adult CPR and charcoal corpus recall gates.
- **Untested.** App retrieval, phone behavior and text inside scanned images. The search cap and selector recall limit coverage. Automated candidates need scope review.

Changed files are `tools/safety-audit/zim_values.py`, `tools/safety-audit/zim_quantity_queries.py`, `tools/safety-audit/test_zim_values.py` and this report.
