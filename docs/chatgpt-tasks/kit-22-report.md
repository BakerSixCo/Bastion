# kit-22 — Microbiology and epidemiology rights verification

No reference files were staged. The current OpenStax release is **rights-held** for the kit. The requested CDC edition remains **deferred for browser copy** in the source record, with the full-volume intake block documented below. No kit manifest changes.

## OpenStax Microbiology — rights-held

OpenStax, Rice University, in collaboration with the American Society for Microbiology Press. The preface citation lists the original publication on November 1, 2016 and displays an OpenStax copyright dated July 8, 2026. The current publisher page gives no separately numbered edition. Its work-specific notice specifies Creative Commons Attribution-NonCommercial-ShareAlike 4.0. Ordinary noncommercial reuse requires attribution, and derivatives must use the same license. The notice separately requires prior written permission for large-language-model training or if the book is “… ingested into large language models or generative AI offerings without OpenStax's prior written permission.” The publisher's reuse form explicitly covers use as an AI knowledge base. The complete current notice is in the preface's **Citation/Attribution** section. [OpenStax Microbiology preface and notice](https://openstax.org/books/microbiology/pages/preface) · [OpenStax reuse form](https://riceuniversity.tfaforms.net/52)

Verification covered the current publisher notice and citation. Only the decisive AI clause is excerpted verbatim here. The full textbook and earlier release artifacts were outside the rights inspection. No local byte count or SHA-256 was generated.

## CDC SS1978 — deferred for browser copy

Centers for Disease Control and Prevention, Office of Workforce and Career Development. *Principles of Epidemiology in Public Health Practice: An Introduction to Applied Epidemiology and Biostatistics*, third edition, Self-Study Course SS1978, October 2006, updated May 2012. CDC Stacks lists May 1, 2012, 511 pages, and the exact catalog rights label “Public Domain”. The catalog supplies a SHA-512 checksum for its main document. Stacks allows copying and distribution of its public-domain materials and requests source acknowledgment. These are catalog findings. The notice inside the PDF and the local SHA-256 remain unverified. [CDC Stacks record](https://stacks.cdc.gov/view/cdc/13178) · [CDC Stacks content and copyright](https://stacks.cdc.gov/Content%20and%20Copyright)

The canonical CDC Stacks PDF was HTTP 403 in the kit-21 and kit-11 intake. Automatic approval review also rejected the proposed alternate full-volume download during kit-11 for potential mixed dual-use content. That full-volume hold remains in place. This task verified the catalog without repeating either download.

## Verification

- Tested publisher, edition and rights metadata against the current OpenStax preface and CDC Stacks record.
- `python -I -B tools/kit/test_kit.py -v` — 7 passed.
- Artifact hashes, selectable text and ingestion were untested because this was a metadata-only intake. Compile and application testing were outside scope.
