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
