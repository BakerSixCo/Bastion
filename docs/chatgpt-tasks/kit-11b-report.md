# kit-11b — ATP 4-02.84 intake

**Agent declined full-manual intake.** Zero files and zero bytes were staged. The current edition includes clinical recognition, prevention, treatment and casualty decontamination. Its first chapter also includes sections on the employment and dissemination of biological agents. I held the complete publication because the requested deliverable was an intact, defensive and medical reference. No production, cultivation or enhancement pages were verified. The existing defensive `kit-11` batch remains available for intake.

## Edition and distribution

The Department of the Army and joint service publishers issued *Multi-Service Tactics, Techniques, and Procedures for Treatment of Biological Warfare Agent Casualties* on **21 November 2019** as **ATP 4-02.84 / MCRP 3-40A.3 / NTRP 4-02.23 / AFMAN 44-156_IP**. Its cover expressly supersedes the 25 March 2013 edition, which used **MCRP 4-11.1C**. The Army’s doctrine catalogue lists the 2019 edition. [Army doctrine catalogue](https://cascom.army.mil/asrp/SLR/files/DoctrineSmartBookJuly2024.pdf)

The official front matter prints both of these statements. The first permits unlimited distribution. The second flags copyrighted material within the publication.

> DISTRIBUTION RESTRICTION: Approved for public release; distribution is unlimited.
>
> This publication contains copyrighted material.

## Defensive coverage

`kit-11` already staged WHO clinical infection-prevention and facility-preparedness references and UKHSA outbreak guidance. These cover protection and outbreak response. The following CDC references cover clinician recognition and patient care. They are references for follow-up, with no new bytes included in this batch. [CDC clinical overview of anthrax](https://www.cdc.gov/anthrax/hcp/clinical-overview/) · [CDC clinical overview of botulism](https://www.cdc.gov/botulism/hcp/clinical-overview/index.html) · [CDC clinical care of plague](https://www.cdc.gov/plague/hcp/clinical-care/index.html) · [CDC clinical treatment of smallpox](https://www.cdc.gov/smallpox/hcp/clinical-care/index.html)

## Verification

- **Tested — correctness.** Compared the official catalogues with the 2019 title page, publisher front matter and table of contents. The edition, supersession and exact public-release statement were verified. Scope review was at the publication and chapter level.
- **Tested — run.** `python -I -B tools/kit/test_kit.py -v` passed all seven tests.
- **Not tested — file and compile.** This is a report-only disposition. There is no staging SHA-256, local text-layer result, compile, or device check.
