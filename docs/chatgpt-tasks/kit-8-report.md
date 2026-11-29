# Kit-8 firearm safety and hunter-education law

Staged two government PDFs totaling 2,606,535 bytes in `tools/kit/incoming/2026-11-28/kit-8/`. They cover secure storage and Idaho education and mentoring requirements. The provenance entries use the `firearms` flag for the later pack handoff.

| Work | Publisher, edition and text-layer result | Reuse |
| --- | --- | --- |
| *Safe Storage of Firearms* | U.S. Department of Justice, January 2024 edition. The published filename and PDF creation date identify January 2024. All 13 numbered content pages have selectable text. The cover title is artwork and only its folio is selectable. pypdf also drops characters in some fi ligatures. The text-layer check records this defect for Lane C's mobile extraction audit. | No separate reuse statement in the work. DOJ policy reads “Unless otherwise indicated, information on Department of Justice websites is in the public domain and may be copied and distributed without permission.” [DOJ PDF](https://www.justice.gov/media/1337981/dl) [DOJ policy](https://www.justice.gov/legalpolicies) |
| IDAPA 13.01.02, *Rules Governing Mandatory Education, Mentored Hunting, and Shooting Ranges* | Idaho Department of Fish and Game, published by the Idaho Office of the Administrative Rules Coordinator. The current PDF contains effective dates 30 March 2023 and 1 July 2025. All four pages have selectable text. | No separate licence notice. The government-edicts doctrine covers the printed state regulation. [Current Idaho PDF](https://files.dfm.idaho.gov/dfm-admin-website/rules/current/13/130102.pdf) [U.S. Copyright Office Compendium, § 313.6(C)(2)](https://www.copyright.gov/comp3/docs/compendium.pdf) |

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| DOJ-Safe-Storage-of-Firearms-2024.pdf | 2,338,776 | 8f02233966a1723a6d53ff1cbe990f4b42506902d03d2156190de71c545e2374 |
| Idaho-IDAPA-13.01.02-Hunter-Education-and-Mentoring.pdf | 267,759 | b0208e2c12a0d728393e1ead5e7fe4e701af3a25d3261c180a4b67a79af83f84 |

## Deferred and held sources

| Work | Disposition |
| --- | --- |
| Army TC 3-22.9 and TC 3-23.35 | Agent declined. The rifle, carbine and pistol training references contain operational weapons instruction. |
| ATF P 5300.4, September 2014 revision, and Notice of Corrections | Deferred for browser copy in kit-5 after HTTP 403. The publisher's corrections route now serves the complete 237-page volume. The notice heading says 7 March 2015 and its body gives a conflicting date. No standalone correction file was confirmed. The archived volume includes excluded categories and is held as a whole. |
| ATF P 5300.22, July 2024 | Deferred for browser copy. HTTP 403 from the official download. GovInfo served an earlier December 2021 issue, 1,494,719 bytes, SHA-256 `5ea34415a489acde664cb37a6f6bb4e96b35dd30e49dfac6c96572a99619a794` and text on 2/2 pages. The older brochure was held because the revised issue is available from the publisher and the earlier edition includes dated transfer references. [2024 publisher PDF](https://www.atf.gov/media/25331/download) [2021 GovInfo record](https://www.govinfo.gov/app/details/GOVPUB-J38-PURL-gpo173409) |
| State hunter-education manual | Whole training-manual scope was held. The state regulation is a permitted source for education and mentoring requirements. The Legislature's separate current statute covers certification. [Idaho Code § 36-411](https://legislature.idaho.gov/statutesrules/idstat/Title36/T36CH4/SECT36-411/) |

## Verification

- **Tested on PC.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-8/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-8` checked the exact two staged PDFs.
- **Tested on PC.** `python -I -B tools/kit/test_kit.py -v` passed all seven tests. The manifest append preserves the earlier entries. pypdf checked the editions, rights text and selectable content. Visual layout, app launch, pack import and device retrieval remain untested.
