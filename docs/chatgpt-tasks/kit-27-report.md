# kit-27 — Human rabies exposure and post-exposure care

Staged two official references totaling 289,195 bytes in `tools/kit/incoming/2026-11-28/kit-27/`. The U.S. source is the U.S. CDC advisory in Maine's independently issued September 2026 health alert. The companion UKHSA reference covers risk-assessment intake in England. No text was copied from the veterinary source that triggered the audit.

## Staged sources

### Maine Health Alert Network 2026PHADV025 incorporating U.S. CDC guidance

Maine Center for Disease Control and Prevention, September 15, 2026. The five-page original includes Maine's statewide notice on page 1 and the U.S. CDC health advisory *Nationwide Increase in Reported Human Rabies Exposures: Rabies Post-exposure Prophylaxis Administration* on the remaining pages. U.S. CDC covers human risk assessment, prior vaccination and immune-status distinctions, administration errors and post-exposure care. The Maine cover identifies state-specific reporting and consultation details.

There is no separate work-specific licence notice in the PDF. The reproduced U.S. CDC text is a federal public-domain work under 17 U.S.C. § 105. The publisher-issued alert retains the state cover, credits and source links. [Maine advisory PDF](https://www1.maine.gov/dhhs/mecdc/sites/maine.gov.dhhs.mecdc/files/health-professionals/advisories/2026-09-Create%20Health%20Advisories/2026PHADV025RabiesIncrease.pdf) · [CDC material reuse policy](https://www.cdc.gov/other/agencymaterials.html)

### UKHSA rabies post-exposure risk assessment information

UK Health Security Agency, updated November 20, 2026. This attributed extraction preserves the publisher's England scope and clinician exposure-assessment checklist. It does not add an alternate vaccine schedule. The work's own copyright and licence read “© Crown copyright 2026” and “This publication is licensed under the terms of the Open Government Licence v3.0 except where otherwise stated.” The extract preserves the article and source HTML SHA-256. [UKHSA publisher page](https://www.gov.uk/government/publications/rabies-post-exposure-risk-assessment/rabies-post-exposure-risk-assessment-information) · [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| reference/Maine-CDC-Health-Advisory-2026PHADV025-US-CDC-Rabies-PEP.pdf | 285,065 | bb1b18024f62a79e709e2cf7a2a22dcf5fd6e5d04530c104a8b793a510e2436f |
| reference/UKHSA-Rabies-Post-Exposure-Risk-Assessment-2026.md | 4,130 | 15f3dd8f924122486384bc718c77d9064cb6c6941ef3302ddedc17bbc50de972 |

## Deferred and checked sources

- **Deferred for browser copy, HTTP 403.** The direct federal CDC risk algorithm PDF, listed as September 4, 2026, and the CDC clinical screening and post-exposure prophylaxis pages, updated September 11 and September 17, 2026. Each direct endpoint returned HTTP 403 in scripted intake and yielded no local bytes or SHA-256. The staged advisory is a distinct U.S. CDC publication with overlapping human exposure and clinical coverage. [CDC September algorithm](https://www.cdc.gov/rabies/media/pdfs/2026/09/CDC-RABIES-PEP-ALGORITHM.pdf) · [CDC clinical screening](https://www.cdc.gov/rabies/hcp/diagnosis/index.html) · [CDC clinical PEP](https://www.cdc.gov/rabies/hcp/clinical-care/post-exposure-prophylaxis.html)
- **Deferred for browser copy.** WHO *Protocol for a well-performed rabies post-exposure prophylaxis delivery*, B09018, May 1, 2024. The work notice says “This work is available under the CC BY-NC-SA 3.0 IGO license.” The publisher copy also has a separately credited image. The WHO official catalog transfer timed out in the source check. Automatic approval review rejected the attempted scripted batch containing that known timed-out endpoint and the known HTTP 403 Washington Department of Health PDF. The two files were omitted from subsequent commands. No local PDF or SHA-256 exists for either. Separately credited materials in the WHO work require a rights check before reuse. [WHO catalog](https://www.who.int/publications/i/item/B09018) · [WHO catalog transfer endpoint](https://iris.who.int/server/api/core/bitstreams/0cfa3256-5c56-4ce0-a676-1590e138d89e/content) · [WHO copyright policy](https://www.who.int/about/policies/publishing/copyright) · [Washington October 2026 PDF, HTTP 403](https://doh.wa.gov/sites/default/files/2026-10/RabiesPEPGuidance.pdf)
- **Redistribution permission unverified.** WHO Southeast Asia's February 28, 2024 *Rabies Post-Exposure Prophylaxis Decision Tree* downloaded successfully and had selectable text on one page. The PDF carries WHO attribution with no standalone licence or distribution statement. The launch page invites printing. No affirmative grant for redistribution in an electronic kit was found, and WHO's publishing policy routes non-licensed material to permission for that use. The reviewed original is 151,860 bytes, SHA-256 `16573b528c2f602c5f87f7a2a3f2b0a6ea94c6f4314297cf09bcdb6cef10d19b`. [WHO publisher page](https://www.who.int/southeastasia/news/detail/28-02-2024-rabies-post-exposure-prophylaxis-decision-tree--decide-with-confidence) · [WHO poster PDF](https://cdn.who.int/media/docs/default-source/searo/ntd/who-searo-rabies-post-exposure-prophylaxis-decision-tree.pdf)
- Maine's standalone provider algorithm and Minnesota's separate assessment and PEP pages downloaded and were left unstaged because the current Maine alert includes the U.S. CDC's guidance. The two UKHSA treatment and immunoglobulin pages were reviewed as separate England resources. Only the risk-assessment intake reference was staged. [Maine provider algorithm](https://www3.maine.gov/dhhs/mecdc/sites/maine.gov.dhhs.mecdc/files/rabies/Rabies-PEP-Algorithm-for-Providers.pdf) · [Minnesota clinician reference](https://www.health.mn.gov/diseases/rabies/risk/postexposure.html) · [UKHSA treatment publication list](https://www.gov.uk/government/publications/rabies-post-exposure-prophylaxis-management-guidelines)

## Verification

- **Tested on PC.** The advisory had selectable text on all five pages. PDFium spot checks covered the state notice and federal advisory end matter. The UKHSA article was extracted twice with identical bytes, and its licence, date and England scope were checked in the result.
- **Tested on PC.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-27/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-27` verified both staged files. `python -I -B tools/kit/test_kit.py -v` passed seven tests.
- Clinical comparator review, kit ingest, compile and device retrieval were outside this intake.
