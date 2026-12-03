# Full-record pilot on real broadcast invoices

Four one-page original PDFs from [Amazon ConfBench](https://huggingface.co/datasets/amazon/ConfBench)
were reviewed against the application's invoice schema. The publisher's
annotations cover a different schema. This pilot uses separately visually
transcribed references, prepared before running extraction. One supplier
template was assigned to development, and two different suppliers supplied
three held-out test invoices. An order summary was excluded because it was
not issued as an invoice. The local references and original PDFs contain
source business information and stay outside Git.

The annotations use the printed invoice identifier and date, the issuer,
the subtotal and the payable total. USD is inferred from the US documents
and printed dollar amounts. Unprinted tax and discounts are null. Signed
commission rows printed among the charges are entered as negative amounts.
Summary and prepayment lines are kept out of the charge rows. This schema
does not have a separate field for prepaid amounts.

Both app extraction approaches completed the pilot through Poppler or
local Apple Vision. Neither recovered a fully correct test record. Both
predicted zero line-item rows for eight reference rows. Rules had 14
incorrect header fields across the three test records and layout heuristics
had 12. The development threshold routed all three test records to
review. These counts are extraction and workload indicators. One visual
annotation pass and three test records yield no reliable population
estimate or measured human review time.

[Aggregate metrics](../results/real-fcc-full-record-pilot.json) ·
[Document IDs and checksums](../results/real-fcc-full-record-pilot-provenance.json)

To repeat the scoring, prepare the same local reference records under the
[real-manifest protocol](data.md#real-invoice-study), install Poppler and the
OCR adapter, then run:

```sh
python -m tools.benchmark --manifest var/full-record-pilot/manifest.json \
  --output var/full-record-pilot/results.json
```

## Partial-column table follow-up

The layout extractor now supports tables headed by a description and a line
amount when quantity or unit-price columns are absent. It preserves nulls
for absent values and retains the signed amount and its source region. A
record using this behaviour reports revision 1.1.0 and remains subject to
review under the existing release policy.

On the same three previously inspected invoices, the revised layout
extractor predicted eight rows and matched six under the existing rule
(75% precision and recall, up from zero matches). The six matched line
amounts were exact. Two predicted rows and two reference rows remained
unmatched. Header errors stayed at 12 and all three invoices still went
to review. This rerun measures improvement on the original pilot, which
has already informed development. It provides no fresh test of supplier
transfer or measured human review effort.

[Follow-up metrics](../results/real-fcc-partial-table-rerun.json)

## Review and export replay

Run the benchmark with `--review-replay` to apply the reference values
through the same correction, row editing, approval and export functions as
the web application. The replay retains exact rows and replaces unmatched
rows. It counts field edits, row additions and deletions, and approvals.

On the three pilot invoices, rules required 38 edits and row actions;
layout required 20. Both reached three correct approved records. Each
JSON export retained its original extraction, and each CSV matched its
approved line items. All approvals retained review flags with an audit
note. The replay uses known answers, and its action count depends on
the replacement strategy. It measures neither human accuracy nor human
review time.

[Review replay results](../results/real-fcc-review-replay.json)
