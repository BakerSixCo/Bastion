# kit-23 — Public-release firearm maintenance review

Staged one government policy excerpt totaling 1,259 bytes in `tools/kit/incoming/2026-11-28/kit-23/`. The excerpt covers safety inspections, taking damaged equipment out of service and qualified repair. The two full Army operator manuals were held.

## Army operator manual records

| Requested manual | Verified publisher metadata and disposition |
| --- | --- |
| TM 9-1005-319-10, M4/M16 series | The U.S. Government Publishing Office lists Army print procurement jacket 461-835, dated September 3, 2026. The row supplies the manual number. It provides no edition or distribution statement. An older procurement labels its June 2010 attachment “Controlled” in the portal. The Army library points equipment-manual users to its registered logistics publication service. The exact current edition and cover marking remain unverified. Distribution A was not established. [GPO pricing index](https://www.gpo.gov/how-to-work-with-us/vendors/one-time-bid-pricing) · [Army library publications guide](https://carlcgsc.libguides.com/militarypubs) |
| TM 9-1005-317-10, M9 | The Army Publishing Directorate marks the June 20, 2016 Technical Manual **ACTIVE** and lists TACOM as proponent. The public catalog points to Army Enterprise Systems Integration Program sign-in and displays no cover distribution statement. Distribution A was not established. [Army Publishing Directorate record](https://armypubs.army.mil/ProductMaps/PubForm/Details.aspx?PUB_ID=1000244) |

Verification stopped at bibliographic and access metadata. The complete operator manuals contain model-specific operating instructions. Neither complete manual was downloaded, staged or hashed.

## Staged safety reference

U.S. Fish and Wildlife Service, *Non-Law Enforcement Firearms*, Service Manual 241 FW 2, August 31, 2026. The Markdown contains the four paragraphs of § 2.16, scoped to official-duty equipment. It records pre-use and annual safety inspection policy, withdrawal from service, referral to a licensed gunsmith or certified armorer and recordkeeping. The excerpt supplies administrative safety coverage. Step-by-step cleaning remains an open kit gap. The agency policy section has no separate printed licence notice. Its original federal text is public domain under 17 U.S.C. § 105. The text-only extract carries agency attribution, work date and source HTML SHA-256. [Service Manual page](https://www.fws.gov/policy-library/241fw2) · [Service copyright policy](https://www.fws.gov/disclaimer)

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| reference/FWS-241-FW-2-Firearm-Safety-Inspection-and-Professional-Repair.md | 1,259 | 0fdc312cd77530c49b67815df17d3d0f7a9852fa46fadd74b6eb3457ad74e7ce |

The separate DOJ *Safe Storage of Firearms* January 2024 brochure was already verified for kit-8 and was skipped here. [DOJ download](https://www.justice.gov/media/1337981/dl)

## Verification

- **Tested on PC.** The existing `tools/kit-build/webtext.py` parser extracted the final § 2.16 heading through the line before § 2.17. The selected text comprised exactly paragraphs A–D and a repeated extraction produced identical bytes.
- **Tested on PC.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-23/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-23` verified the one file. `python -I -B tools/kit/test_kit.py -v` passed seven tests.
- Application import and device retrieval remain untested. No app or compile scope.
