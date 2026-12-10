# dibaso_einvoice

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

E-invoices for the second business flagship, "E-Rechnung in & out" (plan `_devel/198_e_rechnung.yaml`).
Today: the format layer that reads an inbound XRechnung into the EN 16931 semantic model, the
client of the KoSIT validator that decides validity, and the receipt of inbound e-invoices into an
append-only archive. CII / ZUGFeRD, issuing, DATEV export and bank matching follow in plan 198.

## Purpose

- **Decode** (`decode(data)`): XRechnung 3.0 in UBL syntax, `Invoice` and `CreditNote`, also inside
  a Peppol Standard Business Document; returns `DecodedInvoice` (decoder info, invoice, findings).
  `to_dict` gives JSON without empty values; `json_schema()` describes it, with the BT/BG number,
  the German XRechnung term and the cardinality on every key.
- **Model** (`model.py`): syntax-neutral pydantic model of EN 16931 with the XRechnung extension
  (sub-lines, third-party payments). Nothing is required, so an incomplete invoice still decodes;
  amounts stay `Decimal` and serialize exactly as written.
- **Checks** (`checks.py`, `payment_terms.py`): plausibility findings with the KoSIT rule ids
  (BR-*, BR-CO-*, BR-DE-*, tax per category, decimals, Skonto syntax) and `DEC-*` findings of the
  reader (unmapped elements, unreadable numbers). They are a reading aid; the KoSIT validator
  decides validity.
- **Validation** (`validation.py`): `validate(client, xml)` posts to the KoSIT validator daemon
  (`infra/kosit`) and returns `Validation(accepted, messages, report)`; the report is the evidence
  to archive. Faults are `EINVOICE_VALIDATOR_UNAVAILABLE` and `EINVOICE_VALIDATOR_FAILED`.
- **Inbound** (`inbound.py`): `receive(pool, ctx, xml)` decodes (an unreadable file is refused and
  not archived), stores the bytes once per tenant in `einvoice.document` (retention to 31 December
  of the receipt year + 8) and starts the PLATFORM workflow `einvoice-inbound`
  (`examples/workflows/einvoice_inbound.yaml`) once per document. Routes, role `accounts_payable` or
  `tenant_admin`: `POST /v1/einvoice/inbound` (raw XML), `GET /v1/einvoice/documents/{id}`. System
  steps (`STEPS`, registered by `job_worker`): `einvoice.validate` (validator at
  `DIBASO_KOSIT_VALIDATOR_URL`, default `http://kosit-validator:8080`), `einvoice.match_supplier`
  (`dibaso_party.organizations.find_organizations` on the seller's name, VAT ID and address),
  `einvoice.decide`. A valid invoice with exactly one matching supplier is accepted; any other
  waits for an `accounts_payable` form review whose output is `decision` (`accept` or `reject`),
  `supplier_party_id` (a party id, or `new` to create the supplier from the seller) and `reason`.
  Validation and decision are rows of `einvoice.event`; the runtime roles may only SELECT and
  INSERT both tables.
- **Self-approval** (`SETTINGS`): tenant setting `einvoice-inbound.allow_self_approval`, default
  `false`. While false, the uploader cannot decide the review (`WF_APPROVAL_SELF_APPROVAL_FORBIDDEN`);
  it is read when the run starts. Tenant admins change it through `PUT /v1/tenant/settings/{key}`,
  which writes an audit event.
- **Input safety** (`detect.py`): oversize input, DOCTYPE and entity declarations (defusedxml) are
  refused; CII, ZUGFeRD / Factur-X XML and PDF are recognised and refused until their reader exists.
  Errors are `AppError` codes `EINVOICE_*`.

## Tests

`tests/unit/test_einvoice_decoder.py` decodes all 45 UBL invoices of the KoSIT XRechnung test
suite and four hand-made invoices (`tests/fixtures/einvoice/`), checks the output against the
JSON schema and requires the same rules and levels the KoSIT validator 1.6.3 reported for each
file; faulty variants of the hand-made invoices must give the validator's verdict too.

`tests/integration/test_einvoice_validator.py` builds `infra/kosit`, requires the recorded verdict
for every fixture from the live validator, and checks a rejection and both fault codes.
`tests/integration/test_einvoice_inbound.py` runs receipt, validation, supplier match (VAT ID,
spelling variant, near match, new supplier), rejection and the self-approval setting against that
container and proves `dibaso_app` cannot change the archive.
