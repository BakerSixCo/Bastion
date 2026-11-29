# Kit-7 report

The base was `d78d69f`. Before this task, `kit.py verify` on the live kit reported 137 verified and 8 unknown. This
branch pins all 8 owner-gated documents in `tools/kit/sources.json`, so verify now reports **145 verified, 0
unknown**. It also adds the owner-approved ATP 6-02.53 trim to the manifest and flags the SOF Medical Handbook (2001)
`historic`. Trims that would remove excluded material are **proposals only** and are not in the manifest.

Two findings change what the owner was told earlier:

- **The USAMRIID handbook is rights-held under the kit's notice-first rule.** Its own notice reserves reprinting
  (quoted below). The library plan had called it public-release.
- **The kit's ATP 6-02.53 is not the Army's file.** It is a T.REX ARMS re-save of the armypubs PDF. The text is
  identical page for page, but the bytes are different.

All documents were read in place from the main checkout's `tools/kit/docs`. No kit file was copied, changed or
moved. The confirmation downloads described below went to the session scratch folder, not the repo.

## Sources pinned

All 8 entries use `origin: owner-download` and `tier: own`. "SHA-256 confirmed" means I fetched the official URL on
2026-11-28 and its bytes hashed identically to the kit file (**tested on PC**).

| File | Bytes | SHA-256 | Edition (from the document) | Source |
| --- | ---: | --- | --- | --- |
| `Army-ATP-3-50.21-Survival-2018.pdf` | 23,772,309 | `440035273e6e2ddab5f6ba8b79a4b0d5c901f3804538998381b343092512a813` | 18 September 2018. The title page date is glyph-shifted in the text layer and was decoded. armypubs lists 09/18/2018. | [armypubs PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/pdf/web/ARN12086_ATP%203-50x21%20FINAL%20WEB%202.pdf), SHA-256 confirmed |
| `Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf` | 6,063,028 | `a3298c64f3201a52226130b54eda80fa58aaafa00866d36ee52d33fc944b2f03` | 31 July 2025. Supersedes the 13 February 2020 edition. | **Third-party copy.** `url` null. Flags `source-url-unrecorded` and `third-party-mirror-copy` (see below). |
| `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf` | 8,355,749 | `6b30ad48fd05573b3dd7da1bd45bdee651047e2d4f85c757428d97a22187dd29` | 30 September 2025. Supersedes the 17 March 1986 edition. | [armypubs PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN45217-TC_21-3-000-WEB-1.pdf), SHA-256 confirmed |
| `Army-TC-3-21.76-Ranger-Handbook-2025.pdf` | 37,297,223 | `9f3200372a6f5e555ade0f6ea59f9471ca6ab9735313bda0563567f5c0c440f6` | 19 September 2025. Supersedes the 26 April 2017 edition. | [armypubs PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN45113-TC_3-21.76-000-WEB-2.pdf), SHA-256 confirmed |
| `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf` | 4,482,834 | `7a88d795aa46fb1c8d11f714659da3458166b888e6321fd7b766f4e0dbe90ac3` | Tenth Edition, November 2025 | [USAMRIID PDF](https://usamriid.health.mil/assets/docs/training/Blue_Book_10th_Edition.pdf), linked from the handbook's own download page. SHA-256 confirmed. Flag `rights-held`. |
| `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf` | 8,460,526 | `71af0f38e7e50d5a256bd800ccd8e052b86582d82598cc287e8ac0eeba512e56` | 2026 & 2027 seasons. Corrections page reads "UPDATED: OCTOBER 2026" and the print code ends `10-2026`. | [IDFG PDF](https://idfg.idaho.gov/sites/default/files/seasons-rules-upland-game-2026-2027.pdf), SHA-256 confirmed. IDFG replaces this file when it issues corrections. |
| `NOAA-Weather-Radio-Stations-US.md` | 862,692 | `a7e3210c0ff1a721d44a93228682f162eda1f7ed88a0492e0ba9d3b43b6662de` | Header: "National Weather Service station listing, downloaded 2026-11-22" | Generated file (see below). Flags `derived-script-unrecorded` and `source-url-unrecorded`. |
| `Special-Operations-Forces-Medical-Handbook-2001.pdf` | 39,435,808 | `8af797930c9884a0824fa481a4a4721eb6cb056ae48b051130dab9169a6fd1f7` | "First Edition 1 June 2001". A 2008 second edition exists. | No official source found. Flags `historic`, `source-url-unrecorded` and `licence-unconfirmed`. |

These 8 files total 128,730,169 bytes. All were already in the kit, so pinning them changes no storage.

### Distribution statements and licences, quoted from each file

- **ATP 3-50.21.** The cover reads: "DISTRIBUTION RESTRICTION: Approved for public release; distribution is
  unlimited. DESTRUCTION NOTICE: Destroy by any means that will prevent disclosure of contents or reconstruction of the
  document." The title page reads "Distribution Restriction: Approved for public release; distribution is unlimited."
  The destruction notice is unusual on a Distribution A manual. It does not restrict release.
- **ATP 6-02.53.** The cover and title page read: "DISTRIBUTION RESTRICTION: Approved for public release;
  distribution is unlimited."
- **TC 21-3.** The cover and title page read: "DISTRIBUTION RESTRICTION: Approved for public release; distribution is
  unlimited."
- **TC 3-21.76.** The cover reads: "DISTRIBUTION RESTRICTION: Approved for public release; distribution is
  unlimited." The title page's text layer has no distribution line.
- **USAMRIID (PDF page 2, "HANDBOOK REPRINTING POLICY").** "Reproduction in whole, or in part, of any content of USAMRIID
  Medical Management of Biological Casualties Handbook, without prior permission, is strictly prohibited." This exact
  text is the entry's `licence`. The file has no distribution statement. USAMRIID's resources page carries no further
  notice.
- **Idaho Upland Game, Turkey & Furbearer.** The file states no licence. It reads "an official proclamation of the
  Idaho Fish and Game Commission". It carries 18 third-party photo credits: 17 marked "©" (for example "© M. Leonard
  /Adobestock") and one "CC-BY Shutterstock". `licence` is null, with flags `licence-unconfirmed` and `third-party-figure`.
- **NOAA station list.** The file has no notice of its own. The NWS source data are a U.S. government work.
  `licence` reads "U.S. government work (public domain).", matching the kit's other NWS entry.
- **SOF Medical Handbook 2001.** The text layer has no distribution statement, copyright notice or licence. The
  acknowledgements name "the publisher, Teton New Media". PDF page 183 (printed 4-8) says the AHA resuscitation algorithms
  "could not be reprinted here for copyright reasons". `licence` is null with `licence-unconfirmed`.

### What is still unconfirmed, and why

- **ATP 6-02.53 bytes.** The PDF's producer metadata reads `T.REX ARMS`, modified 2026-11-08. The armypubs original
  ([PDF](https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44497-ATP_6-02.53-000-WEB-1.pdf), 6,346,432 bytes, SHA-256
  `1b34ad599f578c963d24b74338884aa584bc472d4c0fbf8d35d79862f019d7b3`) has the same 206 pages, the same creation date
  and identical pypdf text on every page (**tested on PC**). Only the metadata differs: T.REX added a title, subject
  and keywords and removed the author and Microsoft sensitivity-label fields.
  - **Recommendation for Claude:** replace the kit file with the armypubs original, then update `sha256` and `url`
    and drop both flags. The trim ranges below apply unchanged to either file.
- **NOAA generator.** The schema's `derived` origin requires a `tools/kit-build/*.py` script. No generator exists in
  the repo, in the main checkout's ignored folders, or in the available session transcripts (they start 2026-11-24).
  The file was built on 2026-11-22 ([status](../status.md)). The exact NWS input URLs are also unrecorded.
  - I recorded it as `owner-download` with the flag `derived-script-unrecorded` and an `inputs` line naming the source
    family. That follows kit-6, which recorded the APK-extracted ATAK icon glossary as `owner-download`.
  - **This deviates from the brief's "derived entry".** Naming a script that does not exist would have been false.
  - **To make it a true `derived` entry,** either allow `script: null` in the schema with this flag, or rewrite the
    generator in `tools/kit-build/`.
- **SOF 2001 source and rights.** I found no .gov or .mil copy. Copies circulate on Lulu, which labels it "Public
  Domain", and on blogs; neither is authoritative. FAS reports that a 2008 USSOCOM edition replaced it
  ([FAS](https://fas.org/publication/sof_medical_handbook/)). Contractors were involved (TAMSCO, Point Loma Industries,
  the Geneva Foundation), so whole-file rights stay unconfirmed. It is flagged `historic`, which makes it a labelled
  fallback, not an exclusion.
- **Idaho licence.** IDFG states no reuse terms, and the photos are third-party. This matches kit-6's other IDFG
  entries, which also carry `licence-unconfirmed`.
  - Those sibling entries do not carry `third-party-figure`. I did not check or change them.

### USAMRIID: rights-held finding (needs the owner)

The kit's notice-first rule says a notice that "requires permission" makes a work rights-held
([queue rules](kit-gapfill-queue.md)). The handbook's reprinting policy does exactly that.

- **What I did:** pinned it as found, with the notice verbatim and the flag `rights-held`.
- **What I did not do:** remove it. It stays in the kit and on the phones until the owner decides.
- **Free replacement (preferred over an email):** **ATP 4-02.84**, *Multi-Service TTP for Treatment of Biological
  Warfare Agent Casualties* (armypubs, 21 November 2019, active). The handbook's own disclaimer names it as the
  official doctrine. The kit already holds its siblings ATP 4-02.83 (nuclear) and ATP 4-02.85 (chemical). Its
  distribution statement still has to be checked on fetch (kit-11).
- **Rights request (last resort):** the address is in the notice: USAMRIID, ATTN: Division of Medicine, Fort Detrick.
  The owner sends it; the draft would go in `docs/kit-rights-requests.md`.
- **Any trim also needs permission.** A trim is a partial reproduction, so the notice covers it too.

## ATP 6-02.53 tactical-radio trim (in the manifest)

This follows the owner's 2026-11-26 decision in [library plan](../library-plan.md): keep appendices A, E, G and H plus
the cover and title page. On body pages, printed page = PDF page − 10.

- **Output:** `Army-ATP-6-02.53-2025-kit-trim.pdf`, 76 pages, 2,561,915 bytes, SHA-256
  `0af54c0e9a21ce478d3b20f983a869649ba60a909d601b364652587cb3fc613d`.
- **Byte-reproducible:** two runs of `kit.py trim` into scratch gave identical bytes.
- **Provenance sidecar:** SHA-256 `edc4bfdcfa584fa2c92177fecdc6a755bb6cb6c96d1ed3be1cf3edfb1a58db03`.
- **Not delivered:** the output was not written to `tools/kit/out/`. Claude produces the real output after the file
  swap above.

| PDF pages | Printed | Content | First line | Last line (printed footer) |
| --- | --- | --- | --- | --- |
| 1–3 | cover–i | Cover, inside cover, title page | "ATP 6-02.53 TECHNIQUES FOR TACTICAL RADIOS AND" | Title page with the distribution statement (`i`) |
| 51–66 | 41–56 | Appendix A, Recognizing and Responding to Electromagnetic Attack | "Appendix A" | "A-64. Users of RF-enabled devices adhere to EMCON techniques…" (`56`) |
| 93–109 | 83–99 | Appendix E, High Frequency Radio Networks | "Appendix E" | "Figure E-14. Transmitter and receiver connection example E-56…" (`99`) |
| 117–124 | 107–114 | Appendix G, Communications in Adverse Conditions | "Appendix G" | "G-53. Installers and operators should shield and properly ground wire and cable…" (`114`) |
| 125–156 | 115–146 | Appendix H, Antenna Selection and Techniques | "Appendix H" | "H-162. If an antenna mast is broken…" (`146`) |

The boundaries are clean:

- PDF 50 and 110 are blank.
- PDF 67 starts Appendix B.
- PDF 116 is blank.
- PDF 157 starts Appendix I.

ATP 6-02.53 contains no weapons or explosives material. The trim is a scope decision only.

## Boundary review and trim proposals (NOT applied, NOT in the manifest)

I read every page of all 8 documents for excluded material: firearms manufacture or conversion, suppressors,
explosives, and biological agent production, cultivation or enhancement. I did not remove anything. The two documents
that contain explosives material carry the flag `excluded-content-trim-proposed` in the manifest.

Both proposals below were dry-run with `kit.py trim` against a scratch copy of the manifest (**tested on PC**).

### TC 3-21.76 Ranger Handbook: proposal to drop Chapter 5, Demolitions

PDF 109–118 (printed 5-1–5-10) cover explosives:

- characteristics and detonation velocities
- priming with modernized demolition initiators (MDI), blasting caps, time fuze and shock tube
- detonation systems with detonating cord
- charging (constructing the demolitions effects simulator charge)
- demolition safety

The chapter boundaries are clean: PDF 108 ends Chapter 4 (printed 4-8) and PDF 119 starts Chapter 6 (printed 6-1). No
other content is lost.

```json
"trim": {
  "output": "Army-TC-3-21.76-2025-kit-trim.pdf",
  "ranges": [
    { "pdfStart": 1, "pdfEnd": 108, "printed": "cover–4-8" },
    { "pdfStart": 119, "pdfEnd": 380, "printed": "6-1–back cover" }
  ]
}
```

Dry run: 370 pages, 23,061,064 bytes, SHA-256 `b20351d38eb6c5be4255a25d35d22e73702c752f13346674c41bfe1ad8605d03`.
The only residual matches are contents, figure-list and index titles.

**Conflict for the owner:** on 2026-11-26 the library plan said "Ranger Handbook (2025): Keep whole". The 2026-11-28
boundary excludes explosives.

**Reviewed and kept, owner may decide:** incidental grenade and claymore mentions inside tactical drills, and Fire
Support (chapter 3: call for fire, mortar and artillery capability tables). These are employment of indirect fire, not
explosives handling. Also kept: the IED/UXO recognition card in Appendix B (PDF 356, printed B-2), a report-and-avoid
safety card.

### TC 21-3 Cold Weather: proposal to drop two pages of munitions and demolitions notes

PDF 46–47 (printed 38–39) contain:

- mortar handling, including paragraph 3-30: "Demolitions may be used to prepare a firing position quickly: a
  1.25-pound … block of C-4"
- cold effects on the AT4, TOW, Stinger and Javelin
- fragmentation grenades
- paragraph 3-37: C-4, blasting caps, detonating cord and time fuze in extreme cold

```json
"trim": {
  "output": "Army-TC-21-3-2025-kit-trim.pdf",
  "ranges": [
    { "pdfStart": 1, "pdfEnd": 45, "printed": "cover–37" },
    { "pdfStart": 48, "pdfEnd": 136, "printed": "40–back cover" }
  ]
}
```

Dry run: 134 pages, 7,719,633 bytes, SHA-256 `511cb725e9ec598bb1c598e5bd7bfe8c50c89e7320bbf2c190b253f68715043e`.

**Collateral loss (a coverage gap under the governing rule):** a page trim cannot cut paragraphs. These two pages also
hold permitted firearms-maintenance and marksmanship text:

| Paragraphs | Content | Covered elsewhere? |
| --- | --- | --- |
| 3-22 to 3-24 | Machine-gun emplacement on snow and ice | Not for cold weather |
| 3-25 to 3-26 | Grenade machine gun lubricant and weapon covers | Not for cold weather |
| 3-38 to 3-40 | Small-arms ammunition care in snow | Only partly: 5-73 stores ammunition apart from fuel |
| 3-41 | Shooting-principles intro | Yes: positions continue in 3-42 to 3-51 |

**Alternative:** hold the whole file and accept these operational-effects notes. They contain no manufacturing or
building instructions. This is the owner's call.

### Reviewed, no trim proposed

| Document | Pages reviewed | Why kept |
| --- | --- | --- |
| ATP 3-50.21 | Chapter 8, field-expedient weapons (PDF 181–189, printed 8-1–8-9): clubs, edged tools, throwing stick, bow, bola, sling | Survival food-gathering tools. They are not firearms or explosives. |
| ATP 3-50.21 | Firearm shot placement for hunting (PDF 87, printed 4-17) | Marksmanship |
| ATP 3-50.21 | "Gunpowder" listed as a tinder (PDF 121, printed 5-5) | Tinder only |
| USAMRIID | PDF 38–43, "Novel Disruptive Biotechnology", "Bioengineered Threats" and "Synthetic biology" | Threat-awareness and policy summary of open literature, with no methods |
| USAMRIID | Single threat-context sentences on PDF 74 (anthrax forms), 135 (alphavirus weapon characteristics) and 160–161 (ricin availability) | No procedures, quantities or protocols. These pages are mainly diagnosis and treatment. |
| SOF 2001 | "Calculating safe distance from underwater detonation" (PDF 465, printed 6-20) | A diver-protection standoff table |
| SOF 2001 | Chapter 26, biological agents (about PDF 501–506, printed 6-56–6-61) | Clinical |
| Idaho brochure | Whole file | Trapping and hunting law, both approved. No suppressor or explosives content. |
| NOAA station list | Whole file | Frequencies only |

The USAMRIID pages are a strict-reading option: if the owner reads "enhancement" as including any discussion of it,
dropping PDF 38–43 (printed 38–43) loses no clinical content. That option is subject to the reprint permission above.

## Verification

- **Tested on PC.** `python -I tools/kit/kit.py verify C:/Users/owner/StudioProjects/Bastion/tools/kit/docs` printed
  "0 missing, 145 verified, 0 mismatched, 0 unknown, 0 unverified, 0 unreadable" and exited 0. Before the change it
  reported 137 verified and 8 unknown.
- **Tested on PC.** `python -I tools/kit/test_kit.py -v` ran 7 tests, all OK. These include the schema check and the
  historic-asset parity test.
- **Tested on PC.** `python -I tools/kit/historic_list.py` regenerated `android/app/src/main/assets/library/historic.json`.
  The only change is the added `Special-Operations-Forces-Medical-Handbook-2001.pdf`.
- **Tested on PC.** I fetched the official copies of ATP 3-50.21, ATP 6-02.53, TC 21-3, TC 3-21.76, USAMRIID and IDFG
  once each into the session scratch or tool-results folders and compared hashes. Nothing was written to the repo or
  the kit.
- **Tested on PC.** ATP 6-02.53 trim: produced twice into scratch with byte-identical output. Its page ranges were
  checked against the printed footers.
- **Tested on PC.** Ranger and TC 21-3 trims: dry-run only, from a scratch manifest.
- **Not tested.** App import of any of these files, the trimmed outputs on the emulator or a phone, and the safety
  comparators (Lane D, `kit-audit`).
- **Side effect for `tools/safety-audit`.** These 8 files are now manifested, so they no longer get the automatic
  `owner-gated` label there. That label came from a fallback list for unmanifested files.
- **Not changed.** No card, flow or app code.
