# Gap fills: what comes in where no government source exists

Owner, 2026-12-03, asked where the gap sources come from and answered **"We should have them."** Rule (`docs/library-plan.md`): a non-government source fills a gap only if its licence lets us keep an offline copy **and** pass copies on. Each source below was checked on its publisher's own site on 2026-12-03, licence quoted, in `medical.json`, `making.json`, `extension.json` and `education.json` (merged in `gapfill.json`; built by `tools/kb-research/gapfill.py`). Nothing is downloaded yet.

- Checked: 176 sources. include 121, exclude-not-shareable 28, exclude-unclear 16, not-found 8, exclude-outdated 2, paid 1.
- Coming in: 121 (107 free to pass on; 14 Extension publications whose sharing terms are not stated: kept, but not offered for phone-to-phone sharing).
- Non-commercial licences (OpenStax, iFixit, Hesperian-style "free or at cost", CC BY-NC-ND guides) are fine while BASTION is free; they would have to come out of a kit that is sold (`docs/build-sheet.md`, licensing watchlist).

## Storage on the S24+ (measured 2026-12-03)

| Item | GB |
|---|---|
| Phone storage | 223 |
| Used by other apps and the system | about 20 |
| Government core (estimate; DailyMed and Army PDFs measured at download) | 45-60 |
| Gap-fill Kiwix collections (below) | 95.5 |
| Gap-fill single files (PDFs, EPUBs, StatPearls archive) | 6.5 |
| Maps, speech and AI model (on the phone now) | about 13 |
| **Left free** | **about 28 to 43** |

The current 27 GB of collections on the phone is replaced, not added to.

### Kiwix collections chosen

| Collection | Date | GB | What | Licence |
|---|---|---|---|---|
| `wikipedia_en_all_nopic_2026-06.zim` | 2026-06-17 | 52.7 | General encyclopedia: every English Wikipedia article, text only | CC BY-SA 4.0 text (Wikimedia terms); no pictures, so no fair-use images |
| `wiktionary_en_all_nopic_2026-11.zim` | 2026-11-02 | 14.8 | Dictionary (already on the phone) | CC BY-SA 4.0 |
| `wikibooks_en_all_nopic_2026-10.zim` | 2026-10-25 | 3.5 | Open textbooks and manuals | CC BY-SA 4.0 |
| `wikisource_en_all_nopic_2026-09.zim` | 2026-09-08 | 3.9 | Source texts: constitutions, laws, treaties, classics | public domain or freely licensed only (Wikisource policy) |
| `wikipedia_en-simple_all_nopic_2026-09.zim` | 2026-09-27 | 1.1 | Simple English encyclopedia, for children and learners | CC BY-SA 4.0 |
| `vikidia_en_all_maxi_2026-09.zim` | 2026-09-14 | 0.1 | Children's encyclopedia (ages 8-13) | CC BY-SA 3.0 |
| `wikivoyage_en_all_maxi_2026-09.zim` | 2026-09-13 | 1.1 | Places and travel, worldwide (already on the phone) | CC BY-SA 4.0 |
| `mdwiki_en_all_maxi_2025-11.zim` | 2025-11-12 | 2.3 | WikiProject Medicine's medical wiki, with pictures | CC BY-SA 3.0/4.0 |
| `theworldfactbook_en_all_2026-02.zim` | 2026-02-06 | 0.4 | CIA World Factbook, 2020 edition (US government; ended 2026) | public domain |
| `appropedia_en_all_maxi_2026-02.zim` | 2026-02-26 | 0.6 | Appropriate technology (already on the phone) | CC BY-SA 4.0 by default |
| `energypedia_en_all_nopic_2026-06.zim` | 2026-06-20 | 0.7 | Off-grid and small-scale energy (already on the phone) | CC BY-SA 4.0 |
| `ifixit_en_all_2025-12.zim` | 2025-12-21 | 3.6 | Repair guides: vehicles, small engines, tools, electronics (already on the phone) | CC BY-NC-SA 3.0 |
| `gutenberg_en_lcc-t_2026-11a.zim` | 2026-11-13 | 9.6 | Project Gutenberg, technology: crafts, trades, engines (18 of 19 craft books found) | public domain in the US |
| `gutenberg_en_lcc-pe_2026-11a.zim` | 2026-11-13 | 0.6 | Project Gutenberg, English language: McGuffey readers and spellers | public domain in the US |
| `gutenberg_en_lcc-j_2026-11a.zim` | 2026-11-13 | 0.5 | Project Gutenberg, political science: Robert's Rules of Order (1915) | public domain in the US |

Not chosen now (room permitting): Wikipedia with pictures (instead of text only) (127.4 GB); Python documentation (programming) (3.8 GB); Wikiversity courses (1.6 GB); Project Gutenberg, agriculture (pre-1930 farming; some outdated chemical advice) (3.4 GB); Project Gutenberg, science (pre-1930) (12.9 GB).

## Coming in, by subject

### Electronics, radio & computing

- **Navy Electricity and Electronics Training Series (NEETS), Modules 1-24 (NAVEDTRA 14173A-14196A)** (US Navy, Naval Education and Training Professional Development and Technology Center (NETPDTC); mirror: Internet Archive item neetsmodules_202003; 2011 'A' revisions (Module 1: NAVEDTRA 14173A, June 2011, '2011 Edition'); mirror has 21 modules with an A suffix, modules 14, 19 and 20 without. Older full set: September 1998 editions (archive.org NEETSModules); everyspec lists NAVEDTRA 14173 (Sep 1998) as 'Inactive'.). US government work; Distribution Statement A; 132 MB. Federal work marked approved for public release with unlimited distribution; the newest (2011) set is complete on one mirror.
- **Meshtastic documentation (meshtastic.org/docs; source repository meshtastic/meshtastic)** (Meshtastic project; Live documentation (Git repository, default branch master)). GPL-3.0 (repository LICENSE). The documentation repository is GPL-3.0, which allows offline copies and redistribution.

### Emergency & trauma care

- **MDWiki Medical Encyclopedia (Kiwix ZIM mdwiki_en_all_maxi)** (WikiProjectMed (mdwiki.org), packaged by Kiwix; mdwiki_en_all_maxi_2025-11 (Kiwix catalogue updated 2025-11-12); no newer mdwiki ZIM on download.kiwix.org). CC BY-SA 3.0 / 4.0 (text); 2303 MB. Openly licensed text with a ready-made offline ZIM; check or remove the 3 non-free files.

### Energy & power

- **Energypedia (Kiwix ZIM energypedia_en_all_nopic_2026-06)** (energypedia consult / energypedia community; Kiwix capture 2026-06-20). CC BY-SA 4.0; 723 MB. Solar, biogas, micro-hydro and stoves where DOE's Energy Saver pages are gone.

### Food & agriculture

- **Calving Time Management for Beef Cows and Heifers** (Oklahoma Cooperative Extension Service, Oklahoma State University; May 2008 edition; reprint coded 'Revised 0118'). Licence: see quote; 2 MB; **sharing terms not stated**. Best extension text found on stages of calving, when to assist, dystocia and prolapse, with a gestation table; the HTML page refused automated access (HTTP 403).
- **Common Diseases and Health Problems in Sheep and Goats** (Purdue Extension (with University of Kentucky contributors); '9/09' (September 2009) printed on the publication). Licence: see quote; 1 MB; **sharing terms not stated**. Broad lay overview of sheep and goat diseases with normal temperature, pulse and respiration; 12 pages; 2009 and no reuse terms, so ask Purdue before passing copies on.
- **Common Poultry Diseases** (University of Florida IFAS Extension (EDIS); Original publication date May 1999; reviewed December 2018; 'Reviewed: 02/2025'). Licence: see quote; 1 MB. Signs, transmission, treatment and prevention of the main respiratory and other diseases of chickens, turkeys, ducks and game birds; open licence; 1999 text, reviewed 2025.
- **Common disease conditions diagnosed in smallholder and pet pigs** (Animal and Plant Health Agency (APHA) and Defra, United Kingdom; Published 1 November 2018 (leaflet footer 'November 2018')). Licence: see quote; 0 MB. Only open-licence government pig disease summary found (erysipelas, streptococcal disease, salt poisoning, toxicities); 2 pages written for vets, UK legal context.
- **First Aid for Horse Owners** (University of Florida IFAS Extension (College of Veterinary Medicine); Original publication date July 2025). Licence: see quote; 2 MB. Current owner-level horse first aid (normal vital signs, kit, colic, wounds, when a vet is needed); 14 pages; open licence.
- **Joint Trauma System Clinical Practice Guidelines for Military Working Dogs (K9 CPG series: wound management, airway, CPR, heat injury, hypothermia and cold injury, arachnid and snake envenomation, blast/burn/crush, acute abdomen, ocular, orthopedics, dental trauma, normal clinical parameters, euthanasia and others; 20 linked)** (US Department of Defense, Defense Health Agency, Joint Trauma System; JTS CPG Index 'List current as of 23 November 2026'; K9 CPGs dated 29 Mar 2025 to 21 Sep 2026 (e.g., Wound Management: 'Publication Date: 18 Dec 2025'); combined MWD Clinical Management CPG 12 Dec 2018; Transfusion 10 Dec 2019). Licence: see quote; 0 MB. Only current government clinical guidance found for dog emergencies (wounds, airway, heat, cold, envenomation, CPR, fractures); written for military medics and vets. The 2023 K9 TCCC guidelines are hosted on a third-party e-book site (Allogy), not as a file.
- **Where There Is No Animal Doctor (M. Birmingham and P. Quesenberry)** (Christian Veterinary Mission (CVM), Lynnwood, WA; Revised edition, Copyright © 2000, 2021 (published 2000, 2007, 2016); PDF file 'WTINAD English A4 Oct 23 2024', 426 pages). Explicit free-copy permission (non-profit, with credit); 10 MB. Free PDF from the publisher with written permission to copy and pass on free or at cost.
- **Tools for Varroa Management: A Guide to Effective Varroa Sampling & Control** (Honey Bee Health Coalition (copyright The Keystone Policy Center on its behalf); Ninth Edition - June 11, 2026). CC BY-NC-ND 4.0; 7 MB. Current (June 2026) Varroa guide with an explicit open licence that permits copying and distribution.
- **Food Preservation: Pasteurization of Raw Milk for Home Consumption** (Ohio State University Extension; June 18, 2025 (revision of a 2009 original)). Licence: see quote; **sharing terms not stated**. Current home pasteurization methods and time-temperature standard for home-produced milk.
- **Home Processing of Sheep and Goats for Meat** (Washington State University Extension; No date in the extracted text; PDF file name dated 07.30.2020). Licence: see quote; 9 MB; **sharing terms not stated**. Photo-illustrated home slaughter, skinning, evisceration and cutting of sheep and goats with food-safety steps; terms unknown, ask WSU.
- **Owning a dairy cow or goat** (Oregon State University Extension Service; Published September 2010; reviewed 2025). Licence: see quote; 1 MB; **sharing terms not stated**. Family dairy animal: selection, feed, breeding, milk hygiene; says all milk should be pasteurized; reuse terms not stated.
- **Processing Farm-Raised Poultry** (K-State Research and Extension, Kansas State University; March 2000 (printed); bookstore lists 'updated September 2023'). Licence: see quote; 0 MB. Step-by-step home slaughter and dressing of poultry; 4 pages; reusable.
- **Steps of Small Ruminant Slaughter** (Virginia Cooperative Extension (Virginia Tech and Virginia State University); Published January 22, 2025). Licence: see quote. Current (2025) humane stunning and slaughter steps for a sheep or goat at home; reusable.
- **Complete Guide to Home Canning** (USDA National Institute of Food and Agriculture (electronic copy hosted by the National Center for Home Food Preservation, University of Georgia); 'December 2009 Revised 2015' (title pages); no later edition found). Licence: see quote. 2015 revision is still the latest; print copies sold by Purdue Extension.
- **Foundational Small Ruminant Management and Husbandry** (University of Florida IFAS Extension (College of Veterinary Medicine); Original publication date June 2025). Licence: see quote; 1 MB. Current overview of sheep and goat nutrition, health and preventive management; open licence.
- **The Kentucky Beef Book** (University of Kentucky Cooperative Extension Service; 'Revised 2-2021' (record: publication date March 23, 2021, status Major Revision). Record notes: 'This document was archived before April 24, 2026 and may not reflect current practices'). Licence: see quote; 4 MB. 160-page beef handbook: forages, handling and facilities, reproduction and calving management, health and management techniques (ch. 7), feeding, records; reusable; no newer edition found.

### Governance, law, security & community

- **American Government 4e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2025-07-23). CC BY-NC-SA 4.0; 155 MB. Current edition (4e replaced the requested 3e); shareable for non-commercial use.
- **Robert's Rules of Order Revised, for Deliberative Assemblies (Henry M. Robert)** (Project Gutenberg ebook #75990 (imprint: Chicago, Scott, Foresman and Company); The 1915 revised text; PG's record of this printing reads '1876, copyright 1915, copyright 1918, copyright 1921'. PG release 2025-04-29.). Public domain in the USA. The 1915 revised edition is on Gutenberg and public domain in the USA.
- **Principles of Economics 3e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2022-12-14). CC BY-NC-SA 4.0; 49 MB. Shareable for non-commercial use; current edition with a free PDF.
- **The Economy 2.0 (Microeconomics and Macroeconomics)** (CORE Econ; The Economy 2.0, version 2.0.0 (two volumes)). CC BY-NC-ND 4.0; 74 MB. Shareable unchanged for non-commercial use; complements OpenStax economics.
- **U.S. History** (OpenStax (Rice University); OpenStax CMS: live, publish date 2014-12-30). CC BY-NC-SA 4.0; 136 MB. Shareable for non-commercial use; current edition with a free PDF.
- **World History, Volume 1: to 1500** (OpenStax (Rice University); OpenStax CMS: live, publish date 2023-04-19). CC BY-NC-SA 4.0; 201 MB. Shareable for non-commercial use; current edition with a free PDF.
- **World History, Volume 2: from 1400** (OpenStax (Rice University); OpenStax CMS: live, publish date 2022-12-14). CC BY-NC-SA 4.0; 133 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Law of Armed Conflict Documentary Supplement (2024)** (The Judge Advocate General's Legal Center & School, U.S. Army (National Security Law Department); 2024 (GPO FDLP archive, SuDoc D 108.10/4:, archive page dated 2026-08-12)). US government work (no copyright notice in the volume); 4 MB. Official US copy of the Geneva Conventions and all three Additional Protocols; fills G107 from a government source.
- **Psychology 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-04-22). CC BY-NC-SA 4.0; 58 MB. Shareable for non-commercial use; current edition with a free PDF.

### Materials & manufacturing

- **Appropedia (Kiwix ZIM appropedia_en_all_maxi_2026-02)** (Appropedia Foundation; Kiwix capture 2026-02-26). CC BY-SA 4.0 (default); 582 MB. Practical how-to for crafts, water, energy, shelter.
- **Henley's Twentieth Century Formulas, Recipes and Processes (ed. Gardner D. Hiscox)** (Project Gutenberg ebook #53143; Print year not in PG record; PG release 2016-09-25). Public domain in the USA. Public domain; on Gutenberg.
- **Soap-Making Manual: A Practical Handbook on the Raw Materials, Their Manipulation, Analysis and Control in the Modern Soap Plant (E. G. Thomssen)** (Project Gutenberg ebook #34114; PG release 2010-10-22). Public domain in the USA. Public-domain soap-making handbook.
- **How to Make Pottery (Mary White)** (Project Gutenberg ebook #64281; PG release 2021-01-13). Public domain in the USA. Public-domain beginner pottery manual.
- **The Art of Glass-Blowing, or Plain Instructions for Making the Chemical and Philosophical Instruments Which Are Formed of Glass (T. P. Danger)** (Project Gutenberg ebook #55266; PG release 2017-08-04). Public domain in the USA. Public-domain glass-working manual.
- **The Potter's Craft: A Practical Guide for the Studio and Workshop (Charles F. Binns)** (Project Gutenberg ebook #40411; PG release 2012-08-04). Public domain in the USA. Public domain; on Gutenberg.
- **A Text-book of Tanning: A Treatise on the Conversion of Skins into Leather, Both Practical and Theoretical (H. R. Procter)** (Project Gutenberg ebook #56601; PG release 2018-02-19). Public domain in the USA. Public-domain tanning textbook.
- **Cordage and Cordage Hemp and Fibres (T. Woodhouse and P. Kilgour)** (Project Gutenberg ebook #77619 (imprint: London, Isaac Pitman & Sons, 1919); 1919 text; PG release 2026-01-04). Public domain in the USA. Public-domain book on rope making and cordage fibres.
- **A Manual of the Hand Lathe (Egbert P. Watson)** (Project Gutenberg ebook #48179; Print year not in PG record; PG release 2015-02-06). Public domain in the USA. Public-domain hand-lathe manual for G068.
- **Elementary lathe practice (T. J. Palmateer)** (Project Gutenberg ebook #76925 (original imprint 1917 per PG record); 1917 text; PG release 2025-09-24). Public domain in the USA. Public-domain lathe textbook; substitute for South Bend's manual.
- **Open Source Ecology wiki** (Open Source Ecology (non-profit); Live wiki; newest public offline snapshot is ZIM osewiki_en_all_2019-08 (archive.org, published 2019-08-19, 2.8 GB); a 2021-04 ZIM exists only on a personal Nextcloud share). Dual: CC BY-SA 4.0 and GNU FDL; 2800 MB. Clear open licence that allows offline copies and passing them on; the existing ZIM is old, so rebuild before use.
- **Safe Foundry Practice (Travelers Insurance Companies)** (Project Gutenberg ebook #77246 (imprint: Hartford, The Travelers Insurance Company, 1920); 1920 text; PG release 2025-11-16). Public domain in the USA. Public-domain foundry safety text; the only foundry-practice title on Gutenberg.
- **Bookbinding, and the Care of Books (Douglas Cockerell)** (Project Gutenberg ebook #26672; PG release 2008-09-19). Public domain in the USA. Public domain; on Gutenberg.
- **Hand-Loom Weaving: A Manual for School and Home (Mattie Phipps Todd)** (Project Gutenberg ebook #31630; PG release 2010-03-13). Public domain in the USA. Public-domain weaving and loom manual.
- **Vegetable Dyes: Being a Book of Recipes and Other Information Useful to the Dyer (Ethel M. Mairet)** (Project Gutenberg ebook #24076; PG release 2007-12-30). Public domain in the USA. Public-domain natural-dyeing manual.
- **Essentials of Woodworking: A Textbook for Schools (Ira Samuel Griffith)** (Project Gutenberg ebook #71855 (imprint: Peoria, The Manual Arts Press, 1908); 1908 text; PG release 2023-10-12). Public domain in the USA. Public domain; on Gutenberg.
- **Handwork in Wood (William Noyes)** (Project Gutenberg ebook #20846; PG release 2007-03-17). Public domain in the USA. Public domain; on Gutenberg.
- **Woodwork Joints: How They Are Set Out, How Made and Where Used (William Fairham)** (Project Gutenberg ebook #21531; PG release 2007-05-19). Public domain in the USA. Public domain; on Gutenberg.

### Medicine without doctors

- **StatPearls** (StatPearls Publishing LLC (hosted on NCBI Bookshelf); Continuously updated; NCBI bulk archive statpearls_NBK430685.tar.gz last updated 2026-11-29 (publication year 2026)). CC BY-NC-ND 4.0; 2069 MB. Open licence that allows keeping and passing on unaltered copies non-commercially; NCBI publishes a whole-book bulk archive.
- **Primary Surgery, Volume One: Non-Trauma** (Third World Network, Deutsche Gesellschaft für Globale und Tropenchirurgie, and Global HELP (ed. M. Cotton; originally Maurice King et al.); Second Edition 2024 (First Edition 1990)). CC BY-NC-ND 4.0; 60 MB. Current 2024 edition under an open CC licence that allows offline copies and passing them on non-commercially.
- **Primary Surgery, Volume Two: Trauma** (Global HELP (GHO Publications; ed. M. Cotton); 2nd Edition (year not stated on the Global HELP page)). Global HELP permission for non-profit copying (book's own notice not read); 128 MB. The publisher's site gives explicit permission to copy for non-profit purposes; check the volume's own notice on fetch.
- **War Surgery: Working with limited resources in armed conflict and other situations of violence, Volume 1** (International Committee of the Red Cross (ICRC); Volume 1, ICRC ref. 0973 (ICRC publication page dated 05-04-2022; no newer edition listed)). ICRC terms of use: non-commercial copying, whole and unmodified; 7 MB. ICRC's own terms allow non-commercial copying of whole, unmodified documents.
- **War Surgery: Working with limited resources in armed conflict and other situations of violence, Volume 2** (International Committee of the Red Cross (ICRC); Volume 2, ICRC ref. 4105, '© ICRC, March 2013' (ICRC publication page dated 15-01-2020; no newer edition listed)). ICRC terms of use: non-commercial copying, whole and unmodified; 11 MB. ICRC's own terms allow non-commercial copying of whole, unmodified documents.

### Public health, water & sanitation

- **Biosand Filter Construction Manual** (CAWST (Centre for Affordable Water and Sanitation Technology); August 2012 (file 'BSF PI_Construction Manual_2012-08_en.pdf', dated 2012-07-31 on CAWST WASH Resources; covers the Version 10 filter)). CC BY 3.0 Unported; 6 MB. Open CC BY licence; latest English construction manual on CAWST's site.
- **WEDC Guides (latrine series, e.g. G022 An introduction to pit latrines, G023 Latrine pit design, G025 Simple pit latrines, G028 Latrine superstructures)** (WEDC, Loughborough University; G028 Latrine superstructures: © WEDC, Loughborough University, 2014 (series booklets, dated individually)). WEDC free-copy permission (non-commercial, acknowledged); 2 MB. Explicit permission to copy and distribute free, with acknowledgement.
- **The Texas Manual on Rainwater Harvesting** (Texas Water Development Board; Third Edition, 2005 (newest listed by TWDB)). TWDB permission to copy and distribute; 3 MB. State agency publication with an explicit permission to copy and distribute.

### Science, mathematics & education

- **Clinical Nursing Skills** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-06-26). CC BY-NC-SA 4.0; 96 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Fundamentals of Nursing** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-09-04). CC BY-NC-SA 4.0; 97 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Introduction to Sociology 3e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2021-06-03). CC BY-NC-SA 4.0; 48 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Maternal-Newborn Nursing** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-06-26). CC BY-NC-SA 4.0; 61 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Medical-Surgical Nursing** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-10-16). CC BY-NC-SA 4.0; 73 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Nutrition for Nurses** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-03-20). CC BY-NC-SA 4.0; 32 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Pharmacology for Nurses** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-05-29). CC BY-NC-SA 4.0; 47 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Psychiatric-Mental Health Nursing** (OpenStax (Rice University); OpenStax CMS: live, publish date 2024-06-12). CC BY-NC-SA 4.0; 29 MB. Health/social-science title outside G085-G117 (checked on request); shareable for non-commercial use.
- **Calculus Volume 1** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-03-30, PDF last updated 2020-06-25). CC BY-NC-SA 4.0; 52 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Calculus Volume 2** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-03-30). CC BY-NC-SA 4.0; 47 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Calculus Volume 3** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-03-30). CC BY-NC-SA 4.0; 79 MB. Shareable for non-commercial use; current edition with a free PDF.
- **College Algebra 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2021-12-21). CC BY-NC-SA 4.0; 84 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Elementary Algebra 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-04-22, PDF last updated 2026-04-28). CC BY-NC-SA 4.0; 57 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Intermediate Algebra 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-05-06). CC BY-NC-SA 4.0; 81 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Introductory Statistics 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2023-12-13). CC BY-NC-SA 4.0; 24 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Prealgebra 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-03-11, PDF last updated 2020-03-11). CC BY-NC-SA 4.0; 63 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Precalculus 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2021-12-21). CC BY-NC-SA 4.0; 114 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Statistics (high school)** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-03-27). CC BY 4.0; 32 MB. School-level text under a plain CC BY licence.
- **Wikibooks (English)** (Wikimedia Foundation (volunteer-written); Kiwix wikibooks_en_all 2026-10-25 (maxi 4,740 MB / nopic 3,545 MB)). CC BY-SA 4.0 (text; GFDL also offered); files under their own licences; 3545 MB. Open licence; quality varies book by book (volunteer textbooks).
- **Biology 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2018-03-28, PDF last updated 2025-07-31). CC BY-NC-SA 4.0; 401 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Microbiology** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-11-01). CC BY-NC-SA 4.0; 333 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Chemistry 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2019-02-14). CC BY-NC-SA 4.0; 218 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Python documentation** (Python Software Foundation; Python 3.15.2 documentation (download page last updated 2026-12-03)). PSF License Version 2 (documentation); code examples also Zero-Clause BSD; 14 MB. Permissive licence allows offline copies and redistribution.
- **Wikiversity (English)** (Wikimedia Foundation (volunteer-written); Kiwix wikiversity_en_all 2026-11-02 (maxi 2,110 MB / nopic 1,615 MB)). CC BY-SA 4.0 (text; GFDL also offered); files under their own licences; 1615 MB. Open licence; uneven depth.
- **The World Factbook 2020 (Kiwix theworldfactbook_en_all)** (Central Intelligence Agency; 2020 edition (Kiwix catalog title 'CIA World Factbook - 2020', updated 2026-02-06, 407 MB); publication ended 2026-02-04). Public domain (CIA statement); CIA seal excluded; 407 MB. US government public-domain reference; no newer edition will appear.
- **Vikidia (English children's encyclopedia)** (Vikidia (volunteer-written); Kiwix vikidia_en_all maxi 2026-09-14 (78 MB) / nopic 2026-09-11 (11 MB)). CC BY-SA 3.0; 11 MB. Open licence; easy reading for children and new readers.
- **Wikipedia (English; also Simple English Wikipedia)** (Wikimedia Foundation (volunteer-written); Kiwix wikipedia_en_all nopic 2026-06-17 / maxi 2026-08-25 / mini 2026-09-09; wikipedia_en-simple_all 2026-09-27). CC BY-SA 4.0 (text; GFDL also offered); files under their own licences; 52691 MB. Open licence that allows offline copies and passing them on; prefer the nopic/mini variants for a clean image licence.
- **Wikivoyage (English)** (Wikimedia Foundation (volunteer-written); Kiwix wikivoyage_en_all 2026-09-13 (maxi 1,071 MB / nopic 272 MB)). CC BY-SA 4.0 (text; GFDL also offered); files under their own licences; 272 MB. Open licence; country and place facts to stand in for the ended CIA Factbook.
- **Wiktionary (English; also Simple English Wiktionary)** (Wikimedia Foundation (volunteer-written); Kiwix wiktionary_en_all nopic 2026-11-02; wiktionary_en-simple_all nopic 2026-10-15). CC BY-SA 4.0 (text; GFDL also offered); 14848 MB. Open licence; the nopic ZIM has no image-licence question.
- **Anatomy and Physiology 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2022-04-20). CC BY-NC-SA 4.0; 476 MB. Shareable for non-commercial use; current edition with a free PDF.
- **The ABCs of UEB (Constance Risjord)** (Braille Authority of North America; ©2014; describes The Rules of Unified English Braille, June 2013). Free use with attribution; no changes without consent; 1 MB. Explicit permission to use the whole document unchanged with attribution.
- **Project Gutenberg (Kiwix gutenberg_en_all and per-class gutenberg_en_lcc-* ZIMs)** (Project Gutenberg Literary Archive Foundation; Kiwix gutenberg_en_all 2025-11-25 (221,252 MB); per-class ZIMs 2026-11-13 (per gaps.json)). Public domain in the US (most works) + Project Gutenberg License (trademark terms). US public-domain books that may be copied and given away free; choose per-class ZIMs to save space.
- **Wikisource (English)** (Wikimedia Foundation (volunteer transcriptions); Kiwix wikisource_en_all 2026-09-08 (maxi 8,616 MB / nopic 3,906 MB)). Source texts public domain or freely licensed; contributions CC BY-SA 4.0; 3906 MB. Its own policy admits only public-domain or free-licensed texts (e.g. state constitutions).
- **College Physics 2e** (OpenStax (Rice University); OpenStax CMS: live, publish date 2022-07-13). CC BY-NC-SA 4.0; 264 MB. Shareable for non-commercial use; current edition with a free PDF.
- **PhET Interactive Simulations** (PhET Interactive Simulations, University of Colorado Boulder; Kiwix phet_en_all 2026-11-23 (115 MB) / phet_mul_all (155 MB); current sims are under the licence adopted 2026-03-29). CC BY-NC 4.0 (sims published after 2026-03-29); CC BY 4.0 (versions published before 2026-03-29); 115 MB. Shareable non-commercially; licence changed from CC BY to CC BY-NC on 2026-03-29.
- **Physics (high school)** (OpenStax (Rice University); OpenStax CMS: live, publish date 2020-03-26). CC BY 4.0; 58 MB. School-level text under a plain CC BY licence.
- **University Physics Volume 1** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-09-19). CC BY-NC-SA 4.0; 82 MB. Shareable for non-commercial use; current edition with a free PDF.
- **University Physics Volume 2** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-10-06). CC BY-NC-SA 4.0; 64 MB. Shareable for non-commercial use; current edition with a free PDF.
- **University Physics Volume 3** (OpenStax (Rice University); OpenStax CMS: live, publish date 2016-09-29). CC BY-NC-SA 4.0; 54 MB. Shareable for non-commercial use; current edition with a free PDF.
- **Foundational Skills to Support Reading for Understanding in Kindergarten Through 3rd Grade (WWC practice guide)** (What Works Clearinghouse, Institute of Education Sciences, U.S. Department of Education; Released July 2016 (revised December 2019)). Public domain (WWC series statement; this PDF not opened); 6 MB. Current federal K-3 reading guide (phonics, decoding, fluency).
- **McGuffey's Eclectic Primer (Revised), First to Sixth Eclectic Readers, and Eclectic Spelling Book** (William Holmes McGuffey (via Project Gutenberg); PG eBooks #14642 (Primer, Revised Edition), #14640, #14668, #14766, #14880, #15040, #16751 (Readers 1-6), #15456 (Spelling Book)). Public domain in the US (per Project Gutenberg) + Project Gutenberg License. An actual graded primer and readers to teach reading, which no government source supplies.
- **Providing Reading Interventions for Students in Grades 4-9 (WWC practice guide)** (What Works Clearinghouse, Institute of Education Sciences, U.S. Department of Education; Released March 2022 (newest WWC reading guide)). Public domain; 3 MB. Current, public-domain guide for older struggling readers.
- **Put Reading First: The Research Building Blocks for Teaching Children to Read, Kindergarten Through Grade 3** (National Institute for Literacy (The Partnership for Reading: NIFL, NICHD, U.S. Department of Education); Third Edition (GovInfo dates it 2009)). US government publication; no copyright notice; 1 MB. Government guide to teaching the five components of reading; latest edition found.
- **Writing Guide with Handbook** (OpenStax (Rice University); OpenStax CMS: live, publish date 2021-12-21). CC BY-NC-SA 4.0; 64 MB. Shareable for non-commercial use; current edition with a free PDF.

### Survival & fieldcraft

- **Bad Bug Book: Handbook of Foodborne Pathogenic Microorganisms and Natural Toxins, Second Edition** (US Food and Drug Administration; Second Edition, 2012; page 'Content current as of 02/07/2022'; no newer edition listed). Licence: see quote; 5 MB. Federal reference with a 'Mushroom toxins' chapter per a published table of contents; already in merged-sources. PDF (5.25 MB per server, page says 2.6 MB) not opened here, so the chapter was not read.
- **Common Poisonous Landscape Plant Species in Florida** (University of Florida IFAS Extension (Environmental Horticulture); Original publication date February 2025). Licence: see quote; 8 MB. Current guide to common ornamentals toxic to children, pets and livestock; Southeast focus. Companions: EP631 (weeds, 2022) and VM247 (toxic plants for horse owners, January 2023), same licence.
- **Don't Eat Those Wild Mushrooms ...unless you know what you are doing!** (University of Kentucky Cooperative Extension Service (Plant Pathology and Forestry); February 2016). Licence: see quote; 1 MB; **sharing terms not stated**. 5-page introduction to mushroom poisoning risk, including the deadly Amanitas (destroying angel, death cap).
- **Guide to Plants of Kentucky Potentially Poisonous to Livestock** (University of Kentucky Cooperative Extension Service; Minor Revision, publication date April 22, 2022). Licence: see quote; 23 MB; **sharing terms not stated**. Illustrated eastern-US guide to pasture and ornamental plants poisonous to livestock; confirm the notice when the file is fetched.
- **Plants Poisonous to Livestock in the Western States** (USDA Agricultural Research Service, Poisonous Plant Research Laboratory, Logan, Utah; Revised April 2011 (title page)). Licence: see quote; 4 MB. Current federal reference on 30+ western range plants: signs of poisoning in cattle, sheep and horses, and prevention. The ARS page works today (it carries a 'Website Update in Progress' banner).
- **Poisonous Plants and Work (NIOSH Outdoor Workers)** (CDC National Institute for Occupational Safety and Health; Last reviewed October 1, 2026). Licence: see quote. People side: recognising poison ivy, oak and sumac and first aid for skin exposure; does not cover eating toxic plants.
- **The Green-Spore Poison Parasol Mushroom, Chlorophyllum molybdites** (University of Florida IFAS Extension (Plant Pathology); Original publication date January 2016; reviewed February 2019; 'Reviewed: 04/2025'). Licence: see quote; 2 MB. Open-licence sheet on a poisonous mushroom common in lawns; one species only.
- **Wild Mushrooms** (Ohio State University Extension; Mar 04, 2014 (revision of a 1996 original)). Licence: see quote; **sharing terms not stated**. Names Ohio's dangerous groups (Amanita incl. destroying angel, false morels, Jack-O-Lantern, green-spored Lepiota); no symptoms section.
- **Big Game from Hunt to Home** (Oregon State University Extension, Washington State University Extension and University of Idaho Extension (Pacific Northwest Extension); Revised August 2022, Reviewed 2023). Licence: see quote; 1 MB; **sharing terms not stated**. Most complete free field-to-freezer guide found (field dressing, cooling, transport, aging, butchering, disease cautions) for deer, elk, moose and bear; 14 pages; ask OSU before sharing.
- **Care and Handling of Deer from Field to Table** (K-State Research and Extension, Kansas State University; November 2010). Licence: see quote; 0 MB. Short, reusable field-to-table deer handling sheet (adapted from NDSU's pocket guide).
- **Wild Side of the Menu No. 2: Field to Freezer** (NDSU Extension (North Dakota State University); September 2003; reviewed November 2017; 'FN125 (Reviewed Aug. 2022)'). Licence: see quote; 1 MB; **sharing terms not stated**. Handling game from harvest through processing; companions FN124 (care and cookery) and FN155 (preserving game meats).
- **Alaska wild berry fact sheets (14 species, e.g., Wild Strawberries)** (University of Alaska Fairbanks Cooperative Extension Service; FNH-00105 'Revised May 2021'; the other 13 sheets not checked one by one). Licence: see quote; 0 MB; **sharing terms not stated**. Free species sheets for Alaska's main wild berries (identification, harvest, use); no comprehensive free Alaska edible/poisonous plant guide found.
- **Culturally and economically important nontimber forest products of northern Maine** (USDA Forest Service, Northern Research Station; 2010). Licence: see quote; 3 MB. Northeast background: profiles of 30 gathered products (e.g., fiddleheads, blueberries, highbush cranberry); ethnobotany, not an identification guide.
- **Forgotten Foods: Introduction to Wild Edible Plants** (Mississippi State University Extension Service; Copyright 2026 (POD-01-26; PDF uploaded February 2026)). Licence: see quote; 0 MB. Only current reusable extension wild-edibles guide found (Southeast; 25-species table, look-alike warnings). 4 pages, no ID photos, and it suggests a skin 'touch test' that BASTION must not present as a safety check.
- **Special forest products: species information guide for the Pacific Northwest** (USDA Forest Service, Pacific Northwest Research Station; 2001). Licence: see quote; 19 MB. 169-page reference on 60+ Pacific Northwest plants and fungi including edible fungi, with harvest and use notes; 2001 and market-oriented, not a field ID guide.

### Transport & navigation

- **Farm Fuel Storage and Handling** (Alberta Agriculture and Rural Development (Government of Alberta); Manual September 2008 (Agdex 769-1); combined PDF published to the web Feb 26, 2015, reviewed Mar 6, 2015). Licence: see quote; 2 MB; **sharing terms not stated**. Only government text found with storage life: gasoline 'at least 6 months' if kept nearly full and cool, diesel '6-12 months' clean, cool and dry, longer with stabilisers and biocides; also tanks, siting, spills. Alberta codes.
- **Maine Farm Safety Program: Farm Fuel Safety** (University of Maine Cooperative Extension; '© 2002, 2020' (file updated 2020)). Licence: see quote; 0 MB; **sharing terms not stated**. Fire and static safety for gasoline, diesel and LP-gas, containers and above-ground tanks; no storage-life or stabiliser advice.
- **Reducing the Risk of Groundwater Contamination by Improving Petroleum Product Storage** (University of Missouri Extension; Originally published September 2017; reviewed March 2026). Licence: see quote; **sharing terms not stated**. Farmstead fuel tank siting, installation, leak detection, spills and closure; no storage-life advice. Permission covers printing, not digital copies.
- **Gas and Oil Engines, Simply Explained: An Elementary Instruction Book for Amateurs and Engine Attendants (Walter C. Runciman)** (Project Gutenberg ebook #27286; PG release 2008-11-17 (PG's auto-generated summary gives 1905)). Public domain in the USA. Public-domain small-engine primer.
- **Motor-Car Principles: The Gasoline Automobile (Roger B. Whitman)** (Project Gutenberg ebook #70194 (imprint: D. Appleton, 1907, copyright 1909, pubdate 1910); 1909/1910 printing per PG record; PG release 2023-03-03). Public domain in the USA. Public-domain early-automobile principles text.
- **TM 9-8000 Principles of Automotive Vehicles** (Headquarters, Department of the Army; 25 October 1985, with Change 1 dated 14 November 1988; supersedes TM 9-8000 of 27 January 1956; everyspec status 'Active'). US government work; no distribution statement printed; 18 MB. Current edition of a federal manual distributed through the GPO depository system; mirror copy needed because the Army host is login-only.
- **iFixit repair guides (Kiwix ZIM ifixit_en_all_2025-12)** (iFixit; Kiwix capture 2025-12-21). CC BY-NC-SA 3.0; 3571 MB. Step-by-step repairs for cars, small engines, bicycles, tools and electronics.

## Needs the publisher's permission first (free, by email)

These would come in if the publisher says yes. Asking means sending an email on the owner's behalf: the owner decides.

- **Where There Is No Doctor: a village health care handbook** (Hesperian Health Guides; Revised English edition May 1992; updated twenty-second printing March 2025 (first ebook edition May 2013)): "At this time, please contact Hesperian for written permission to use our materials in any digital format."
- **Where There Is No Dentist** (Hesperian Health Guides; Updated edition 2025 (twenty-second printing July 2025; first English edition November 1983)): "At this time, please contact Hesperian for written permission to use our materials in any digital format."
- **A Book for Midwives** (Hesperian Health Guides; Updated ninth printing July 2026 (copyright 2004)): "At this time, please contact Hesperian for written permission to use our materials in any digital format."
- **Disabled Village Children** (Hesperian Health Guides; Thirteenth updated printing March 2025 (first English edition 1987)): "At this time, please contact Hesperian for written permission to use our materials in any digital format."
- **Helping Health Workers Learn** (Hesperian Health Guides; Second edition June 2026 (first edition January 1982)): "At this time, please contact Hesperian for written permission to use our materials in any digital format."
- **Clinical guidelines - Diagnosis and treatment manual** (Médecins Sans Frontières; June 2025 edition (ISBN 978-2-37585-284-2); online version last updated November 2026; MSF says the PDF has not been updated): "All rights reserved for all countries. No reproduction, translation and adaptation may be done without the prior permission of the Copyright owner."
- **Essential drugs - practical guidelines** (Médecins Sans Frontières; January 2026 (online version last updated November 2026)): "All rights reserved for all countries. No reproduction, translation and adaptation may be done without the prior permission of the Copyright owner."
- **IFRC International First Aid, Resuscitation and Education Guidelines** (International Federation of Red Cross and Red Crescent Societies (IFRC); 2025 edition listed by IFRC (document page /media/78476, about 5.97 MB per search listing); previous edition 2020): "Copies of all or part of this study may be made for non-commercial use, providing the source is acknowledged."
- **The Sphere Handbook: Humanitarian Charter and Minimum Standards in Humanitarian Response** (Sphere Association; Fourth edition 2018 (current; Sphere's 2026-2028 revision is under way, new edition expected 2028)): "This material is copyrighted but may be reproduced without fee for educational purposes, including for training, research and programme activities, provided that the copyright holder is acknowledged. It is not intended f"
- **Compendium of Sanitation Systems and Technologies** (Eawag (Swiss Federal Institute of Aquatic Science and Technology); 2nd revised edition (2014 per the SuSanA library entry; Eawag's page gives no year)): "The Compendium can be downloaded for free."
- **Instruction Manual for Braille Transcribing, Unified English Braille Edition (with Drills Reproduced in Braille)** (National Library Service for the Blind and Print Disabled, Library of Congress; prepared and hosted by the National Federation of the Blind under NLS contract; UEB Edition, 2015 (preface January 2015); lessons re-uploaded through 2024-12-18 (revision log)): "No copyright or permission notice in the title page or front matter. NFB page: "Necessary instructional materials may be downloaded for free from the NFB.""

## Staying out

### exclude-not-shareable

- **European Resuscitation Council Guidelines 2025** (European Resuscitation Council (published by Elsevier in Resuscitation)): Free to read, but no open licence; copyright notice reserves all rights.
- **2025 International Liaison Committee on Resuscitation Consensus on Science With Treatment Recommendations (CoSTR)** (ILCOR (with American Heart Association and European Resuscitation Council)): Copyrighted, no permission to pass copies on found.
- **National Model EMS Clinical Guidelines** (National Association of State EMS Officials (NASEMSO)): Free download but no permission to redistribute, and it embeds licensed third-party material; ask NASEMSO if wanted.
- **Wilderness Medical Society Clinical Practice Guidelines (series)** (Wilderness Medical Society (journal Wilderness & Environmental Medicine, SAGE)): Readable without WMS membership, but no open licence found for any guideline.
- **STOP THE BLEED materials (Save a Life booklet; ACS Stop the Bleed course)** (American College of Surgeons): ACS forbids reproducing, storing or hosting its content without written permission.
- **DermNet** (DermNet (New Zealand)): Text is not openly licensed (gaps.json assumed CC BY-NC-ND for text); no offline copy exists and harvesting is forbidden.
- **Avalanche Encyclopedia (avalanche.org)** (Avalanche.org (American Avalanche Association with the USFS National Avalanche Center)): No licence stated and all content is marked copyright.
- **Psychological first aid: Guide for field workers** (World Health Organization, War Trauma Foundation and World Vision International): Older WHO publication under 'All rights reserved'; even non-commercial distribution needs WHO permission.
- **Tillers International Tech Guides (23 guides: ox yokes, draft estimation, implements, scythe forging, etc.)** (Tillers International): Free to read, but all rights reserved.
- **Battery University** (Cadex Electronics Inc.): Free to read, but storing or reproducing it needs Cadex's permission.
- **NFPA 211, Standard for Chimneys, Fireplaces, Vents, and Solid Fuel-Burning Appliances** (National Fire Protection Association): Read-only online access; no offline copy or redistribution allowed.
- **Merck Veterinary Manual (MSD Veterinary Manual outside North America)** (Merck & Co., Inc.): Free to read online; all rights reserved.
- **CVM animal husbandry books (Raising Healthy Cattle, Goats, Pigs, Poultry, Rabbits, Sheep, Horses, Fish, Honey Bees; Drugs and Their Usage; Zoonoses; Slaughter and the Preservation of Meat; Disease and Parasite Prevention)** (Christian Veterinary Mission (CVM)): Free download, but all rights reserved (checked by Claude on the full PDF, 2026-12-03); permission would have to be asked at vetbooks@cvm.org.
- **A manual for the primary animal health care worker** (Food and Agriculture Organization of the United Nations (FAO)): Free to read online, but FAO reserves all rights.
- **Meat Goat Production Handbook** (Langston University, E. (Kika) de la Garza American Institute for Goat Research): Comprehensive land-grant goat handbook with herd health, but sold in print only, so not free.
- **Using Alaska's Wild Berries & Other Wild Edibles** (University of Alaska Fairbanks Cooperative Extension Service): The fuller Alaska wild-edibles book is sold, not free.
- **National Center for Home Food Preservation (website and its own guidance pages)** (University of Georgia, College of Family and Consumer Sciences): Still online and still hosts the USDA guide, but 'There has not been funding of the National Center since 2015 for any new projects or dedicated staffing'; its own pages are all rights reserved, so mirror only the USDA guide.
- **So Easy to Preserve** (University of Georgia Cooperative Extension): Sold book, not free.
- **LibreTexts K12 and Chemistry libraries (Kiwix libretexts.org_en_k12, libretexts.org_en_chem)** (LibreTexts (collected from many authors)): CK-12 terms forbid aggregators from redistributing offline, and that is what BASTION would do.
- **The Rules of Unified English Braille, Third Edition 2024** (International Council on English Braille (ICEB)): Personal use only; the official current braille code cannot be passed on without ICEB's permission.
- **Beyond Intractability knowledge base** (The Beyond Intractability Project (Conflict Information Consortium)): Reproduction needs written permission.

### exclude-unclear

- **2025 American Heart Association Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care** (American Heart Association): Terms could not be read from AHA's own sites; no evidence of any open licence.
- **Ready, Set, Go! Your Personal Wildfire Action Guide (National Action Guide)** (International Association of Fire Chiefs (IAFC)): Free and meant to be handed out, but no written permission to redistribute; ask RSG@iafc.org.
- **Practical Action technical briefs (Practical Answers series)** (Practical Action Publishing (Practical Action, UK registered charity 247257)): Free to download but no licence on the briefs; the publisher reserves all rights and routes reuse through a permissions service.
- **Solar Cooking Wiki (Solar Cookers International)** (Solar Cookers International (hosted on Fandom)): Licence could not be read from the publisher's site today and no offline copy exists.
- **CD3WD Project document collection (Kiwix ZIM cd3wdproject.org_en_all_2026-11)** (CD3WD Project (volunteer revival of Alex Weir's collection)): An offline copy exists, but the project states no licence and the documents belong to many rights holders, some of whom reserve all rights.
- **How to Run a Lathe (South Bend Lathe Works), 1934 printing** (South Bend Lathe Works; copy hosted by Internet Archive (uploaded 2021-08-14)): Public-domain status depends on a copyright non-renewal we could not verify; the two Gutenberg lathe texts below are clean substitutes.
- **Construction Mechanic Basic (NAVEDTRA 14264A; vol. 2 NAVEDTRA 14273) and Construction Mechanic Advanced (NAVEDTRA 14050A)** (US Navy (NETPDTC)): Current editions not found on any public host and their distribution statement could not be read.
- **Engineman rate training manual (Navy)** (US Navy): Latest edition not identified; only outdated editions are publicly available.
- **LibreTexts libraries: math, stats, phys, bio, med, geo, eng, workforce (Kiwix libretexts.org_en_*)** (LibreTexts (collected from many authors)): Whole-library ZIMs mix open, non-commercial, undeclared and permission-only pages; only individual books with a clean CC licence could be taken, book by book.
- **Encyclopédie de l'environnement (English edition)** (Université Grenoble Alpes): Text may be shared non-commercially and unchanged, but the ZIM includes permission-only figures and the notice contradicts itself.
- **ICRC IHL Databases: treaty texts (Geneva Conventions and Additional Protocols)** (International Committee of the Red Cross): Redistribution in a library may count as 'publication'; not needed, since the US Army 2024 supplement carries the same treaties.
- **Khan Academy (Kiwix khanacademy_en_all)** (Khan Academy): Partner videos are outside the CC licence, and the terms could not be read; also too large for a phone.

### paid

- **FIRESCOPE Field Operations Guide (FOG), ICS 420-1** (FIRESCOPE (California Governor's Office of Emergency Services)): Current edition is only sold in print or available inside an app; no free file to keep.

### exclude-outdated

- **Beef / Lamb / Pork Slaughtering, Cutting, Preserving, and Cooking on the Farm (USDA Farmers' Bulletins 2263, 2264, 2265)** (US Department of Agriculture): Latest federal home-slaughter manuals are 1977-83; curing and food-safety advice predates current FSIS guidance; only non-issuer copies found.
- **Don't Pick Poison When Gathering Mushrooms for Food in Michigan** (Michigan State University Extension): 2002 bulletin; search results describe the archive copy as not for current recommendations; could not be opened today.

### not-found

- **Farm Blacksmithing (J. M. Drew)** (Project Gutenberg (not held)): Not on gutenberg.org.
- **Modern Blacksmithing, Rational Horse Shoeing and Wagon Making (J. G. Holmstrom)** (Project Gutenberg (not held)): Not on gutenberg.org.
- **Forge-Practice (John Lord Bacon)** (Project Gutenberg (not held)): Not on gutenberg.org.
- **The Practice of Typography (Theodore Low De Vinne)** (Project Gutenberg (not held)): Not on gutenberg.org.
- **Free government/extension lay veterinary handbook with diagnoses and drug doses for cattle, sheep, goats, pigs, poultry and horses** (None): None found. FAO's 1994 'Manual for the primary animal health care worker' is 'All rights reserved'; the Winrock/USAID Sheep and Goat Health Handbooks could not be reached (pdf.usaid.gov did not resolve); extension sheets leave doses to a veterinarian and the drug label.
- **Comprehensive free government/extension edible wild plant identification guides for the West, Midwest, Northeast and Alaska** (None): Not found. Only thin items: USDA Indigenous Food Sovereignty Initiative regional plant lists (one-page posters, 2022, no ID or look-alike warnings), a Mt. Baker-Snoqualmie NF berry handout, county extension pages; regional field guides are commercial.
- **US federal guide to home or farm storage life of gasoline and diesel (stabilisers, containers)** (None): None found. The earlier list already has NREL's Biodiesel Handling and Use Guide (6th ed., 2023) for diesel storage stability; EPA, OSHA and USFA pages were not checked one by one; DOE's ethanol-blend handbook (February 2016) is for fuelling sites.
- **USDA FSIS consumer guidance on handling wild game** (USDA Food Safety and Inspection Service): fsis.usda.gov returned HTTP 403 to automated fetch today, as in the earlier pass; no federal field-dressing guide verified.

## Fable's gaps, after this pass

Of the 143 gaps in Fable's map: 59 are filled by a source above; 8 are covered by a chosen collection that Fable named for them; 15 need nothing more (Fable's own note); 21 are government sources whose site was down or refused during the research, to re-check at download; **40 are still open**:

- G001 **Emergency & trauma care / First aid basics & CPR / CPR and AED**: No free, current government-authored CPR/AED guideline. US guidance is the American Heart Association's (2025 guidelines); MedlinePlus's CPR articles are A.D.A.M. copyright; the NHS 'First aid' page now redirects to St John Ambulance; CDC p
- G002 **Emergency & trauma care / First aid basics & CPR / Lay first-aid manual**: FEMA 'You Are the Help Until Help Arrives' could not be found: community.fema.gov does not resolve and ready.gov/until-help-arrives is 404; DHS's Stop the Bleed page is archived (last updated 04/21/2025) and has no manual. CERT Basic Traini
- G003 **Emergency & trauma care / Prolonged field care / Lay medical guide for days without a doctor**: The UK Ship Captain's Medical Guide is now the 24th edition (MIN 718, published 20 December 2024) and is sold by TSO, not free; only the withdrawn 22nd edition is free under OGL. US 'The Ship's Medicine Chest and Medical Aid at Sea' (USPHS)
- G004 **Emergency & trauma care / Triage, casualty movement & evacuation / Civil EMS protocols and field triage**: National Model EMS Clinical Guidelines are NASEMSO's (an association) though federally funded; ems.gov and nasemso.org refused automated access so version/date/licence are unverified. The 2021 National Guideline for the Field Triage of Inju
- G005 **Emergency & trauma care / Pediatric & special populations in emergencies / Pediatric trauma and obstetrics CPGs**: The JTS index has no pediatric trauma, obstetric, anaphylaxis, rabies/animal-bite, chemical-burn or electrical-injury CPG (hints listed a Pediatric Trauma CPG: not on the index today). WHO children's books (Pocket Book 2013, ETAT 2016) are 
- G011 **Medicine without doctors / Dentistry & oral health**: No current free government guide teaches a lone non-dentist to diagnose toothache, drain an abscess, place a temporary filling or extract a tooth. NIDCR is prevention only; Army TC 8-20-1 (2017) is for dental assistants; ATP 4-02.19 Dental 
- G012 **Medicine without doctors / Pregnancy, childbirth, midwifery & newborn care**: WHO guides assume a trained midwife and a facility. No government text is written for an untrained birth attendant at home.
- G014 **Medicine without doctors / Chronic disease management (diabetes, hypertension, asthma, epilepsy, heart)**: No government source addresses managing insulin-dependent diabetes, epilepsy or heart failure once the drug supply ends; all guidance assumes continuing supply. No VA/DoD guideline exists for epilepsy or heart failure.
- G015 **Medicine without doctors / Medicinal plants & supplements (government sources only)**: Government sources (NCCIH, ODS, Forest Service) say what evidence exists and what is unsafe; none gives identification-to-preparation-to-dose instructions for medicinal plants. WHO's 'Monographs on selected medicinal plants' (vols 1-4, 1999
- G016 **Medicine without doctors / Eye, ear, skin**: No verified free government field text on skin infections and infestations for non-specialists. Borden 'Military Dermatology' (1994) appears in the Borden series list but no download link was confirmed (site's TLS certificate failed for my 
- G020 **Medicine without doctors / Remote medicine (Antarctic, wilderness)**: No public government Antarctic or expedition medical manual was found or checked.
- G021 **Public health, water & sanitation / Humanitarian minimum standards (water quantities, shelter space, camp layout)**: The standard reference, the Sphere Handbook (2018), is published by a non-government association. Government-body substitutes exist only in part: UNHCR's Emergency Handbook entry is marked 'outdated and under revision' and both UNHCR items 
- G024 **Public health, water & sanitation / Hygiene & handwashing, soap**: No government source found for making soap, or for low-water handwashing devices (tippy tap) beyond a CDC poster section that was not opened.
- G030 **Hazards & disasters / Community response (CERT, ICS/NIMS, damage assessment, light search & rescue) / Search and rescue markings and field guides**: FEMA's US&R page (last updated October 28, 2026) links no US&R Field Operations Guide or structure-marking document; the USFA ICS Field Operations Guide and FEMA ICS Resource Center could not be reached (training.fema.gov HTTP 522).
- G033 **CBRN & hazardous materials / Expedient fallout shelters, radiation meters & long-term post-attack survival / Legacy civil-defense publications**: FEMA/DCPA civil-defense publications (H-20 'Protection in the Nuclear Age', H-14 'In Time of Emergency', CPG 2-17 radiological defense, TR-87 shelter standards, FEMA 160 'Recovery from Nuclear Attack') were not found on fema.gov, training.f
- G034 **CBRN & hazardous materials / Chemical agents & toxic industrial chemicals / USAMRICD handbooks**: USAMRICD 'Medical Management of Chemical Casualties Handbook' (5th ed., 2014 per a Borden citation) and 'Field Management of Chemical Casualties Handbook' have no download link on usamricd.health.mil (Products and Training pages show none).
- G040 **Transport & navigation / Celestial & marine navigation / Nautical Almanac**: The Nautical Almanac and Air Almanac are sold through the Government Publishing Office; USNO's site mentions no free PDF. Without an almanac for the year, sextant sights cannot be reduced.
- G044 **Survival & fieldcraft / Environments / sea survival; Seamanship**: USCG Boat Crew Handbooks (BCH 16114.2/.3/.4) have no reachable official download page; uscg.mil sites refuse automated requests. Edition (December 2017) rests on a USCG bulletin and Auxiliary mirrors.
- G064 **Shelter, construction & civil works / Emergency & transitional shelter; repairs after disaster**: Government/intergovernmental coverage is thin on construction detail: the UNHCR handbook entry is marked outdated and under revision, and the minimum standards it cites are Sphere's (non-government). The IFRC/Oxfam 'Plastic Sheeting' guide 
- G067 **Shelter, construction & civil works / Plumbing, pipefitting & building water supply**: No free model plumbing code: UFC 3-420-01 amends the International Plumbing Code, which is not free. Practical free coverage = Army TM 3-34.70, HUD Rehab Guide vol. 8, Healthy Housing Reference Manual, Peace Corps R-29.
- G072 **Energy & power / Batteries & energy storage / Lithium (LiFePO4) care and battery reconditioning**: Government material covers lithium fire safety only. Nothing found on charging profiles or care of LiFePO4 banks, nor on reconditioning lead-acid batteries. The lead-acid primer is from 1995.
- G074 **Energy & power / The grid & restarting utilities (basics) / Black start and restoration**: No public government how-to on restarting a grid found; the DOE primer explains structure only and was not opened (over 5 MB).
- G079 **Electronics, radio & computing / Emergency & amateur radio operating / Band plans and amateur operating practice**: Part 97 gives the legal bands only. Band plans and operating practice are ARRL (copyrighted). CISA's AUXFOG is no longer on its guides page. FCC service pages return 403.
- G084 **Electronics, radio & computing / Lightning/EMP protection of electronics (physical) / Protecting home electronics from lightning**: NWS lightning pages cover people, not equipment. Detailed protection is in MIL-HDBK-419A (1987, official index not reached) and the UFC criteria (not readable without a browser).
- G099 **Weather, climate & earth / Marine & mountain weather**: No dedicated government mountain-weather handbook found; the NWS marine page is forecast products and service notices, not a textbook. NOAA SciJinks (scijinks.gov) no longer resolves.
- G102 **Weather, climate & earth / Post-catastrophe climate (nuclear winter, volcanic winter, impact)**: Only 1980s US government documents found (GAO 1986; a DOE-laboratory paper of about 1987); OTA 1979 has no confirmed .gov host; no current government assessment of nuclear winter, nothing found on impact winter or on farming through multi-y
- G103 **Weather, climate & earth / Ecology, forests, wildlife & natural-resource stewardship**: FEIS has moved to feis-crs.org (not .gov) with no bulk download seen; the PLANTS download list was unread; Agriculture Handbook 519 was not located; no wildlife-management handbook was verified.
- G108 **Governance, law, security & community / Camp & settlement management for displaced people**: Minimum humanitarian standards are set by a non-government body.
- G110 **Governance, law, security & community / Policing, de-escalation & use of force**: Could not verify: FBI Law Enforcement Bulletin crisis-negotiation articles (leb.fbi.gov 403), DHS use-of-force policy, NIJ publications, the DOJ/HHS 2023 guidance on emergency responses to people with behavioural-health disabilities (seen i
- G114 **Governance, law, security & community / Vital records, census, land records & surveying of property**: No government how-to for a county recorder / register of deeds, or for marriage registration, was looked for or found.
- G122 **Emergency & trauma care / Specialist references / Venomous animals worldwide**: AFPMB Living Hazards Database could not be found: the AFPMB site's home page now links to the WHO Snakebite Information and Data Platform (an online tool), and the old afpmb.org country pages are cited only in older reports.
- G123 **Emergency & trauma care / Specialist references / Army pocket cards (Graphic Training Aids)**: Army GTAs (e.g. GTA 08-05-062, listed on armypubs as 'Health Threat Information and Countermeasures: Army Guide to Staying Healthy', active) are indexed at https://armypubs.army.mil/ProductMaps/PubForm/GTA.aspx, but the files are only on th
- G124 **Emergency & trauma care / Specialist references / TCCC card and medic handbooks**: Not checked, or no official free host found in this pass: DD Form 1380 TCCC Card (the DoD forms site refused the request), Deployed Medicine app and its offline downloads (site needs a full browser), Ranger Medic Handbook, Pararescue Medica
- G125 **Hazards & disasters / Specialist references / Disaster assessment pocket guide**: USAID/OFDA 'Field Operations Guide for Disaster Assessment and Response' v4.0 (September 2005) has no live agency host. A library catalogue gives GPO's permanent link https://purl.fdlp.gov/GPO/LPS78325, which still answers (HTTP 200), but I
- G126 **Hazards & disasters / Specialist references / Shelter operations, shoring, incident field guide**: FEMA 'Shelter Field Guide' (P-785) was not found on fema.gov (only course announcements that use it). The USACE US&R Structures Specialist FOG and Shoring Operations Guide were not found on a government site. NWCG 'Wildland Fire Incident Ma
- G127 **Transport & navigation / Specialist references / Tides, almanac and online calculators**: GAP: online-only tools with no official offline form found: USNO Data Services (sun/moon tables, celestial navigation data - web forms), the NOAA WMM online calculator, AFDC's interactive fuel tool. NOAA's tide predictions page offers only 
- G129 **Food & agriculture / Specialist references / Crop suitability (Ecocrop)**: GAP: online-only. FAO Ecocrop now lives as a JavaScript page inside FAO's GAEZ portal (gaez.fao.org/pages/ecocrop, title 'ECOCROP'); no downloadable data set was seen.
- G130 **Food & agriculture / Specialist references / Germplasm (GRIN-Global)**: GAP: online-only. npgsweb.ars-grin.gov returned HTTP 503 on 2026-12-03; it is a query tool with no bulk offline form known.
- G137 **Materials & manufacturing / Specialist references / Navy technical manuals**: No public official host found or known for Naval Ships' Technical Manual chapters (welding, wire rope and rigging, batteries).
- G140 **Energy & power / Specialist references / Steam tables**: No offline government steam table confirmed. NISTIR 5078 was not found at the guessed nist.gov URL (404); the NIST Chemistry WebBook fluid properties are GAP: online-only.

Re-check at download (government source exists but its site did not answer the research):

- G006 Emergency & trauma care / Heat, cold, altitude, drowning, lightning / Lightning first aid, drowning rescue technique, cold-water survival
- G007 Emergency & trauma care / Bites, stings, envenomation, poisoning / Poison first aid and marine envenomation
- G013 Medicine without doctors / Pharmacy: drugs, dosing, antibiotics, shelf life, essential medicines
- G019 Medicine without doctors / Elder care, disability, palliative care
- G026 Public health, water & sanitation / Water science (hydrology, water quality testing)
- G029 Hazards & disasters / Landslides & avalanches / Avalanches
- G031 Hazards & disasters / Wildfire (evacuation, home defense, smoke) / Homeowner evacuation checklist
- G032 Hazards & disasters / Earthquakes and Volcanoes / USGS web pages
- G035 CBRN & hazardous materials / Biological threats & pandemics / CDC bioterrorism agent pages
- G036 CBRN & hazardous materials / Decontamination & personal protection (masks, respirators) / Improvised respiratory protection for the public
- G045 Survival & fieldcraft / Lost person, signalling & search and rescue
- G052 Food & agriculture / Emergency food supplies & rationing
- G071 Energy & power / Wood heat, firewood & charcoal / Stove installation, chimneys, creosote
- G082 Electronics, radio & computing / Preserving digital data & media longevity / Flash, SSD, hard disk and tape life
- G083 Electronics, radio & computing / Cybersecurity & information security basics / Small-organisation guide
- G098 Science, mathematics & education / Teaching methods, child development & running a school
- G109 Governance, law, security & community / Community security & defence (guard, patrol, observation, physical security, firearms safety)
- G111 Governance, law, security & community / Conflict resolution, negotiation & mediation
- G128 Public health, water & sanitation / Specialist references / Water, sanitation and laboratory job aids
- G133 Food & agriculture / Specialist references / Older USDA handbooks
- G138 Electronics, radio & computing / Specialist references / ITU handbooks and propagation
