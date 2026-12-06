**1. Major errors: RELAXED.**
With 100% clinician audit downstream and 0 misses required for critical errors, STRICT over 1,440 plants creates severe producer's risk (ISO 2859-1 OC-curve pathology) and incentivizes over-flagging without meaningfully improving field safety.

**2. Top 3 proven missing pieces**

**1) Blinded dual-clinician audit with seeded calibration and capture-recapture.**
- *What:* Two independent clinicians, blinded to gate outputs, audit high-severity cards with a structured checklist; seed ~10% known defects into their queue to measure human catch rate, and apply capture-recapture on *real* AI drafts to estimate unplanted defects.
- *Standards/Literature:* AGREE II (Brouwers et al., 2010); IOM *Clinical Practice Guidelines We Can Trust* (2011); Goddard et al. (2012, *JAMIA*) on automation bias; Mills (1972) and Briand et al. (2000, *IEEE TSE*).
- *Adds:* Hardens Step 4. Single reviewers typically catch ~50–70% of defects (Fagan, 1976; Boehm & Basili, 2001), and seeing "gate-approved" AI drafts induces automation bias.
- *Worth it at 55–300 cards?* **Yes.** Dual review of ~20–50 critical cards is inexpensive and directly guards the final release barrier.

**2) Usability and comprehension testing grounded in hazard analysis.**
- *What:* Run a lightweight FMEA tying the 12 error classes to clinical harm, then perform summative simulated-use testing on the rendered phone UI with ~15 representative lay users.
- *Standards/Literature:* ISO 14971:2019; IEC 62366-1:2015; FDA *Applying Human Factors and Usability Engineering to Medical Devices* (2016).
- *Adds:* Closes a critical blind spot—textually accurate, quote-verified cards still cause fatal *use errors* (buried warnings, misread doses) invisible to text gates.
- *Worth it at 55–300 cards?* **Yes**—test the shared card template plus the 10–15 highest-severity scenarios, not every card.

**3) Real-defect holdout plus sequential/curtailed acceptance testing.**
- *What:* Combine a sealed holdout of *naturally occurring*, clinician-adjudicated AI defects with smaller targeted synthetic plants, using curtailed/sequential stopping (stop immediately on a critical miss or once statistical bounds are met).
- *Standards/Literature:* FDA/MHRA/Health Canada *Good Machine Learning Practice* (2021); Wald (1945) SPRT and ISO 2859-1; Bates et al. (2021, *JACM*) distribution-free risk control.
- *Replaces:* Right-sizes Step 3. Synthetic plants miss unanticipated LLM failures, and authoring 1,440+ plants risks costing more effort than clinically authoring 55–300 cards directly.
- *Worth it at 55–300 cards?* **Yes**, essential for proportionality.

*Where I am unsure:* Whether the 12 error classes are statistically independent enough for clean per-class bounds, and whether heavy gate validation pays off at 55 cards unless the corpus truly scales to hundreds.

**3. Bottom line: Amend the adopted method.**
Keep the fail-closed gates, sealed testing, signed manifests, and drift checks, but: (a) adopt **RELAXED** for major errors; (b) replace fixed 1,440-plant rounds with curtailed testing plus a real-defect holdout; (c) harden Step 4 with blinded dual-clinician review and seeded calibration on high-risk cards; and (d) add IEC 62366-1 usability testing on the phone template and top critical cards.
