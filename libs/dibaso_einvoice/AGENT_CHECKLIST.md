# Agent Checklist — dibaso_einvoice

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-09

## Purpose

Guard rails for e-invoices (plan 198).

## Stop conditions
- No model output becomes an invoice, a posting or a supplier match without the KoSIT validator
  and, where plan 198 says so, a human decision. The decoder's findings never replace the validator.
- Never parse invoice XML with `xml.etree` directly; input goes through `detect.parse_invoice`
  (size limit, defusedxml, no DOCTYPE or entities).
- `einvoice.document` and `einvoice.event` stay append-only: no UPDATE or DELETE grant, no code
  that changes a stored row; a new state is a new event. Schema changes go to an Alembic migration
  and `infra/postgres/initdb/05_einvoice.sql` alike.
- Never import `dibaso_examples`; supplier matching goes through `dibaso_party`.
- A review decision reaches the run only through `dibaso_workflows.control` (`approve_task`,
  `reject_task`, `submit_task`), which hold the four-eyes check; never complete a review task by SQL.
- Never edit a KoSIT test-suite file in `tests/fixtures/einvoice/kosit/`; new cases are variants
  in the test module or new hand-made files whose validator result is recorded.

## Guardrails
- A new syntax (CII, ZUGFeRD / Factur-X, PDF/A-3) is a new reader module that fills the same
  `model.Invoice`; output, schema and checks stay unchanged.
- A check carries the KoSIT rule id and level; its expected result comes from a validator run, not
  from reading the rule text.
- A new XRechnung release: update the test suite and the recorded validator results together.

## See also

- `libs/dibaso_einvoice/README.md`
- `_devel/198_e_rechnung.yaml`
