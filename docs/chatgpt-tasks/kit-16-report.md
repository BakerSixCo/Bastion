# kit-16 — Education and civics

Staged 11 historic reference files in `tools/kit/incoming/2026-11-28/kit-16/reference/`, totaling **21,626,430 bytes**. This batch covers Ray’s Third Book, the 1915 version of *Robert’s Rules* in a permitted adaptation, and all 85 Federalist essays. The seven McGuffey Readers and the requested direct Federalist Gutenberg copy are deferred for browser copy.

| Staged file | Bytes | SHA-256 |
| --- | ---: | --- |
| reference/Federalist-1-10.md | 117,592 | 36d2b721b9e31a2570fd76ceb952d84d31f7e61079e28066dcfbbd102140f759 |
| reference/Federalist-11-20.md | 124,664 | ef1e249d6a513192a57ea3cfce7153b8b6e7c252686435e66274327c4a8d6b17 |
| reference/Federalist-21-30.md | 126,915 | 259598314229ab3aa35f1f160e314afe0837e5e52a423bccd6eb384d2ee4099f |
| reference/Federalist-31-40.md | 143,966 | f7f3bb20052d606b59c3d3bf2835a1e2d2a1d90a06fc23b4665e3f5e33e09c32 |
| reference/Federalist-41-50.md | 152,533 | 7486710ea0ad9e4af1e498f8c79bbf967b26932377785723faff0ea1be328a24 |
| reference/Federalist-51-60.md | 121,787 | 97e30007126d0f6d1eaa5cf4404b44fcc568d622b7cd3e6ceed4429a44ddcb29 |
| reference/Federalist-61-70.md | 137,135 | e00a52f22175d73780b9ae3df3d199a1bd60b3bfffc344be652ef743483d51a5 |
| reference/Federalist-71-80.md | 117,745 | 4f9d300b06e3eda6c2ce9f1bd659383614648c8052cdc5f93ee164d2400b6dda |
| reference/Federalist-81-85.md | 108,151 | 09430d94207e31987621c1f611d0e1fcaefb294bcfca6f723d15a0a5fb51447f |
| reference/Rays-Practical-Arithmetic-1885.pdf | 19,630,318 | 1f8f86381534d290c54e82b7856870c5fdbc1c4b963dc55d610ea5dd569109fb |
| reference/Roberts-Rules-1915-Constitution-Society.pdf | 845,624 | 581eb8aa3ba9b36f8f8c101c56f4e665df5d445ec66e00f17377716904c4a401 |

## Provenance and reuse notices

### Ray’s Arithmetic

Joseph Ray’s *Practical Arithmetic, by Induction and Analysis*, identified on the title page as *Ray’s Arithmetic, Third Book*, was published by Van Antwerp, Bragg & Co. This is the 1885 improved impression from the University of California Libraries scan. The original historical work is in the U.S. public domain. PDF p. 8 contains these notices, transcribed from the rendered leaf with line breaks normalized. [Internet Archive catalog](https://archive.org/details/prac00ticalarithmerayjrich) · [Pinned source PDF](https://dn760006.eu.archive.org/0/items/prac00ticalarithmerayjrich/prac00ticalarithmerayjrich.pdf)

> Entered according to Act of Congress, in the year Eighteen Hundred and Fifty-Seven, by Winthrop B. Smith, in the Clerk’s Office of the District Court of the United States, for the Southern District of Ohio.
>
> Copyright, 1885, by Van Antwerp, Bragg & Co.

### Robert’s Rules of Order Revised

Henry M. Robert’s fourth edition originated in 1915 at Scott, Foresman and Company. The staged Nevada Division of Public and Behavioral Health PDF is the Constitution Society’s 1996 adaptation, captured in print on January 18, 2001. It retains the copyright notice and the source links. PDF p. 1 reads as follows. [Staged edition and notice](https://www.dpbh.nv.gov/siteassets/boards/bhpac/robertsrules.pdf) · [Robert’s Rules Association edition history](https://robertsrules.com/our-history/)

> 1915 Version, Public Domain
>
> [Editor's Note: The copyright on the original 1915 version has expired. However, the modifications and enhancements to this work are Copyright © 1996 Constitution Society. Permission is hereby granted to any person to copy and use this material on a non-profit basis with attribution, and in particular, with the retention of links to the site of the Constitution Society or its successors on the World Wide Web. One of the modifications made to the original document is the substitution for page numbers of section and paragraph numbers, using the format mm:nn, where mm is the section number and nn the paragraph number. Footnotes have been numbered and moved to the end of sections. The Order of Precedence of Motions and the Table of Rules Relating to Motions have also been reformatted and revised to adapt them to the needs of an online document.]

Two cataloged scans of the fourth edition were held. The University of California and Google digitized copies both have a 1915 main notice plus 1918 and 1921 dates on the Pocket Manual subnotice. The Google PDF also exposes selectable text only on its modern digitization preface. The University of Chicago catalogs a 323-page 1915 physical copy separately from similar impressions carrying later notices. I could verify the exact 1915 version through the Nevada adaptation. A searchable original 1915 printing remains unverified. [UC scan record](https://archive.org/details/robertsrulesofor00robe) · [Google scan record](https://archive.org/details/robertsrulesord00robegoog) · [University of Chicago finding aid, Box 1 Folder 14](https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.WANGERE)

### The Federalist Papers

Alexander Hamilton, John Jay and James Madison’s 1787–1788 essays are in the U.S. public domain. The Library of Congress publishes its own nine-page presentation of a Gutenberg transcription, with the source credit below. The extracts preserve that credit and each essay’s heading and attribution. The historical essay bodies carry no separate in-page licence notice. The Markdown excludes the guide navigation outside the essay column and Gutenberg’s eBook wrapper. [Library of Congress full-text index and credit](https://guides.loc.gov/federalist-papers/full-text) · [1788 McLean edition record](https://www.loc.gov/item/09021562/)

> The electronic text of The Federalist used here was compiled for Project Gutenberg by scholars who drew on many available versions of the papers.

Reproduce each file with `python -I -B tools/kit-build/webtext.py <pinned-source.html> --out <new.md> --url <source-url> --title "The Federalist Papers, Nos. <first>–<last>" --edition "1787–1788 essays, Library of Congress digital text credited to Project Gutenberg" --credit "Alexander Hamilton, John Jay, and James Madison. Public-domain essay text. Source transcription credited by the Library of Congress to Project Gutenberg. The historic text has no current U.S. copyright." --root-id s-lg-col-1`. Each staged Markdown header and the batch manifest record the raw HTML source SHA-256.

## Deferred for browser copy

All eight native Gutenberg text downloads returned **HTTP 503** on retry. The exact eBook files, edition metadata, and any notices inside those files were unavailable to inspect locally. The links below identify the exact requested copies for Claude. [Project Gutenberg distribution terms](https://www.gutenberg.org/policy/license.html)

| Work | Exact requested source |
| --- | --- |
| McGuffey’s Revised Eclectic Primer | [Gutenberg #14642](https://www.gutenberg.org/cache/epub/14642/pg14642.txt) |
| McGuffey’s First Eclectic Reader | [Gutenberg #14640](https://www.gutenberg.org/cache/epub/14640/pg14640.txt) |
| McGuffey’s Second Eclectic Reader | [Gutenberg #14668](https://www.gutenberg.org/cache/epub/14668/pg14668.txt) |
| McGuffey’s Third Eclectic Reader | [Gutenberg #14766](https://www.gutenberg.org/cache/epub/14766/pg14766.txt) |
| McGuffey’s Fourth Eclectic Reader | [Gutenberg #14880](https://www.gutenberg.org/cache/epub/14880/pg14880.txt) |
| McGuffey’s Fifth Eclectic Reader | [Gutenberg #15040](https://www.gutenberg.org/cache/epub/15040/pg15040.txt) |
| McGuffey’s Sixth Eclectic Reader | [Gutenberg #16751](https://www.gutenberg.org/cache/epub/16751/pg16751.txt) |
| The Federalist Papers | [Gutenberg #1404](https://www.gutenberg.org/cache/epub/1404/pg1404.txt) |

Independent McGuffey checks found an image-only Library of Congress Primer, a Montana Historical Society lesson sampler, and a Miami University inventory of Second Reader printings. These were held. [Library of Congress Primer](https://tile.loc.gov/storage-services/service/rbc/rbc0001/2017/2017mcguffey11963/2017mcguffey11963.pdf) · [Montana lesson sampler](https://mhs.mt.gov/education/docs/footlocker/OGM/McGuffey.pdf) · [Miami finding aid](https://spec.lib.miamioh.edu/home/wp-content/uploads/2026/04/McGuffey-2nd-Reader-Remediated.pdf)

## Verification

- **Tested — run.** `python -I -B tools/kit/kit.py --manifest tools/kit/incoming/2026-11-28/.review-kit-16/staged-sources.json verify tools/kit/incoming/2026-11-28/kit-16` verified 11 of 11 with no missing, mismatched, unknown, unverified, or unreadable entries. `python -I -B tools/kit/test_kit.py -v` passed all seven tests.
- **Tested — correctness.** Two independent extractor runs produced identical files. The nine ranges contain each essay number from 1 through 85 exactly once as a heading. Each range’s shortest essay section exceeded 980 words. `pypdf` extracted text on 341 of 346 Ray scan pages, including printed p. 336, and on all 170 Robert PDF pages, through its index. Ray’s OCR contains historic type and arithmetic transcription errors. Rendered the Ray and Robert notice leaves for visual verification.
- **Handoff.** The batch manifest contains the pins for all 11 `historic` references. Adding them to the tracked source manifest would require matching Android historic-registry entries, which belong to intake. This commit contains the report.
- **Not tested — compile or device.** No compile applies to this reference batch. Phone indexing, OCR accuracy throughout the originals, and app retrieval were not tested in Lane E.
