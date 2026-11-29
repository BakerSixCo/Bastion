# Kit-13 rainwater and private-well sources

Staged three publisher PDFs totaling 2,157,663 bytes at `tools/kit/incoming/2026-11-28/kit-13/`. They cover sanitary inspection of rainwater collection and storage, inspection and maintenance of a dug well with a hand pump, and private-well recovery after flooding. The existing EPA emergency drinking-water disinfection manifest entry remained the reference for household treatment.

| Work | Publisher, edition and text-layer check | Reuse evidence |
| --- | --- | --- |
| *Sanitary inspection package (drinking-water): rainwater collection and storage* | World Health Organization, 15 February 2024 parent edition, individually catalogued 22 July 2026. The actual publisher PDF spans printed pages 87–103, 17 PDF pages. Selectable text on 15 pages. PDF pages 8 and 12 are blank. | The standalone PDF has no separate printed licence. The numbered section matches the WHO parent compilation, which grants CC BY-NC-SA 3.0 IGO. The original publisher section is staged in `reference/`. The standalone catalogue lists 14 pages, while the linked PDF and printed page span confirm 17. [WHO catalogue](https://www.who.int/publications/m/item/sanitary-inspection-package-%28drinking-water%29--rainwater-collection-and-storage) [WHO PDF](https://cdn.who.int/media/docs/default-source/wash-documents/water-safety-and-quality/water-safety-planning/sanitary-inspection-packages/6.-rainwater-collection-and-storage_web.pdf?download=true&sfvrsn=fcd299a4_6) |
| *Sanitary inspection package (drinking-water): dug well with a hand pump* | World Health Organization, 15 February 2024 parent edition, individually catalogued 7 June 2026. Printed pages 5–18, 14 PDF pages. Selectable text on 13 pages. PDF page 10 is blank. | The standalone PDF has no separate printed licence. The numbered section matches the WHO parent compilation's CC BY-NC-SA 3.0 IGO release. The original publisher section is staged in `reference/`. [WHO catalogue](https://www.who.int/publications/m/item/sanitary-inspection-package-%28drinking-water%29--dug-well-with-a-handpump) [WHO PDF](https://cdn.who.int/media/docs/default-source/wash-documents/water-safety-and-quality/water-safety-planning/sanitary-inspection-packages/1.-dug-well-with-a-hand-pump_web.pdf?download=true&sfvrsn=45bfa382_8) |
| *What to Do After the Flood*, EPA 816-F-05-021 | U.S. Environmental Protection Agency, Office of Water. PDF page 3 reads “AUGUST 2005” and “(UPDATED OCTOBER 2024)”. The copyright and edition decision uses the printed update rather than the original PDF creation timestamp. Selectable text on 3/3 pages. | U.S. government publication. No separate document copyright notice or third-party image credit found. [EPA catalogue](https://www.epa.gov/privatewells/what-do-your-private-well-after-flood) [EPA PDF](https://www.epa.gov/sites/default/files/2015-05/documents/epa816f05021.pdf) [EPA copyright status](https://www.epa.gov/web-policies-and-procedures/epa-disclaimers) |

The WHO parent front matter reads “© World Health Organization 2024” and “Some rights reserved.” The named licence is “Creative Commons Attribution-NonCommercial-ShareAlike 3.0 IGO licence”. The pins preserve the agency's original individual PDF downloads. [WHO parent edition and rights](https://iris.who.int/bitstream/handle/10665/375824/9789240089006-eng.pdf)

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| reference/WHO-Sanitary-Inspection-Rainwater-Collection-and-Storage.pdf | 799,525 | d3608bfa83425c2092cd6c4533e46448810f6eee876fe2115246f12549e89a9f |
| reference/WHO-Sanitary-Inspection-Dug-Well-with-Handpump.pdf | 614,840 | 9cf71ebbe65342ee466d006482d419b8d296d5f8a9da78a39962dc3b22965a0e |
| EPA-816-F-05-021-What-to-Do-After-the-Flood.pdf | 743,298 | ebf9465e7a23d1a546217bcfc33eaf034895b4836bb36965338ac1c05dff3fcc |

## Deferred and held sources

| Work | Disposition |
| --- | --- |
| CDC *Collecting Rainwater and Your Health* | Deferred for browser copy. Kit-4's kit-tool request returned HTTP 403. CDC publishes a September 2024 edition and a November 2026 review date. Current work-specific text attribution remains for the browser copy. [CDC article](https://www.cdc.gov/drinking-water/about/collecting-rainwater-and-your-health-an-overview.html) [CDC reuse policy](https://www.cdc.gov/other/agencymaterials.html) |
| CDC *How to Find Clean Water in an Emergency* | Deferred for browser copy. Kit-4 recorded HTTP 403 for the 25 June 2025 article. Origin already pins the EPA emergency water disinfection article under `epa-emergency-disinfection-of-drinking-water-2026` and two CDC safe-water handouts. [CDC article](https://www.cdc.gov/water-emergency/about/how-to-find-clean-water-in-an-emergency.html) |
| Peace Corps M0009, *Wells Construction: Hand Dug and Hand Drilled* | Government catalogues attribute it to Richard E. Brush and identify the online 2017 issue. Kit-4 recorded HTTP 403. The official indexed work notice reads “This manual may be reproduced and/or translated in part or in full without payment or royalty. Please give standard acknowledgment.” Agent declined the complete manual because it contains an operational explosive-excavation section. The two well references above cover inspection, maintenance and recovery. |
| Practical Action *Hand Dug Wells and Their Construction* | The similar title is a separate commercial book. The Peace Corps notice applies to M0009. |

## Verification

- **Tested on PC.** pypdf checked titles, printed editions, PDF page counts and selectable text. The indicated blank WHO pages had neither page contents nor images. The two WHO editions were compared to the parent printed page spans.
- **Tested on PC.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-13/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-13` checked the three pins, and all seven `tools/kit/test_kit.py` tests passed.
- **Untested.** Visual layout, app import, mobile text extraction and clinical comparison.
