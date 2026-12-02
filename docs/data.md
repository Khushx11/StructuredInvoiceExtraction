# Data provenance

All bundled and generated examples are fictional. The generator uses seeded values and original sample layouts. No actual addresses, credentials, bank accounts, tax identifiers or payment information appear in the samples.

The default benchmark uses three development supplier templates, four held-out supplier templates and a separate stress cohort derived from the held-out templates. Each normal template yields four documents, mixing digital PDFs with raster PDFs. The stress cohort includes 90-degree rotation and low-resolution blur/contrast degradation. Some documents include a blank or continuation page. Demo templates are excluded from all benchmark splits. These are synthetic rasterisations, without the real acquisition noise or supplier diversity a production policy would need.

The benchmark also accepts a local permission-cleared manifest. Keep real files in a private data directory. Assign each original supplier template to a single development or test cohort, and keep stress variants of test documents in the stress cohort. Supply a JSON array where each object has unique id, relative path, template, split, kind, header and line_items fields. Use kind real for real scans. Header and row keys follow the extraction schema, with bare normalised values. Use null for annotated absence. Never mix synthetic and real instances in a single run.

Candidate sources reviewed include [Rossum DocILE](https://docile.rossum.ai/) and [Salesforce INV-CDIP](https://github.com/salesforce/inv-cdip). DocILE requires a research access request. INV-CDIP's annotations cover seven header fields and its underlying source documents have separate terms. Neither supplies results in this repository. A permission-cleared, English real-scan benchmark with complete line-item labels remains outstanding.


## Real-invoice study

Use permission-cleared English invoices with independently verified header values and complete line-item labels. [DocILE](https://docile.rossum.ai/) is a candidate for research access. Confirm the terms, the completeness of invoice annotations and the ability to group documents by supplier and layout before selecting a cohort. Keep the source documents and any reviewer logs local.

1. Group by supplier and layout before splitting. Deduplicate source documents across development and test. Keep any degraded derivative with its original. Record the counts of documents and distinct suppliers, and mark unreadable and unlabelled data separately from verified absence.
2. Freeze the review threshold on development data. On untouched test suppliers, report invoice accuracy, line-item precision and recall, accepted errors, review fraction and p95 processing time. Keep degraded scans in a separate paired stress analysis. Report uncertainty at the supplier level where the sample allows.
3. Ask reviewers to correct and approve invoices using the workspace. Capture active review seconds, corrections per invoice, unresolved flags and final accuracy against independently adjudicated labels. Check exported records with the schema. Use a manual-entry comparison if claiming time saved.
4. Publish aggregate results, sample sizes and protocol deviations. Actual review time and full-record accuracy on real invoices are pending access to labelled documents and a reviewer study.

### Source eligibility check

The local RealKIE-FCC-Verified snapshot has 75 originals and 4,237 reference
rows. ConfBench has 1,346 records, including 75 originals and noisy variants.
Both supply broadcast-advertising fields such as Agency, Advertiser, GrossTotal
and NetAmountDue. Their row labels describe the ad, date range, days and rate.
Invoice number, invoice date, currency and the application's complete line-item
schema are unavailable in those annotations. Keep the measured amount benchmark
separate from full-record evaluation. ConfBench variants do not add independent
suppliers.

The real-manifest runner checks complete header and line-item key sets and rejects
byte-identical files. Related scans and degraded derivatives still require
supplier and layout grouping before the run. Its correction proxy reports
incorrect header fields and unmatched rows on both sides. Use it to quantify
the extraction errors a reviewer would face. Human review time and final
accuracy still require observed review sessions.

A [small real full-record pilot](real-full-record-pilot.md) manually
transcribed the missing fields and rows on four original ConfBench PDFs.
The test covers two suppliers and leaves measured human review time open.
