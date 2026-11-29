# Kit-9 wildlife regulations and coexistence sources

Staged six files totaling 553,797 bytes at `tools/kit/incoming/2026-11-28/kit-9/`. These cover Idaho, Oregon and Washington licence, training and reporting rules, plus two nonlethal conflict-prevention references. The manifest records jurisdiction and the `trapping` flag for the later pack handoff.

| Work | Publisher and edition | Reuse and scope |
| --- | --- | --- |
| Idaho Code § 36-411, *Certificate of completion* | Idaho State Legislature, as amended in 2025, chapter 50. | No separate notice on the section. Government-edicts basis. Current statutory text only, including subsection (c) for trapping education and reporting. [Official section](https://legislature.idaho.gov/statutesrules/idstat/Title36/T36CH4/SECT36-411/) |
| ORS §§ 497.142 and 497.146 | Oregon State Legislature, 2025 edition. Neither section appears in the published 2025 special-session or 2026 regular-session amendment tables. | No separate notice on the sections. Government-edicts basis. Only the two enacted sections on licensing and education were transcribed. [Official chapter](https://www.oregonlegislature.gov/bills_laws/ors/ors497.html) [2025 amendments](https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2025S1OrLawAR.pdf) [2026 amendments](https://www.oregonlegislature.gov/AutoPubs/artables2026R1.pdf) |
| RCW 77.65.460, first trapper's licence | Washington State Code Reviser. PDF footer reads “Certified on 7/12/2024 RCW 77.65.460 Page 1”. | No separate notice. Government-edicts basis. Selectable text on 1/1 pages. [Official PDF](https://app.leg.wa.gov/rcw/default.aspx?cite=77.65.460&pdf=true) |
| WAC 220-417-020, report required of licensed trappers | Washington State Code Reviser. PDF footer reads “Certified on 2/20/2023 WAC 220-417-020 Page 1”. | No separate notice. Government-edicts basis. Selectable text on 1/1 pages. [Official PDF](https://app.leg.wa.gov/WAC/default.aspx?cite=220-417-020&pdf=true) |
| *Coyotes*, Rock Creek Park | National Park Service, Rock Creek Park, updated 10 May 2019. | The park text covers identification, keeping distance and reducing attractants. The article carries no separate notice. NPS policy reads “Government information on NPS websites is generally in the public domain.” The staged extract carries NPS credit and includes text only. [Official page](https://www.nps.gov/rocr/learn/nature/coyotes.htm) [NPS reuse policy](https://www.nps.gov/aboutus/publications.htm) |
| *Protecting trees from beavers using wire mesh* | NatureScot, page states “Published: 2020”. | The guide concerns protection of standing trees and applies in Scotland. Its copyright link identifies use “under the terms of the Open Government Licence”. Only the agency text is staged, with credit. [Official guide](https://www.nature.scot/doc/protecting-trees-beavers-using-wire-mesh) [NatureScot reuse policy](https://www.nature.scot/naturescot-copyright) |

U.S. state statutory and administrative text relies on the government-edicts doctrine. [U.S. Copyright Office Compendium, § 313.6(C)(2)](https://www.copyright.gov/comp3/docs/compendium.pdf)

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| Washington-WAC-220-417-020-Trapper-Reporting.pdf | 229,165 | 2f6791faa2a3fdd7c4af5377ec0177cd2a44c622e697df17181aa9b6b1837bf3 |
| Washington-RCW-77.65.460-Trapper-Licensing.pdf | 309,750 | ee65bc783434d34848c6dc2bc14257f36ba667891c18b6e70071a29f68c21e4a |
| Idaho-Code-36-411.md | 2,745 | 7da7478e14a6ee68c559806c06a563ed47f1006a327ea2313a48716dad4c6400 |
| Oregon-ORS-497.142-and-497.146.md | 3,239 | a468f38e97bc40a6609391cdf5225d8b9488135e79d5ff2aa010faac26d69d7f |
| NPS-Coexisting-with-Coyotes-Rock-Creek.md | 3,124 | d75da113f450f0ba0a0fd5d253f3f3d0cf3e7278ee2fba5c3fa2f1976cd193a7 |
| NatureScot-Protecting-Trees-from-Beavers.md | 5,774 | 90146758aa2f01e72e599aa7ed9dbf3e44be96287e5a29a845468fb9b258ea0b |

## Held documents and remaining coverage

- **AFWA best-management-practice introduction and species guides.** Agent declined the complete capture guides. The introduction's work notice recorded in kit-5 reads “Document may be photocopied.”
- **USDA APHIS beaver and coyote technical series, foothold and cage-trap reviews.** Agent declined the mixed works because they include actionable capture or lethal-control methods. The nonlethal references cover prevention.
- **USFWS hosted *Beaver Conflict Resolution in the Clark Fork Basin*.** Held for third-party reuse rights. The August 2024 PDF credits its writer to Miami University and prints “Photos courtesy of Elissa Chott/NWF” on page 2. It is 436,294 bytes, SHA-256 `510066c6aac9fe90f89d0d9f6ee2bf1638c17b7b8e77e60b45a9f339b78d9df9`, with text on 2/2 pages. [Agency-hosted PDF](https://www.fws.gov/carp/sites/default/files/documents/2024-10/beaver-conflict-resolution-in-the-clark-fork-basin-1.pdf)
- **Season and quota summaries.** The staged laws meet the narrow administrative scope above. Separate season and quota-only whole files were unverified. Wider regional coverage remains dependent on the owner’s kit-20 regions.

## Verification

- **Tested on PC.** The two current-section Washington PDFs were read with pypdf. `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-9/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-9` checked six pins.
- **Tested on PC.** The four Markdown files were generated twice from the pinned HTML by `tools/kit-build/webtext.py` and matched byte for byte. The Idaho selector is `pgbrk`, Oregon `WordSection1`, NPS `ArticleTextGroup` and NatureScot the default main region. From the Oregon converted body, take the enacted § 497.142 heading through the line before the § 497.145 repealed marker and the enacted § 497.146 heading through the line before the § 497.147 repealed marker. Join the two blocks with a blank line. Neither the chapter table of contents nor the repealed markers are in the staged file. `bodyhash.py` recognized all four content blocks.
- **Tested on PC.** `python -I -B tools/kit/test_kit.py -v` passed all seven tests. App launch, mobile extraction and pack import remain untested.
