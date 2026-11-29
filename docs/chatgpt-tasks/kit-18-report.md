# kit-18 — Offline language PDFs

Staged three searchable PDFs in `tools/kit/incoming/2026-11-28/kit-18/reference/`, totaling **3,133,512 bytes**. The Spanish publication is DLIFLC’s public sample and test-format guide. The French and Romanian PDFs are Peace Corps beginner courses. The exact DLI Spanish Language Survival Kit downloads require CAC access. The Peace Corps Spanish beginner scans I could retrieve lack a selectable text layer.

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| reference/DLIFLC-Spanish-DLPT5-CA-FamGuide.pdf | 2,324,128 | bd231c76e1d11555a7d1fc2a1ffc77bb0645f0d4cdd7f05704b9b35ac8697f67 |
| reference/Peace-Corps-Cameroon-French-Pre-Departure.pdf | 636,918 | c55c7f52aeac201a5a89d71d552d065b2121b934b06773167631d7b2aa34a5fd |
| reference/Peace-Corps-Romania-Survival-Romanian-2006.pdf | 172,466 | e9176545d1a3baf00c5305d83019e670f07fd1b021ecb91c1851391fd7eae093 |

## Staged sources, edition and reuse

| Work | Publisher and edition | Verification and reuse |
| --- | --- | --- |
| *Spanish DLPT5-CA Familiarization Guide* | Defense Language Institute Foreign Language Center. Cover undated. Official filename and PDF creation metadata both identify 20 December 2023. Publisher uploaded it under April 2024. | 39 of 39 pages have selectable text. This is the separately published familiarization guide with sample passages. The security notice on PDF p. 6 applies to the actual DLPT-CA test and its content. No document-level grant appeared. [Official public guide](https://www.dliflc.edu/wp-content/uploads/2024/04/Spanish_DLPT5-CA-FamGuideMC_RC-and-LC_12202023-1.pdf) |
| *French Language Pre-Departure Online Training Program* | Peace Corps Cameroon. No date on the title page. The PDF dates to 30 May 2007 in its original file metadata. | 33 of 33 pages have selectable text. The civilian material covers introductory conversations and everyday needs in Cameroon. The PDF has no separate in-work reuse notice. [Official course PDF](https://files.peacecorps.gov/multimedia/audio/languagelessons/cameroon/CM_French_Language_Lessons.pdf) |
| *Survival Romanian Language Lessons — Pre-Departure On-Line Training* | Peace Corps Romania. December 2006 is printed on the pages. | 13 of 13 pages have selectable text. Ten beginner lessons cover greetings, numbers, shopping, eating, directions and everyday expressions. The PDF has no separate in-work reuse notice. [Official course PDF](https://files.peacecorps.gov/multimedia/audio/languagelessons/romania/RO_Romanian_Language_Lessons.pdf) |

DLIFLC’s website reuse notice reads “Information presented on this site is considered public information and may be distributed or copied unless otherwise specified.” The guide is linked in the official public testing-resource index. [DLIFLC site policy](https://www.dliflc.edu/privacy/) · [DLIFLC guides index](https://www.dliflc.edu/resources/dlpt-guides/)

The Peace Corps publisher notice reads “Unless otherwise indicated, information on the Peace Corps website is in the public domain and may be copied and distributed without permission.” Its separate policy protects the Peace Corps seal and logo. The staged originals are attributed to the publishing country programs. [Peace Corps copyright and citation policy](https://www.peacecorps.gov/about-the-agency/policies-and-publications/information-management/)

## Deferred or held

| Requested source | Disposition |
| --- | --- |
| DLIFLC Spanish Language Survival Kits | **Access gated.** The official catalog lists separate Basic and Medical guides for Colombia, Mexico and Venezuela. DLIFLC says “CAC authentication is required to access the modules.” The Colombian Basic viewer’s contents mix civilian and operational material. I verified civilian clinical headings in the Colombian Medical viewer at the catalogue level. Downloadable PDF editions and individual release statements remain unverified. [DLIFLC download policy](https://fieldsupport.dliflc.edu/) · [Public catalogue](https://fieldsupport.dliflc.edu/productList.aspx?v=lsk) |
| Peace Corps Uruguay, *Español I: Manual (para Peace Corps Volunteers)*, Centro de Capacitación, Montevideo, 1993 | The 146-page ERIC PDF has zero selectable pages. Visual review confirmed the cover and title. The ERIC wrapper reads “Reproductions supplied by EDRS are the best that can be made from the original document.” It also has the standard reproduction-quality stamp. The image-only PDF was held for the text-search kit. [ERIC PDF](https://files.eric.ed.gov/fulltext/ED402766.pdf) |
| Peace Corps Chile, *Spanish Language Workbook (In Development)*, February 1995 and Patricia Polanco’s *Manual de español para profesores del Cuerpo de Paz – Chile*, 2nd ed., 1995 | Zero selectable pages in the 105- and 117-page ERIC copies respectively. Visual checks confirmed both editions. The title leaves say “BEST COPY AVAILABLE”; no work-specific reuse statement was visible in the inspected front matter. [Workbook](https://files.eric.ed.gov/fulltext/ED402753.pdf) · [Teacher’s manual](https://files.eric.ed.gov/fulltext/ED402742.pdf) |
| *Spanish for Peace Corps Volunteers in Specialized Technical Jobs*, Joseph P. Wilkens, George Washington University, preliminary text, 1966 | Searchable, with substantial OCR corruption. Its cover says “PERMISSION TO REPRODUCE THIS MATERIAL HAS BEEN GRANTED BY” Peace Corps “TO THE EDUCATIONAL RESOURCES INFORMATION CENTER (ERIC).” The acknowledgments name a university contract. The notice supplies a grant to ERIC and I found no general redistribution grant for this edition. [ERIC PDF](https://files.eric.ed.gov/fulltext/ED230017.pdf) |
| Peace Corps Paraguay *Spanish I and Work Book*, 1995 | The archive credits CHP International, Inc. as author and Peace Corps Paraguay as sponsor. Separate copying terms were not verified. [ERIC PDF](https://files.eric.ed.gov/fulltext/ED402784.pdf) |
| Peace Corps *Volunteer On–going Language Learning Manual*, M0064, December 2000 | The manual is a general learning guide and PDF p. 78 acknowledges “Copyright 1989 by Terry L. Marshall. Reprinted by permission”. The full copy was held. [Agency PDF](https://files.peacecorps.gov/multimedia/pdf/library/M0064_ongoinglanguage.pdf) |
| Foreign Service Institute *Spanish Basic Course: Units 1–15* | The accessible ERIC artifact has only ten sample pages and substantial OCR corruption. It was held. [ERIC PDF](https://files.eric.ed.gov/fulltext/ED056583.pdf) |

## Verification

- **Tested — run.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-18/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-18` verified all three files. `python -I -B tools/kit/test_kit.py -v` passed all seven tests.
- **Tested — correctness.** `pypdf` found selectable text on 85 of 85 staged PDF pages and found no embedded attachments or sound, movie or rich-media annotations. The image-only Spanish covers and ERIC catalogue pages were rendered separately for provenance. No audio files were acquired.
- **Not tested — compile or device.** No compile applies to this batch. Phone indexing and full diacritic fidelity were not tested. The exact Spanish beginner-course coverage remains open.
