# Hand-made invoices

Invoices written by hand in the structure an ERP export of XRechnung 3.0 produces (sample data,
no real companies). The KoSIT validator 1.6.3 with the XRechnung configuration 3.0.2 accepts all
of them without a message (`validator_results.json`).

| File | Case |
|---|---|
| rechnung_380_skonto.xml | Invoice 380, two VAT rates (19 % / 7 %), freight charge, Skonto line, SEPA credit transfer |
| gutschrift_381.xml | Credit note (UBL CreditNote) 381 referring to the invoice, due date in PaymentMeans |
| behoerde_leitweg_id.xml | Invoice to a public authority: Leitweg-ID as buyer reference and electronic address (0204), no buyer VAT ID |
| korrektur_384.xml | Corrected invoice 384 with invoice reference (BG-3) |
