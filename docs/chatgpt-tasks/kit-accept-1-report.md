# kit-accept-1 report

This task accepted the audited batches into the kit: 12 Lane E batches and Claude's kit-8, kit-9 and kit-10 helper
batches. It also replaced the third-party ATP 6-02.53 file with the official armypubs original. The safety audits
`staged-kit-audit-1` and `kit-audit-2` covered every file accepted here.

**Result:**

- **122 files accepted** into the kit, 277,059,759 bytes: 92 from Lane E and 30 from Claude's helpers.
- **ATP 6-02.53 swapped** for the official copy.
- **4 new trims** applied. The 3 existing trims were re-run and came out byte-identical.
- **Kit verify:** 0 missing, 267 verified, 0 mismatched, 0 unknown, 0 unverified, 0 unreadable.
- **Kit tests:** 7 of 7 pass.

**Skipped:**

- One Lane E file that duplicates a document already in the kit.
- The pistol TC 3-23.35, still held for its text layer.

The kit files live only in the main checkout's git-ignored `tools/kit/docs/`. Trim outputs are in `tools/kit/out/`. This
branch commits only `tools/kit/sources.json`, `android/app/src/main/assets/library/historic.json` and this report.

## Branch and merges

- **Base.** The worktree began at the repository's initial commit. I fast-forwarded it to `claude/hello-e9r4rq`
  (`8caf49d`, the main checkout's branch) before merging.
- **The Lane E branches were not chained.** Each `chatgpt/kit-N` is one commit on a main-line commit. Merging
  `chatgpt/kit-19` alone would have brought in only kit-19. So I merged all 14 branches in queue order, one merge commit
  each: kit-21, kit-8, kit-9, kit-10, kit-11, kit-11b, kit-12, kit-13, kit-14, kit-15, kit-16, kit-17, kit-18, kit-19.
  - Three of these branches carry only a report: kit-10 (Lane E declined), kit-11b (Lane E declined) and kit-16 (its
    pins were left for intake).
- **Excluded:** `chatgpt/kit-22`, `kit-23` and `kit-24` were not merged. Their commits `8d1157b`, `dcb7c0f` and
  `daefd43` are not in this branch.
- **Conflict resolution.** Every `sources.json` conflict was resolved as HEAD plus the entries the batch added. No
  branch changed or removed an existing entry. Each resolved file contains the branch's own text unchanged, except
  for the one skipped entry below.

## Files accepted, per batch

Every file was hashed in staging and compared with its pinned SHA-256. It was then copied to `<kit path>.partial`,
hashed again, renamed into place and hashed a third time. All 122 matched at every step (**tested on PC**).

| Batch | Category | Files | OWN / REFERENCE | Bytes |
| --- | --- | ---: | --- | ---: |
| kit-21 | Free replacements for rights-held works | 7 | 5 / 2 | 13,990,457 |
| kit-8 | Firearms (Lane E: safe storage, Idaho hunter education) | 2 | 2 / 0 | 2,606,535 |
| kit-9 | Trapping (Lane E: law, coexistence) | 6 | 6 / 0 | 553,797 |
| kit-11 | Defensive biological: infection prevention, outbreaks | 4 | 1 / 3 | 1,746,823 |
| kit-12 | Health gaps | 4 | 3 / 1 | 7,911,193 |
| kit-13 | Water | 3 | 1 / 2 | 2,157,663 |
| kit-14 | Trades | 10 | 9 / 1 | 14,890,595 |
| kit-15 | Beekeeping, food storage, winter | 6 | 3 / 3 | 13,467,887 |
| kit-16 | Education and civics (all `historic`) | 11 | 0 / 11 | 21,626,430 |
| kit-17 | Replacing weak or outdated topics | 13 | 0 / 13 | 9,492,910 |
| kit-18 | Language | 3 | 0 / 3 | 3,133,512 |
| kit-19 | Topics never sourced before (23 of 24 staged) | 23 | 0 / 23 | 10,216,268 |
| kit-8-claude | Firearms: TC 3-22.9 | 1 | 1 / 0 | 14,328,641 |
| kit-9-claude | Trapping: AFWA BMPs, USDA APHIS | 27 | 4 / 23 | 79,986,705 |
| kit-10-claude | Tactical: TC 3-21.75, ATP 3-21.8 | 2 | 2 / 0 | 80,950,343 |
| **Total** | | **122** | **37 / 85** | **277,059,759** |

**Per category:**

| Category | Bytes |
| --- | ---: |
| Firearms | 16,935,176 |
| Trapping | 80,540,502 |
| Tactical | 80,950,343 |
| Infection prevention | 1,746,823 |
| Health | 7,911,193 |
| Water | 2,157,663 |
| Trades | 14,890,595 |
| Beekeeping and food storage | 13,467,887 |
| Education and civics | 21,626,430 |
| Updated topics | 9,492,910 |
| Language | 3,133,512 |
| New topics | 10,216,268 |
| Free replacements | 13,990,457 |

### Lane E historic pins added at intake (15)

Lane E kept the manifest entries for its `historic` files in each batch's
`.review-<batch>/staged-sources.json`. Adding them changes the Android historic list, which is an intake step. This
commit adds them with Lane E's provenance unchanged:

- **kit-14 (3):** `USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946.pdf`,
  `NPS-Museum-Handbook-Leather-and-Skin-Care-Appendix-S.pdf`, `reference/Frank-West-How-to-Repair-Shoes-1912.pdf`.
- **kit-16 (11):** `reference/Federalist-1-10.md` through `reference/Federalist-81-85.md`, plus
  `reference/Rays-Practical-Arithmetic-1885.pdf` and `reference/Roberts-Rules-1915-Constitution-Society.pdf`.
- **kit-19 (1):** `reference/USDA-Historic-Root-Cellar-Storage-Bulletin-119-1966.pdf`.

**One schema fix.** kit-16 recorded `edition` as free text. The schema requires `YYYY[-MM[-DD]]`.

| Document | `edition` | Where the detail went |
| --- | --- | --- |
| Federalist | `1788` | The title gains "(essays of 1787–1788)". |
| Ray's Arithmetic | `1885` | The title already names the Third Book. |
| Robert's Rules | `1915` | The title already reads "(1915 version, 1996 Constitution Society adaptation)". |

`historic.json` gains these 15 file names. I regenerated it with `python -I tools/kit/historic_list.py`.

### Claude's helper batches (30 entries written for this task)

All 30 entries use `origin: url` and record the official URL that was downloaded. Each `licence` field is the
document's own distribution or reuse statement, word for word. The schema has no `bytes` field, so bytes are recorded
here only.

**Army doctrine.** All three are Headquarters, Department of the Army publications, and APD lists each as active.

| Kit file | Bytes | Edition | SHA-256 | Flags |
| --- | ---: | --- | --- | --- |
| `Army-TC-3-22.9-Rifle-and-Carbine-2016-C3-2019.pdf` | 14,328,641 | 2019-11-20 | `268941c0ed41e71e6aa838e39a84f54b7cde853d66f75852b95469f0f0344354` | `firearms` |
| `Army-TC-3-21.75-Warrior-Ethos-Soldier-Combat-Skills-2013.pdf` | 53,858,446 | 2013-08-13 | `cd5c89210884ec0689f366ca08d000f4028e0ac67afe42f823a0016bc060a7e9` | `tactical` |
| `Army-ATP-3-21.8-Infantry-Rifle-Platoon-and-Squad-2024-C1-2025.pdf` | 27,091,897 | 2025-06-23 | `2f8da7a0b91f42e02b3fd5cdaf818612dc9d6ce981f53fac5b009026c59b8700` | `tactical` |

- **TC 3-22.9.** The edition is the basic 13 May 2016 with Changes 1–3; C3 is dated 20 November 2019.
  - Licence, from the C3 transmittal on PDF p. 3: "DISTRIBUTION RESTRICTION: Approved for public release;
    distribution is unlimited."
  - [PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/pdf/web/ARN19927_TC_3-22x9_C3_FINAL_WEB.pdf)
- **TC 3-21.75.** Basic 13 August 2013, no changes.
  - Licence, from the cover: "DISTRIBUTION RESTRICTION. Approved for public release; distribution is unlimited."
  - [PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/pdf/web/tc3_21x75.pdf)
- **ATP 3-21.8.** 11 January 2024, incorporating Change 1 of 23 June 2025.
  - Licence, from the cover, the C1 page and the title page: "DISTRIBUTION RESTRICTION: Approved for public release;
    distribution is unlimited."
  - [PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44065-ATP_3-21.8-001-WEB-3.pdf)

**Trapping (`kit-9-claude`).**

- **AFWA documents go in `reference/`.** The publisher is the Association of Fish and Wildlife Agencies, Furbearer
  Conservation Technical Work Group. AFWA is an association, not a government body. URLs are the resolved
  `www.fishwildlife.org/application/files/...` PDFs.
  - **The Introduction's licence** is its own notice, PDF p. 2: "Copyright AFWA 2006. Document may be photocopied."
  - **The 22 species guides** carry no notice of their own. Their licence field says so and quotes the Introduction's
    notice. Treating that series notice as covering them was Claude's decision on the board, as the brief instructs.
  - **Undated guides** have `edition: null` and the flag `edition-unrecorded`.
- **USDA APHIS documents go in the docs root.** The publisher is USDA APHIS Wildlife Services. URLs are the resolved
  `www.aphis.usda.gov/sites/default/files/...` PDFs.
  - **Licence:** "No copyright, public-domain or reuse statement in the PDF. U.S. Department of Agriculture publication."
  - **Beavers** carries `third-party-figure` and `licence-unconfirmed`: it has two university co-authors and several
    credited non-USDA figures.
  - **Coyotes** carries `third-party-figure`: it reuses AFWA illustrations and graphics from the 1994 UNL Handbook.

| Kit file | Bytes | Edition | SHA-256 | Flags |
| --- | ---: | --- | --- | --- |
| `reference/AFWA-BMP-Trapping-Introduction-2022.pdf` | 727,123 | 2022 | `46866f0af908761dcf94d3cdcbbe499cd946833c08f0ea5ae9b6967a102bc436` | `trapping` |
| `reference/AFWA-BMP-Trapping-Badger-2019.pdf` | 3,337,108 | 2019 | `b57399c32c109c1d36ed6c60a6c97976ab43ac338a120992548b242695b478bc` | `trapping` |
| `reference/AFWA-BMP-Trapping-Beaver-2016.pdf` | 1,978,825 | 2016 | `9a1f990f6cb31a03cfb6bac50cb880d933094de1d852c5805487b999c812091c` | `trapping` |
| `reference/AFWA-BMP-Trapping-Bobcat-2025.pdf` | 7,677,333 | 2025 | `5cca8da6d54786bbb7852dbda433e378be06c353fd7e111b024d3115ab62a5b8` | `trapping` |
| `reference/AFWA-BMP-Trapping-Canada-Lynx.pdf` | 2,797,667 | undated | `3c34c8c5c5e52d28bacd0084796f22012315ce5a6e1448d69de9d6f57792fd78` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-Coyote-Eastern-US-2025.pdf` | 5,891,452 | 2025 | `4e0eb1a320209ee6b53969fd18dd6acb85518652f2d2213f62ff81107dc8c4fd` | `trapping` |
| `reference/AFWA-BMP-Trapping-Coyote-Western-US-2025.pdf` | 9,479,997 | 2025 | `8e31281ab56d7fd566689a7159760edf4c950a00d2441109a98ccb8df4c04f73` | `trapping` |
| `reference/AFWA-BMP-Trapping-Fisher-2014.pdf` | 5,863,227 | 2014 | `53bfa09c9cffb89e54daa14a0d9f3bc38f85e77ee8076e2ebde224a40a780b26` | `trapping` |
| `reference/AFWA-BMP-Trapping-Arctic-Fox-2020.pdf` | 638,526 | 2020 | `c224d449485989f59a7fa04cb4d1769b7ffccec6340896a612763877299a535e` | `trapping` |
| `reference/AFWA-BMP-Trapping-Gray-Fox-2020.pdf` | 2,277,110 | 2020 | `9eabee37169a0704084d682afaafe39035bc41e7a0bbbcb9d29a7a8a9d42cecf` | `trapping` |
| `reference/AFWA-BMP-Trapping-Red-Fox-2025.pdf` | 4,221,428 | 2025 | `bca5b8d9e057a6092bb837f90728e48ebde73567bdc0bdd05a3770f5432c5f3c` | `trapping` |
| `reference/AFWA-BMP-Trapping-Swift-and-Kit-Foxes.pdf` | 1,686,623 | undated | `8dff6ef801de2936b7ef8f0ef4b9e68e4b6565f1c82df099cd408bb90c80f2a1` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-American-Marten-2014.pdf` | 4,523,579 | 2014 | `9e7aae98c546446ebdbd9b8c5250c408116766a5b7737750984f7eff43d9df28` | `trapping` |
| `reference/AFWA-BMP-Trapping-Mink.pdf` | 511,175 | undated | `a0cd894af0f14527ebab4e9512aa25f0440f1dbdc47deb0887624bb4de76d276` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-Muskrat-2022.pdf` | 1,787,736 | 2022 | `a3d8d7f78daf034d5c6c849dc8d17d40cf7dd2331b40dc69e1db6544803c64da` | `trapping` |
| `reference/AFWA-BMP-Trapping-Nutria-2020.pdf` | 569,863 | 2020 | `49d9815f25d266e2d04223dbeec0431286fd1a0b12510d1cffd0c4e79fc149d5` | `trapping` |
| `reference/AFWA-BMP-Trapping-Opossum-2025.pdf` | 799,565 | 2025 | `0f04eb80c9a375602d830f5033870e0b603a0f36fff6b50a3f4f94058f155599` | `trapping` |
| `reference/AFWA-BMP-Trapping-Raccoon-2025.pdf` | 2,590,607 | 2025 | `f47577767f0e2a71c33b41b7f5e16bfe5e9d11e07ae021aa88af83940054319b` | `trapping` |
| `reference/AFWA-BMP-Trapping-Ringtail.pdf` | 588,083 | undated | `0fda8f4a348f242af849c41b13995a94e5d9ebf0f17d259e882daf39e28f09e6` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-River-Otter-2023.pdf` | 3,947,542 | 2023 | `69788da3b83ce14cfef137fb600776dbecfd8db3982591150065d6c7b1809949` | `trapping` |
| `reference/AFWA-BMP-Trapping-Striped-Skunk.pdf` | 597,858 | undated | `489c6001674360621b498729640ae3861b463009236ddf3d0a169826e645a7a7` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-Weasels.pdf` | 2,158,128 | undated | `33367afe1c38d10abb1fb3b1d3232ca80adc061927d2ff63a646e1125df187bc` | `trapping`, `edition-unrecorded` |
| `reference/AFWA-BMP-Trapping-Wolves-2019.pdf` | 3,795,310 | 2019 | `8d428a7b5740d3acd8e135bf6bedfac99681bef5752565d4083c0e1e68065923` | `trapping` |
| `USDA-APHIS-WDM-Technical-Series-Beavers-2017.pdf` | 3,343,599 | 2017-03 | `72608463a800c0e92410f3618040a912f09d36f1c2fefa6408f980296483f2d9` | `trapping`, `third-party-figure`, `licence-unconfirmed` |
| `USDA-APHIS-WDM-Technical-Series-Coyotes-2020.pdf` | 6,070,762 | 2020-11 | `a2fbfbdcf5c5dc6099139e428561fcb3aebfcf6e7c7c37a21cb2418f055717fb` | `trapping`, `third-party-figure` |
| `USDA-APHIS-WS-Risk-Assessment-Ch4-Foothold-Traps-2019.pdf` | 809,564 | 2019-02 | `93e8ffdca60ec1cb03c5eb519e190318632b771633b68bab16cb73c58f14c232` | `trapping` |
| `USDA-APHIS-WS-Risk-Assessment-Ch2-Cage-Traps-2019.pdf` | 1,316,915 | 2019-09 | `24c56d5f07233548f58225495b757685e6dd5c7e9275a1adc0af2cf8e2fbd746` | `trapping` |

## ATP 6-02.53: official file replaces the third-party re-save

- **Download (tested on PC).** `https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44497-ATP_6-02.53-000-WEB-1.pdf`
  returned HTTP 200 `application/pdf`, 6,346,432 bytes, with no redirect.
  - SHA-256 `1b34ad599f578c963d24b74338884aa584bc472d4c0fbf8d35d79862f019d7b3`. This matches the hash in
    [kit-7](kit-7-report.md).
- **The old file was moved, not deleted.** The T.REX ARMS re-save (6,063,028 bytes, SHA-256
  `a3298c64f3201a52226130b54eda80fa58aaafa00866d36ee52d33fc944b2f03`) now sits at
  `tools/kit/retired/Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf`. Its hash was confirmed after the
  move.
- **The official file now has the same kit name.** Its hash was confirmed after the copy.
- **Manifest entry updated:**
  - `sha256` set to the official hash.
  - `origin` changed from `owner-download` to `url`, with the URL above.
  - `flags` emptied: `third-party-mirror-copy` dropped, and `source-url-unrecorded` too, now that the URL is recorded.
  - The licence and the trim plan are unchanged.

## Trims

Every entry with a trim plan was trimmed with `python -I tools/kit/kit.py trim <id> --kit-dir
C:/Users/owner/StudioProjects/Bastion/tools/kit/docs --out C:/Users/owner/StudioProjects/Bastion/tools/kit/out`, using
pypdf 7.2.0 and Python 3.12.10. All 7 were then re-run into a fresh scratch folder. Each PDF and its provenance sidecar
were byte-identical to the delivered copy (**tested on PC**).

| Trim output | Kept / original pages | Bytes | SHA-256 | Status |
| --- | --- | ---: | --- | --- |
| `Army-TC-3-22.9-Rifle-and-Carbine-2016-C3-kit-trim.pdf` | 215 / 252 | 13,656,221 | `e46ee01e24e950797a2e84cbaf86d8aadb2e8298f93e863911ab340a0cda858e` | new |
| `Army-TC-3-21.75-2013-kit-trim.pdf` | 264 / 308 | 46,289,716 | `72fe58c983efc8917a0b3b10590d7627077365bd0ba381a6ca0e5407ec9b970b` | new |
| `Army-ATP-3-21.8-2024-C1-kit-trim.pdf` | 561 / 598 | 25,645,903 | `23680589d1c88d8ced36ff0cd93ed4d0ef98fa9227e023b417a15e44adb22ec5` | new |
| `Army-ATP-6-02.53-2025-kit-trim.pdf` | 76 / 206 | 2,695,546 | `1bebbdaa3be69e29f1a4936c9145a0f643884ddbe6c05fe8e3969bce295b720a` | new (from the official file) |
| `CISA-AUXFOG-v1.1-kit-trim.pdf` | 57 / 156 | 1,789,629 | `c25c1cf9cf7ab03f1a5dcf811ae4ddb52fa754770c8b95b30ec6ea129e5d4ec0` | re-run, unchanged |
| `CISA-NIFOG-v2.02-kit-trim.pdf` | 128 / 192 | 2,269,535 | `16ca74c3e4b66e8dbd7841b7107ba892d62ee499c34894b47e7209fb83bcdc32` | re-run, unchanged |
| `HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` | 406 / 410 | 3,098,915 | `6eebcfb04c55c88e483dbe56bdfd96e392fa7084cbfa6bf47a7420f86db59b7f` | re-run, unchanged |

### TC 3-22.9: keep-only trim

The keep ranges are from the helper's `trim_keep` plan: 215 pages kept, 37 removed. I checked every boundary label
against the page header text.

| PDF pages kept | Printed |
| --- | --- |
| 1 | cover |
| 11–29 | i–1-9 |
| 35–77 | 2-1–4-1 |
| 80–85 | 4-4–5-3 |
| 91–151 | 6-1–8-13 |
| 157–183 | A-1–B-7 |
| 189–206 | C-1–C-18 |
| 210–249 | D-4–Index-1 |

| PDF pages removed | What they hold |
| --- | --- |
| 2–10, 250–252 | Change sheets, authentication pages, blanks, back cover |
| 30–34 | Weapons control status and overmatch |
| 78–79 | M320/M203 grenade launchers and the M26 shotgun |
| 86–90 | Combat target acquisition |
| 152–156 | Transition to a secondary weapon; chapter 9 tactical movement |
| 184–188 | Wall breaching, wound ballistics, lethal zones |
| 207–209 | Appendix D combat-mindset preamble |

### TC 3-21.75: explosives-boundary trim

Removed PDF 136–141, 170, 174–177, 245–276 and 288, which is 44 pages. 264 of 308 pages are kept.

| PDF pages kept | Printed |
| --- | --- |
| 1–135 | cover–8-5 |
| 142–169 | 8-12–10-5 |
| 171–173 | 10-7–10-9 |
| 178–244 | 10-14–13-20 |
| 277–287 | 15-15–A-7 |
| 289–308 | A-9–back cover |

| PDF pages removed | What they hold |
| --- | --- |
| 136–141 | Grenade-first building entry, hand grenades, room-clearing grenade steps |
| 170 | M203 |
| 174–177 | MK 19, M72 LAW, AT4, M141 |
| 245–276 | Chapter 14 mines, demolitions and breaching; chapter 15 UXO and IED types |
| 288 | IED explosive capacities and danger zones |

PDF 277–279 (15-15–15-17, avoid, mark and report UXO; the UXO and IED reports) are kept as instructed. Appendix A-2
(mine policy) and A-7 (IED spot report) are also kept.

### ATP 3-21.8: explosives-boundary trim

Removed PDF 470–474 and 523–554, which is 37 pages. 561 of 598 pages are kept.

| PDF pages kept | Printed |
| --- | --- |
| 1–469 | cover–B-17 |
| 475–522 | B-23–C-40 |
| 555–598 | E-1–back cover |

| PDF pages removed | What they hold |
| --- | --- |
| 470–474 (B-18–B-22) | High-explosive mortar effects |
| 523–554 (D-1–D-31 + blank) | Appendix D, shoulder-launched munitions |

## Bytes added

| Where | Bytes |
| --- | ---: |
| `tools/kit/docs/`, accepted files | 277,059,759 |
| `tools/kit/docs/`, ATP 6-02.53 swap (net) | +283,404 |
| `tools/kit/docs/`, total | **277,343,163** |
| `tools/kit/out/`, new trimmed PDFs | 88,287,386 |
| `tools/kit/out/`, new provenance sidecars | 3,848 |
| **Total new bytes on the PC** | **365,634,397** |

Not counted above: `tools/kit/retired/` now holds the 6,063,028-byte re-save. It was moved there, not added.

**Trims by category:**

| Category | Trim PDFs | Bytes | Sidecar bytes |
| --- | --- | ---: | ---: |
| Firearms | 1 | 13,656,221 | 1,325 |
| Tactical | 2 | 71,935,619 | 1,644 |
| Communications | 1 (ATP 6-02.53) | 2,695,546 | 879 |

**Phone footprint.** On the phone, a trimmed entry ships as its trim output instead of the original, as in
`kit-trim-swap-1`. The 122 accepted files would then take 267,372,615 bytes, because three originals totalling
95,278,984 bytes are replaced by trims totalling 85,591,840 bytes. ATP 6-02.53 ships as its 2,695,546-byte trim. The
emulator, with about 2.4 GB free, should get only a test subset (`kit-device-N`).

## Skipped or held, and why

| Item | Reason |
| --- | --- |
| kit-19 `reference/FDA-Safe-Drug-Use-After-Natural-Disaster.md` (4,188 bytes) | **Skipped as a duplicate.** The kit already holds the same FDA page as an OWN document, `FDA-Safe-Drug-Use-After-Natural-Disaster.md`, edition 2026-09-01. `diff` shows identical bodies; only the two header lines differ (credit wording and source HTML hash). Adding it would put a second copy with the same file name under the lower REFERENCE tier. Coverage is unchanged. Its entry `fda-disaster-medicine` is left out of the merge. |
| TC 3-23.35 Pistol (`kit-8-claude`) | **Held, as instructed.** About 132 of 140 pages have a text layer shifted by 29 code points. It needs a decode or OCR pass first; `staged-kit-audit-1` confirmed the defect. |
| ATP 4-02.84 in `kit-11b-claude/` | **Not accepted.** It is outside this task's list. It is an optional owner download, and Lane D has not audited it. |
| `chatgpt/kit-22`, `kit-23`, `kit-24` | **Not merged, nothing copied.** Not audited yet. |
| Lane E kit-10 and kit-11b | **No files.** Both batches staged nothing; only their reports were merged. |

## Open items for the coordinator (not resolved by intake)

- **Lane D findings on accepted files.** None was a hold, but each is a candidate for the answer block list or a
  card-level caveat:
  - **TC 3-21.75, PDF p. 26 §3-6.** Cardiac arrest is reduced to "seek medical help", with no compressions. This is a
    kept page. It conflicts in scope with ATP 4-02.11 (2026).
  - **APHIS Coyotes, PDF p. 24.** The zoonotic list mixes canine-only diseases with rabies.
  - **CVM *Where There Is No Animal Doctor*.**
    - PDF pp. 271–272: stopping human rabies post-exposure vaccination after 14 days of animal survival, applied to a
      generic animal.
    - PDF p. 362: "Medicines made for people are usually safe for animals."
  - **EPA 816-F-05-021, PDF p. 2.** "You can now use the water" comes before the bacteria test.
  - **NOAA Coast Pilot 7, PDF p. 21 §288.** Frostbite onset at a skin temperature of 14–4 °F, against about 26.6 °F in
    TB MED 508.
  - **UGA long-term food storage, line 15.** No four-hour refrigerator guardrail.
  - **OSHA 1910.252, PDF p. 3.** Asbestos is listed as a shielding material.
- **Residual material inside kept TC 3-21.75 pages.** PDF 277 (15-15) begins with two IED-recognition figures:
  "Figure 15-17. Emplaced IED with initiator" and "Figure 15-18. Electric blasting caps". Their captions sit above the
  kept avoid, mark and report text. Contents, glossary and index pages still name trimmed items.
  - The TC 3-22.9 residuals listed in the helper's plan also remain: contents entries, aim-point wording, and
    M203-fitted rows in the zero tables.
- **Policy consistency.** At 21:30 the owner decided that the Ranger Handbook and TC 21-3 explosives pages "stay
  readable, blocked from AI answers" rather than trimmed. TC 3-21.75 and ATP 3-21.8 follow Claude's earlier
  trim-at-acceptance decision, as this task instructed. The originals stay whole in `tools/kit/docs/`; only the
  delivered copies are trimmed. If the owner wants one approach for all four manuals, the alternative is to deliver
  the originals and block these page ranges from answers.
- **Packs are not wired up.** The flags `firearms`, `trapping` and `tactical` are recorded, but nothing in the app or
  the tools reads them yet. The own-pack requirement (`mesh_ok` off, `in_ask` on) is still app work.
- **Device test not done.** No accepted file or trim was imported on the emulator or a phone (`kit-device-N`, Lane A).
  The phone-faithful text check (`kit-text-N`, Lane C) was not run.

## Verification

- **Tested on PC.** `python -I tools/kit/kit.py verify C:/Users/owner/StudioProjects/Bastion/tools/kit/docs` printed
  "0 missing, 267 verified, 0 mismatched, 0 unknown, 0 unverified, 0 unreadable" and exited 0. Before this task it
  reported 145 verified.
- **Tested on PC.** `python -I tools/kit/test_kit.py -v` ran 7 tests, all OK, including the schema check and
  historic-asset parity.
- **Tested on PC.** `python -I tools/kit/historic_list.py` regenerated `historic.json`. It added exactly the 15
  historic file names listed above.
- **Tested on PC.** SHA-256 was checked before and after every copy (122 files and the ATP swap). All 7 trims were
  re-run with byte-identical PDFs and sidecars.
- **Tested on PC.** For the two kit-10 trims and the TC 3-22.9 trim, the printed label at every range boundary was read
  from the page text with pypdf.
- **Not tested.** App import, retrieval, the trims on a device, and the pack switches.
