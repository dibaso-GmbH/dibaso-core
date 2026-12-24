# Dibaso Core — Project Map

Auto-generated AST-derived index of every Python module. Run
`scripts/generate_project_map.py` to refresh.

## `.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Gated /v1/ai/demo routes: chat and NDJSON stream through AIRuntimeService, optionally against the testkit vLLM mock.
- **`main.py`** — agent_api composition root: AI demo, extension preview and master-data chat routes plus the inventory/invoice chat MVP.

## `apps/agent_api/tests`

- **`test_agent_api_health.py`** — agent_api /health answers without a database.
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.
- **`test_ai_error_envelope.py`** — AI runtime errors answer with their HTTP status and the catalog message in the request locale.

## `apps/core_api/alembic`

- **`env.py`** — Alembic environment for the core schema (version table ``alembic_version_core``).

## `apps/core_api/alembic/versions`

- **`0001_baseline.py`** — baseline framework schema
- **`0002_composition_framework.py`** — composition framework tables
- **`0003_collaboration_schema.py`** — collaboration schema
- **`0004_business_workflow_schema.py`** — business workflow schema
- **`0005_user_settings.py`** — user settings
- **`0006_omnibar_command_log.py`** — omnibar command log
- **`0007_deferrable_fk_for_pk_rename.py`** — Plan 100 P6 — DEFERRABLE FK conversion for entities supporting PK rename
- **`0008_native_workflow_engine_hardening.py`** — native workflow engine hardening
- **`0009_extension_artifact_ownership_ledger.py`** — extension artifact ownership ledger (plan 160 E0)
- **`0010_workflow_task_iteration.py`** — workflow task loop iteration column (plan 170 A0 / FIT-GAP-07)
- **`0011_extension_approval_binding.py`** — extension approval binding + append-only approval event log (plan 170 B1)
- **`0012_extension_snapshot_is_active.py`** — extension snapshot is_active flag (plan 170 F1 schema-drift fix)
- **`0013_reference_addresses.py`** — reference addresses and mdm.location.address_ref (plan 192 P2)
- **`0014_reference_address_numbers.py`** — reference address house-number forms (plan 192 P3)
- **`0017_collab_fanout.py`** — collab fan-out bookkeeping and mention lookup (plan 193 BUG-07, BUG-10)
- **`0018_rls_app_roles.py`** — RLS that holds for the non-superuser runtime roles (plan 193 BUG-01, BUG-22)
- **`0019_bank_tables_rls.py`** — Tenant RLS on the bank-account tables of revision 20260226_0003 (plan 193)
- **`0020_location_address_ref_checked_at.py`** — mdm.location.address_ref_checked_at (plan 192 P5)
- **`0021_street_alias.py`** — mdm.street_alias: steward-approved street spellings per tenant (plan 192 P6)
- **`0022_einvoice.py`** — einvoice.document and einvoice.event: the append-only e-invoice archive (plan 198 E1a)
- **`0023_organization_name_trgm.py`** — Trigram index on mdm.organization.legal_name_key for supplier match candidates (plan 200 P2)
- **`0024_tenant_setting.py`** — platform.tenant_setting: one JSON value per tenant and key, changed by tenant admins (plan 200 P4)
- **`0025_audit_event_log_insert_only.py`** — audit.event_log is insert-only for dibaso_app and dibaso_worker (plan 199 C2)
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_clearance_api.py`** — AI clearance routes (plan 199 C2): what a model may read of each field, the request to release one, and what models received.
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Core API composition root: pools, routers, middleware, extension runtimes and demo routes.
- **`push_api.py`** — Web push subscription and test-notification routes for the current principal.
- **`seed_demo.py`** — Migrator step: apply each example capsule's idempotent ``artifacts.demo_seed`` SQL when
- **`settings_api.py`** — Current-user settings routes: preferences, password reset and email change via Keycloak.
- **`tenant_settings_api.py`** — Tenant settings routes (plan 200 P4): tenant admins read and change the settings the domain packages declare.
- **`workflow_api.py`** — Workflow REST routes: definitions, runs and task actions over ``dibaso_workflows.control``.

## `apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences
- **`test_tenant_settings_api.py`** — Tenant settings routes (plan 200 P4): only declared keys, only their type, only tenant admins.

## `apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — edge_gateway — scaffold for the edge/robotics integration surface; dispatch is a stub.

## `apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — enterprise_core_gateway — optional authenticated facade that delegates to EnterpriseCoreClient.

## `apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration jobs: fan notification events out to inboxes, mark inbox rows pushed, expire old delivery attempts.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, lifespan
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow loops of the job worker.

## `apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — MCP server: master-data and workflow tools over the deterministic core; tools return error dicts, never raise.

## `apps/mcp_server/tests`

- **`test_mcp_clearance.py`** — Every MCP tool registers through ``tool`` and every output property names a declared column or a class, so the AI data clearance decides it (plan 199 C1).
- **`test_mcp_http_security.py`** — HTTP layer of the MCP server: operator-allowed hosts reach the MCP transport, shared HTTP security applies.
- **`test_mcp_server_auth_helpers.py`** — Security context of an MCP tool call: bearer token and locale come from the HTTP request.
- **`test_mcp_workflow_tools.py`** — MCP tools without Docker: the approve_task gate (docs/architecture/mcp_task_approval_gate.md) and error dicts instead of raised errors.

## `apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Enterprise Core mock service — FastAPI app; the DB pool is created lazily and closed on shutdown.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — contract routes on seed data and vLLM-backed RAG routes; `X-Mock-Error-Mode` simulates failures.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Example-local stewardship workflow tests; the primary ones are tests/integration/test_customer_master_data_stewardship_api.py.

## `libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — Public API of the AI runtime: AIRuntimeService, request/response models, policies, config.
- **`circuit.py`** — Circuit breaker per (provider, model, operation): closed, open after failures, half-open.
- **`concurrency.py`** — Concurrency limit per (provider, model, operation): queue for a slot or reject when full.
- **`config.py`** — AI runtime config: DIBASO_AI_* env > settings.toml [ai] > model registry > defaults.
- **`deadlines.py`** — Per-call time budget from deadline_ms; spent budget raises AI_DEADLINE_EXCEEDED.
- **`errors.py`** — AI error codes: one table gives retryability and HTTP status, the catalog gives the text.
- **`models.py`** — Request, response and resilience models of the AI runtime, incl. the tool-calling contract.
- **`openai_compatible.py`** — OpenAI-compatible chat and streaming over httpx; upstream failures become AI error codes.
- **`policy.py`** — Resilience policy bundle an AIRuntimeService applies to every call.
- **`provider_base.py`** — Provider contract behind AIRuntimeService: chat, optionally streaming chat.
- **`retry.py`** — Jittered exponential backoff; an AIRuntimeError is retried only when it is retryable.
- **`runtime_service.py`** — AIRuntimeService: the one entry for LLM calls (circuit, concurrency, retry, fallback, stream).
- **`testing.py`** — Test helper: an OpenAI-compatible provider served in-process by an ASGI app.

## `libs/dibaso_collaboration/src/dibaso_collaboration`

- **`__init__.py`** — dibaso_collaboration — Shared Collaboration Foundation library.
- **`authorization.py`** — Visibility rules COLLAB-SEC-001..003: a thread is never wider than its resource, and external principals never see, nor are mentioned in, internal-only content.
- **`contracts.py`** — Request and response models of the collaboration API.
- **`models.py`** — Collaboration enums: visibility scopes, thread kinds and states, inbox delivery states, selector types, principal boundary.
- **`repository.py`** — Collaboration reads and notification writes; every query runs in ``rls_connection`` and binds the caller's tenant (and principal for inbox rows).
- **`selectors.py`** — Annotation selectors after the W3C Web Annotation model: one field rule table per selector type.
- **`services.py`** — Threads, comments and annotations: checked against the visibility rules, written, and announced as a ``collab.<kind>.created`` notification event.
- **`sse.py`** — Server-sent events for the caller's new inbox rows, polled every two seconds.

## `libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — Shared infrastructure for dibaso services: security context, RLS, errors, i18n and observability.
- **`errors.py`** — AppError, its HTTP status mapping and the FastAPI handlers that render the localised error envelope.
- **`http_security.py`** — HTTPS redirect, trusted hosts and HSTS for services behind the TLS-terminating Caddy, configured once at startup.
- **`jsonx.py`** — JSON through orjson: non-string keys allowed, naive datetimes serialised as UTC.
- **`matching.py`** — Fuzzy string matching backed by Rust, with Python fallbacks as the parity oracle.
- **`optional_deps.py`** — Re-exports asyncpg and pywebpush; both are declared dependencies of dibaso-common, so no fallback is needed.
- **`phonetic.py`** — Phonetic encoders (Soundex, Metaphone, Cologne) backed by Rust, with Python fallbacks as the parity oracle.
- **`responses.py`** — Default FastAPI response class; FastAPI >= 0.111 serialises via Pydantic, so ORJSONResponse is not needed.
- **`settings.py`** — Settings lookup: environment variable first, then ``settings.toml`` (read once per process), then the default.
- **`tenant_settings.py`** — Tenant settings (plan 200 P4): one JSON value per tenant and key in platform.tenant_setting; every change is audited.

## `libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — Postgres pool, RLS connection and SQLAlchemy metadata.
- **`pool.py`** — Postgres DSN from ``DATABASE_*`` env vars over the ``[database]`` table of settings.toml, and the asyncpg pool.
- **`rls.py`** — RLS connection: one transaction whose ``app.*`` settings carry the caller's tenant, principal, roles and scopes.
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — SQLAlchemy Core metadata of the framework tables, read by Alembic and the query-catalog introspection.

## `libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — AppError message templates: ``<locale>.json`` in this directory plus extension-registered catalogs.

## `libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform event envelope and categories.
- **`categories.py`** — Coarse categories that route and filter platform events; event types live in their libraries.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry: a code such as ``de-DE`` selects the message language and the regional formats.
- **`formatters.py`** — Dates, numbers and currency in the conventions of a locale code, e.g. ``format_number(1234.5, "de-DE")`` -> ``1.234,5``.

## `libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — Web Push delivery for collaboration notifications.
- **`web_push.py`** — Web Push (VAPID) configuration, subscription validation, payload building and delivery.

## `libs/dibaso_common/src/dibaso_common/observability`

- **`__init__.py`** — Logging, metrics, tracing, redaction and request correlation shared by every service.
- **`audit.py`** — Audit-log writer that stamps the current request and trace ids into the payload.
- **`config.py`** — Observability settings read once per service from settings.toml and the environment.
- **`context.py`** — Per-request correlation context (request, trace and span ids) held in a context variable.
- **`logging.py`** — Root logging setup: one JSON line per record with redacted payloads, written by the Rust formatter when the module is installed and with the same text by the Python formatter otherwise.
- **`metrics.py`** — Prometheus metrics shared by every service and the recorders that update them.
- **`middleware.py`** — Middleware that binds request/trace ids, echoes them in response headers and records HTTP metrics.
- **`operators.py`** — ``log_call`` and ``logged_block``: structured ``<event>.start`` / ``.end`` / ``.error`` records with duration.
- **`redaction.py`** — Masks or drops values under sensitive keys before they reach logs, spans or error envelopes; a UUID, Decimal, date, time, Enum or path becomes text, and any other value that is not a JSON type becomes its type name.
- **`tracing.py`** — OpenTelemetry setup, W3C traceparent handling and redacted spans.

## `libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Which UI label keys and AppError codes the framework owns and which prefixes each extension declares.
- **`catalog.py`** — Locale-keyed text catalog: bundled ``<locale>.json`` base files plus extension entries that carry their owner.
- **`prefix_registry.py`** — Framework-reserved key/code prefixes and the registry of prefixes extensions own (plan 160 E1).

## `libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — Interpreter threading mode and the CPU executor chosen from it.
- **`executors.py`** — Executor for CPU-bound work.
- **`free_threading.py`** — Detects a free-threaded (GIL-optional) interpreter build and whether the GIL is on at runtime.

## `libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — Security context, auth dependencies and Keycloak adapters.
- **`clearance.py`** — AI data clearance (plan 199): the level a model in a zone gets of a column, a payload filtered by it, and the audit record of what a model call carried.
- **`deps.py`** — FastAPI dependencies that build the SecurityContext from a Keycloak JWT (or dev headers) and gate roles.
- **`guardrails.py`** — Startup check that refuses dev auth or disabled audience checks outside local/dev/test.
- **`keycloak.py`** — Keycloak RS256 JWT verification against the realm JWKS (cached for ten minutes).
- **`keycloak_account.py`** — User-facing Keycloak account console links for the configured realm.
- **`keycloak_admin.py`** — Backend-only Keycloak Admin REST adapter for ``apps/core_api/settings_api.py``.
- **`rate_limit.py`** — In-process sliding-window rate limiter keyed by string, e.g. per principal for Keycloak action e-mails.
- **`security_context.py`** — The validated caller of a request, built from Keycloak JWT claims or dev headers.

## `libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Registry of external services (health, capabilities, availability); a new service only needs a ServiceDescriptor.
- **`cache.py`** — Thread-safe TTL cache of service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature gates for routes that depend on an external service.
- **`probe.py`** — Health and capability probe of one external service over HTTP.
- **`registry.py`** — Process-wide registry of external services and their cached availability.

## `libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog (entity titles, field labels, dialog text: everything user-visible that is not an AppError).

## `libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — Extension composition: package discovery, activation planning and execution, runtime i18n/UI loading.
- **`activator.py`** — Builds activation plans and runs a staged activation: migrations, test-run rows, snapshot publication.
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`ai_release.py`** — Release of a column toward external AI models (plan 199 C2).
- **`api.py`** — Composition HTTP API: list packages and bundles, plan and activate a bundle, promote an activation.
- **`conflict_detector.py`** — Hard and soft conflicts between the artifacts of the selected packages.
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Parses extension.yaml and bundle.yaml into the composition model.
- **`merger.py`** — Merges the ordered packages' artifacts into one effective snapshot.
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Applies an activation's migration SQL once per extension version, failing on checksum drift.
- **`models.py`** — Data model of extension packages, bundles, conflicts, snapshots and activation plans.
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Deterministic dependency order of the selected packages.
- **`registry.py`** — Discovers extension packages and bundles on disk and looks them up by id and version.
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — ``sha256:<hex>`` checksums of extension files, migration SQL and capsules.
- **`snapshot.py`** — Publishes the effective extension snapshot as the tenant's active runtime snapshot.
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — JSON-schema and bundle-level validation of extension manifests.
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3), executor layer, not the deterministic zone.
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `libs/dibaso_einvoice/src/dibaso_einvoice`

- **`__init__.py`** — E-invoice formats (plan 198): decode an inbound XRechnung (UBL) into the EN 16931 model with plausibility findings.
- **`checks.py`** — Plausibility checks on the decoded invoice.
- **`detect.py`** — Safe parsing and format recognition of an inbound e-invoice: XRechnung UBL Invoice and CreditNote, also inside a Peppol SBDH envelope; CII and PDF are recognised and refused.
- **`inbound.py`** — Inbound e-invoices (plan 198 E1a, plan 200 P3/P4): receipt into the append-only archive, its routes and the einvoice-inbound system steps.
- **`model.py`** — Pydantic model of an XRechnung invoice (EN 16931 semantic model + XRechnung 3.0 extension).
- **`payment_terms.py`** — BT-20 Zahlungsbedingungen: Skonto lines in the XRechnung syntax (BR-DE-18).
- **`ubl.py`** — Reader for XRechnung in UBL 2.1 syntax (Invoice and CreditNote).
- **`validation.py`** — KoSIT validator client (plan 198 E0b): posts an e-invoice to the validator daemon and returns its verdict, messages and report.

## `libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core, with circuit breaker and trace propagation.

## `libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Example customer domain plugged into the framework; only apps/*/main.py wires it in.
- **`_customer_sql.py`** — Customer schema, list-query and record SQL helpers over an RLS-scoped asyncpg connection.
- **`customer_ui_plugin.py`** — Customer entity plugin for dibaso_ui_runtime (schema, read, write, rename, delete, omnibar).
- **`extension_previews.py`** — Previews of the customer extension packages under examples/ (notes, LinkedIn, bank accounts, notes+LinkedIn bundle) and their routes.
- **`extensions_model.py`** — Deterministic ordering and conflict detection for field/UI/tool extension manifests in the preview examples.
- **`master_data.py`** — Master-data contact example: normalize, score against existing persons, then merge, flag for review or create.
- **`master_data_chat.py`** — HITL chat example: create a contact from a chat message and hold possible duplicates for human review.
- **`rust_hooks.py`** — Contact normalization: Rust backend with a pure-Python fallback, and place aliases.
- **`session_api.py`** — Session routes: the caller's principal, tenancy, roles, scopes and feature flags.
- **`sqlalchemy_models.py`** — SQLAlchemy Core metadata for the example platform/mdm tables, mirrored by the query catalog.
- **`ui_action_flows.py`** — UI action example routes: omnibar intent routing, report jobs and HITL approve/reject on workflow tables.

## `libs/dibaso_party/src/dibaso_party`

- **`__init__.py`** — Party matching (plan 200): name keys and duplicate scoring shared by master data and e-invoices.
- **`organizations.py`** — Organizations in mdm: ranked match candidates for a name, VAT ID and address, and the creation of a new one with its role and location.
- **`scoring.py`** — Duplicate scoring: persons by phonetic surname, given names and address; organizations by VAT ID, name key and address.
- **`text.py`** — Name text keys: accents stripped, canonical upper-case tokens and the Cologne phonetic code.

## `libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, catalog writer, and validation for the query catalog.
- **`compiler.py`** — Compile source-controlled query specs into read-only QueryContract entries.
- **`repository.py`** — Store compiled query contracts in platform.query_catalog.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.

## `libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Merge all metadata scans and write platform.column_catalog / platform.relationship_catalog.
- **`extension_scan.py`** — Read extension-owned columns and relationships from a CCF snapshot's metadata_patches.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData (Column.info) into column and foreign-key relationship entries.

## `libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — Test infrastructure, kept out of dibaso_common so services never pull Docker or Testcontainers.
- **`postgres_env.py`** — One Postgres container per test session; each test gets a fresh database built from the initdb SQL.
- **`vllm_openai_mock.py`** — Offline OpenAI-compatible (vLLM) mock: chat, streaming, tool calls, embeddings and failure modes.

## `libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — Manifest-driven framework, extension and bundle test suites.
- **`manifest.py`** — Parse and validate a ``dibaso-suite-manifest/v1`` suite manifest.
- **`runner.py`** — Run each test case of a SuiteManifest as a subprocess; the suite passes when every required case passes.

## `libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

- **`__init__.py`** — Framework-level generic entity UI runtime; example domain plugins in dibaso_examples register against it, never the reverse.
- **`alias_service.py`** — ``ui.entity_identifier_alias``: old PK / business-key values stay resolvable after a rename without rewriting append-only history.
- **`bootstrap.py`** — Composition-root entry point: builds the registry, card-view overlay and ``/v1/ui`` router once at startup.
- **`captcha_service.py`** — In-process math CAPTCHA: one-shot ``a + b`` challenges with a TTL; not shared across workers (bootstrap warns).
- **`cascade_discovery.py`** — Delete cascade discovery: FK children from pg_constraint plus append-only history rows, reported and never mutated; a history table the schema lacks counts as zero.
- **`collision_guard.py`** — Refuses startup when two ``/v1/ui`` routes share a (method, path), since FastAPI silently serves the first; ``DIBASO_ALLOW_ROUTE_COLLISIONS=1`` downgrades to a warning.
- **`default_card_view.py`** — Read-only card view synthesised from the entity schema and the role profile's default columns, for plugins without a curated one.
- **`delete_service.py`** — Generic entity delete: RLS-bound cascade preview with a single-use token, then a guarded commit that audits and notifies.
- **`etag.py`** — The one etag of the UI runtime: SHA-256 over canonical JSON (sorted keys, no whitespace, UTF-8) of the full record, via Rust when available.
- **`fk_discovery.py`** — FK children of a table from pg_constraint, for PK renames: they must be deferrable, and append-only history tables are never rewritten (old ids resolve through ``ui.entity_identifier_alias``).
- **`models.py`** — Pydantic request bodies of the generic ``/v1/ui`` routes.
- **`omnibar.py`** — Omnibar service: dispatches a query to per-entity resolvers (first non-None result wins, else a generic search intent) and logs every command to ``ui.omnibar_command_log``.
- **`omnibar_router.py`** — HTTP surface of the omnibar: history, clear history, resolve.
- **`policy.py`** — Per-operation entity authorization: ``EntityPolicy`` denies every data operation unless a plugin overrides it; preference access is always the caller's own.
- **`prefs_service.py`** — Per-user view preferences, stored sparsely: ``ui.user_view_preference`` holds only the diff to the role-profile defaults and no row when there is none; reads return the merged result.
- **`preview_tokens.py`** — In-process, single-use delete preview tokens with a TTL, binding a commit to the cascade the user previewed; not shared across workers.
- **`pseudo_locale.py`** — The ``en-XA`` QA pseudo-locale, derived deterministically from English: accented letters expose hardcoded strings, ~40% padding exposes truncation, ``{placeholders}`` stay verbatim.
- **`reader.py`** — EntityReader protocol: list records and read one by primary key; the runtime adds the etag.
- **`registry.py`** — EntityRegistry: the entities the generic ``/v1/ui`` routes accept, with each plugin's capabilities.
- **`router.py`** — FastAPI router factory for the generic ``/v1/ui`` entity routes; plugins register on the shared registry before requests arrive.
- **`schema_provider.py`** — SchemaProvider protocol: a plugin returns its entity schema, list view, card view and role profile as JSON-compatible dicts.
- **`ui_overlay.py`** — In-process registry of extension ``*.ui.diff.json`` patches, keyed by extension for clean uninstall; a diff whose ``form`` is ``"<entity>_detail"`` patches that entity's card view.
- **`validators.py`** — Server-side FieldSchema validation: a failed rule raises its declared ``errorCode``, else ``VALIDATION_FAILED``; None values and unknown rule kinds pass.
- **`writer.py`** — EntityWriter and RenameCapability protocols; the runtime checks etag and field validation before calling them.

## `libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control plane shared by the HTTP API and the MCP server: start, decide, resume and rewind runs.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`measure.py`** — Measure of cases with and without a person (plan 213 M1, M3): counts for one definition and period, and for each human task its wait time and the false terms of the edges its gateway examined first.
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay and interpreter versioning: replay checks, ``patched()`` gates and the event projection.
- **`runtime.py`** — Core workflow runtime logic: readiness, CEL gateways, retry timing and run status, as pure functions.
- **`scheduler.py`** — Scheduler primitives: claim, attempt, complete/fail, sweeps, run events and DAG materialisation.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, engine-neutral envelopes and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral, JSON-serialisable approval payloads (plan 170 A3) for any approval workflow.
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts: the only coupling between the native runtime and any future adapter.
- **`statuses.py`** — Workflow run/task status enums and their metadata (terminality, outcome, badge colour, i18n key).

## `libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs one LLM call through dibaso_ai_runtime.AIRuntimeService (no raw httpx or SDKs).
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (executor layer): JSON-schema-described tools whose arguments and outputs are validated around every call.

## `scripts`

- **`_release_common.py`** — Paths banned from a release artifact, matched per path segment at any depth (package_release, verify_artifact).
- **`audit_readme_dates.py`** — Exit 1 if a README's **Last reviewed:** date predates its last git commit; --fix rewrites those dates.
- **`backfill_phonetic_columns.py`** — Recompute the name keys of every mdm.person row from first_name and last_name with the Rust normaliser,
- **`bench_workflow_projection.py`** — Median ms per call of the Python fallback vs the Rust binding for workflow event projection (R09) at
- **`check_devel_plans.py`** — Lint _devel/ (plan 110 P1): only YAML plans plus README.md, unique NNN_ prefixes not reused from
- **`check_lockfiles.py`** — Fail unless uv.lock and pnpm-lock.yaml in the working directory are real resolved lockfiles.
- **`check_markdown_links.py`** — Exit 1 on relative markdown links that point to missing files.
- **`check_no_hardcoded_strings.py`** — Grep guard (plan 120 P5, 152 P3): English text in user-facing Svelte files that bypasses t(...).
- **`check_router_prefixes.py`** — Fail CI on two APIRouter(prefix=...) declarations with the same prefix under apps/ and libs/.
- **`check_ui_dom.py`** — Live-stack SSR probe: fetch UI pages and count data-testid attributes on real elements (html.parser).
- **`compute_extension_checksums.py`** — Set (or with --check verify) artifacts.migrations[].checksum = sha256:<hex> of each SQL file in every
- **`generate_project_map.py`** — Rewrite PROJECT_MAP.md: every Python module with its docstring's first line or its first top-level names.
- **`generate_query_catalog.py`** — Compile the query catalog from SQLAlchemy metadata and query specs into an extension snapshot.
- **`generate_readme_index.py`** — Generate README_INDEX.md (or AGENT_CHECKLIST_INDEX.md with --checklists); --check fails when it is stale.
- **`generate_vapid_keys.py`** — Print a fresh Web Push VAPID keypair as DIBASO_WEB_PUSH_VAPID_* env lines plus the PEM private key.
- **`import_geonames_aliases.py`** — Idempotently load GeoNames populated places and their alternate names into mdm.semantic_place(_alias).
- **`measure_cases.py`** — Print the measure of plan 213 (M1, M3) for one tenant, workflow definition and period: the counts, then one line per human task node, gateway and reason with the number of tasks and the median wait in seconds; no row, no name and no actor.
- **`package_release.py`** — Zip the repo into a release artifact without banned paths and inject a fresh artifact-manifest.json.
- **`verify_artifact.py`** — Verify a release zip: required files and docs, no banned paths, manifest count, real lockfiles, compose services, v0.1.0 notes.
- **`verify_skill_registry.py`** — Regenerate the skill registry into a temp dir; exit 1 on drift from or invalid entries in the checked-in catalogs.

## `scripts/contract_graph`

- **`__init__.py`** — Contract graph (plan 181): extracted repo facts checked against contracts/topology.yaml, ratcheted by contracts/baseline.json.
- **`__main__.py`** — Contract graph CLI (plan 181).
- **`extract_py_routes.py`** — Extract FastAPI routes per service by AST: route decorators, include_router chains and the
- **`extract_ui_calls.py`** — Extract UI HTTP calls, navigation links (goto, href), SvelteKit pages and SvelteKit endpoints by
- **`model.py`** — Contract graph model: nodes, edges and violations with deterministic JSON serialisation.
- **`rules_routes.py`** — Route rules: CG-ROUTE-001 (a UI call reaches a route of the service its proxy prefix targets),

## `scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `scripts/skill_extractor`

- **`__init__.py`** — Skill extractor: governed extraction of agent tool schemas and repo catalogs.
- **`__main__.py`** — Skill extractor CLI: scan the repo per specialist role and write tool schemas, report and catalogs.
- **`component_catalog.py`** — Component catalog: purpose, scope, status, phase, stable surfaces and test command per component.
- **`emitter.py`** — Turn classified findings into OpenAI, Anthropic or MCP tool schemas with JSON Schema parameters.
- **`models.py`** — Dataclasses and enums shared by the skill extraction pipeline (stdlib only).
- **`policy.py`** — Extraction policy: reject blocked paths, private names and future-phase work; flag scaffolds and SQL mutations.
- **`preflight.py`** — Repo cartographer: discover apps, libs, packages, crates, examples and infra components.
- **`prompt_catalog.py`** — Prompt catalog: docs/agents/examples/*.md with workflow scope and the tools each prompt mentions.
- **`resource_catalog.py`** — Resource catalog: authoritative docs, checklists, contracts, manifests and query specs by priority rank.
- **`scanner.py`** — Extract routes, MCP tools, Pydantic models and exports from Python (AST) and PyO3 bindings from Rust (regex).

## `tests`

- **`conftest.py`** — Shared fixtures: one Postgres container per session, a fresh initdb database per test, seeds and dev auth.

## `tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_ai_clearance_policy.py`** — Plan 199 C1: ``policy/ai_clearance/clearance.rego`` and ``ai_level`` give the same level for every case.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime router against stub plugins, without a database.
- **`test_ui_shell_backend_routing.py`** — Plan 180 F1-F3: the UI shell's workflow loaders, service diagnostics and HITL calls reach the

## `tests/e2e`

- **`run_scenarios.py`** — End-to-end scenarios against the dev-fast stack; prints a summary and writes tests/e2e/last_run.json.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `tests/integration`

- **`conftest.py`** — Integration fixtures: ``ui_app`` mounts the UI runtime, ``migrated_pool`` is a pool on a database at Alembic head, ``validator_url`` serves the KoSIT validator container.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows, test_street_alias_resolves_for_its_tenant_only
- **`test_address_ref_backfill.py`** — Address-ref backfill after a reference load and the steward review it opens (plan 192 P5).
- **`test_ai_clearance_api.py`** — /v1/ai/clearance (plan 199 C2): the levels of each field, the release request, and what models received, summed per purpose, recipient, zone and field.
- **`test_ai_clearance_record.py`** — The AI clearance record (plan 199 C2): written by the application role, readable by its tenant only, never rewritten.
- **`test_ai_field_release.py`** — ai-field-release (plan 199 C2): a tenant admin other than the requester releases a column toward external models until a day; nobody else can.
- **`test_ai_runtime_demo_api.py`** — agent_api AI demo chat answers through the OpenAI-compatible offline mock.
- **`test_ai_runtime_metrics.py`** — An AI demo call shows up in agent_api's Prometheus metrics with provider and model labels.
- **`test_ai_runtime_retry_fallback.py`** — AI demo chat maps each mock failure mode to its AppError and succeeds in ``ok`` mode.
- **`test_ai_runtime_streaming.py`** — AI demo stream endpoint returns NDJSON chunks and survives an aborted upstream stream.
- **`test_ai_runtime_trace_correlation.py`** — agent_api echoes x-request-id and returns a traceparent on an AI demo call.
- **`test_ai_step_db_path.py`** — A stored definition with ai_step nodes runs through the job worker with a fake AIRuntimeService (plan 192 P6 D0).
- **`test_ai_step_executor_onprem.py`** — Live integration test against on-prem vLLM endpoint.
- **`test_alembic_customer_notes_revision.py`** — Defines: test_alembic_revision_adds_notes_column
- **`test_all_services_health_metrics.py`** — Defines: test_services_expose_metrics_or_health_in_source
- **`test_audit_trace_linking.py`** — Defines: test_write_audit_event_persists_trace
- **`test_backfill_phonetic_columns.py`** — backfill_phonetic_columns against Postgres.
- **`test_collab_content.py`** — Comments and annotations survive the round trip through their jsonb columns.
- **`test_collab_notifications.py`** — Notification flow against a migrated Postgres: fan-out, push, cleanup, migration 0017, inbox and SSE.
- **`test_collab_security.py`** — COLLAB-SEC-001..003 on the production read and write paths, as the RLS-bound ``dibaso_app`` role.
- **`test_core_composition_framework_api.py`** — Extension plan and activate endpoints of core_api: bundle plan, persisted snapshot and activation.
- **`test_customer_extension_previews.py`** — Extension preview routes: specs on core_api, prompt previews on agent_api, each returning the package artifacts.
- **`test_customer_linkedin_extension_migration.py`** — Defines: test_customer_linkedin_example_includes_real_alembic_revision
- **`test_customer_master_data_stewardship_api.py`** — Integration tests for the Customer Master Data Stewardship flagship workflow — API paths.
- **`test_customer_master_data_stewardship_mcp.py`** — Customer master-data stewardship through the MCP tools, called as the MCP server runs them.
- **`test_customer_notes_extension_migration.py`** — Defines: test_customer_notes_example_includes_real_alembic_revision
- **`test_customer_ui_plugin.py`** — Integration tests for the customer_ui_plugin against a live DB.
- **`test_customer_vendor_bank_accounts_extension_migration.py`** — Defines: test_customer_vendor_bank_accounts_example_includes_real_alembic_revision
- **`test_einvoice_inbound.py`** — Inbound e-invoice receipt (plans 198 E1a, 200): archive once, KoSIT validation, supplier match, the supplier review, the self-approval setting, an archive the app role cannot change, and the measure of cases with and without a person (plan 213 G0).
- **`test_einvoice_validator.py`** — KoSIT validator container (infra/kosit) through dibaso_einvoice.validate: the recorded verdicts of the test suite hold live, a missing buyer reference is rejected, faults are AppErrors.
- **`test_enterprise_core_capabilities.py`** — Integration tests — capability probe and ServiceRegistry.
- **`test_enterprise_core_graceful_degradation.py`** — Integration tests — graceful degradation when Enterprise Core is unavailable.
- **`test_enterprise_core_mock_context.py`** — Integration — the Enterprise Core mock builds its RAG context from a real dibaso schema.
- **`test_enterprise_core_mock_integration.py`** — Integration tests — Enterprise Core mock + client end-to-end.
- **`test_entity_identifier_alias_ddl.py`** — DDL sanity tests for ui.entity_identifier_alias.
- **`test_error_envelope_redaction.py`** — AI error envelopes carry a request id and never echo the provider API key.
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — extension_activation to workflow_run binding and the append-only approval ledger, as ``dibaso_app`` under RLS.
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_generate_query_catalog.py`** — generate_query_catalog write path against Postgres.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — MCP workflow tools against real Postgres: same invariants as core_api REST, and the approve_task gate end to end.
- **`test_metrics_endpoints.py`** — Every service app serves Prometheus metrics at /metrics.
- **`test_migration_initdb_parity.py`** — Alembic head has one catalog on fresh and pre-0018 initdb volumes and after a downgrade round trip.
- **`test_organization_candidates.py`** — Organization candidates from Postgres (plan 200 P2): trigram prefilter, VAT ID, one entry per party, and creation with role and shared location.
- **`test_query_catalog_db.py`** — Query catalog against Postgres, called the way its callers call it.
- **`test_request_context_headers.py`** — core_api stamps x-request-id and traceparent on /health and /metrics responses.
- **`test_rls_isolation.py`** — Tenant isolation under RLS, connected as the non-superuser ``dibaso_app``.
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — /v1/session reflects the dev-auth principal, tenancy, roles and scopes.
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_street_alias_proposals.py`** — AI street-alias proposals for unresolved locations and the steward review that stores them (plan 192 P6).
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Omnibar execute (report and HITL modes), report jobs and the HITL approve flow on core_api.
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_cascade_db.py`** — discover_cascade against the initdb schema, which has no collab.notification_event, inside an RLS transaction.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_omnibar_db.py`** — OmnibarService against Postgres: a resolver that fails in SQL must not break the others.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_compose_db_roles.py`** — Runtime services never connect as the database owner, so row-level security applies.
- **`test_dockerfiles.py`** — Service images run as uid/gid 10001 and declare a HEALTHCHECK that compose does not contradict (plan 191 F_containers).
- **`test_example_config_keys.py`** — settings.toml.example and .env.example list only keys something reads, and tls_mode matches the Caddyfile snippets (plan 193 BUG-24).
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `tests/load`

- **`test_ai_runtime_load.py`** — Bounded load on the agent_api AI demo endpoints with the offline mock; thresholds: docs/testing/phase1_load_thresholds.md.

## `tests/security`

- **`test_agent_authored_extension_abuse_cases.py`** — Red-team abuse cases for agent-authored extension capsules (plan 165 G6).
- **`test_agent_mutating_tool_needs_approval.py`** — H2 — an agent that requests a mutating tool cannot execute it inline.
- **`test_agent_shell_allowlist.py`** — H3 — shell.run argv allowlist + injection inertness.
- **`test_agent_shell_live_docker.py`** — H3 — LIVE DockerSandboxRunner test: must fail if runsc is missing.
- **`test_agent_shell_no_network.py`** — H3 — sandbox run-spec disables network (default-deny egress).
- **`test_agent_shell_sandbox_config.py`** — H3 — DockerSandboxRunner lockdown config + fail-closed without runsc.
- **`test_agent_shell_timeout.py`** — H3 — command exceeding wall budget -> WF_AGENT_SHELL_TIMEOUT, container torn down.
- **`test_agent_web_egress_allowlist.py`** — H2 — agent web egress allowlist (security).
- **`test_extension_approval_cannot_override_deny.py`** — F1 red-team — a destructive extension can NEVER reach human approval.
- **`test_rag_ingestion_requires_approval.py`** — A3 security test — RAG ingestion must not run before scan + policy + human

## `tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_clearance.py`** — AI data clearance (plan 199 C1, C3): levels per zone, the payload filter, and labels equal in manifest and model.
- **`test_ai_error_classification.py`** — Defines: test_every_ai_code_is_in_the_catalog, test_ai_error_reads_the_table
- **`test_ai_runtime_config.py`** — AI runtime config: env over settings.toml [ai] over the model registry over defaults.
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app, _provider, _call, test_upstream_failure_codes, test_malformed_body
- **`test_ai_runtime_service.py`** — AIRuntimeService resilience: retry, circuit breaker, fallback exhaustion, cancelled streams.
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor on the canonical task envelope, against the in-process vLLM mock or a fake service.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Only apps/*/main.py may import dibaso_examples; framework libs and other app modules get it injected (AGENTS.md, .importlinter).
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
- **`test_bank_account_extension_planner.py`** — The bank-accounts preview concurs with the notes and LinkedIn extensions and defaults to HITL promotion.
- **`test_catalog_ownership_isolation.py`** — Plan 100 P3/P7 guardrail: customer-owned keys/codes never live in base.
- **`test_check_markdown_links.py`** — check_markdown_links excludes directories by their path inside the root only.
- **`test_circuit_breaker.py`** — Defines: test_circuit_opens_after_threshold, test_circuit_stays_closed_under_threshold, test_circuit_resets_on_success, test_half_open_limits_trials
- **`test_collab_authorization.py`** — Unit tests for dibaso_collaboration.authorization.
- **`test_collab_contracts.py`** — Unit tests for dibaso_collaboration.contracts (Pydantic DTOs).
- **`test_collab_selectors.py`** — Unit tests for dibaso_collaboration.selectors.
- **`test_component_catalog.py`** — Unit tests for the component catalog generator.
- **`test_compose_garage_optional.py`** — Garage starts only with the `storage` compose profile and no other service waits for it (plan 193 D10-A).
- **`test_composition_error_meta.py`** — Every literal AppError in dibaso_composition passes the meta keys its en and de templates name.
- **`test_composition_observability.py`** — Unit tests for Phase 2 composition/activation observability (B3).
- **`test_concurrency_limits.py`** — Defines: test_concurrency_reject_mode_rejects_when_full
- **`test_contract_graph.py`** — Unit tests for the contract graph extractors and route rules (plan 181 P1/P2) on small fixtures.
- **`test_core_composition_framework.py`** — Defines: test_customer_master_data_bundle_discovery_is_versioned, test_customer_master_data_bundle_plan_is_deterministic, test_composition_plan_has_no_hard_conflicts_for_builtin_bundle, test_bundle_validation_requires_version_pin, test_discover_packages_rejects_duplicate_versioned_manifests
- **`test_customer_sql_query_builder.py`** — Defines: test_customer_list_queries_honor_sort_filter_and_pagination, test_customer_list_queries_support_or_filter_groups
- **`test_customer_ui_plugin_policy.py`** — Unit tests for the customer_ui_plugin policy + plugin assembly.
- **`test_customer_writer_rename.py`** — Plan 100 P2 — argument-validation tests for `_CustomerWriter` and
- **`test_db_sql.py`** — ident_sql fills a literal SQL template with quoted identifiers only.
- **`test_deadlines.py`** — Defines: test_deadline_expires_when_no_time_left, test_deadline_remaining_decreases, test_deadline_with_large_budget
- **`test_delete_immutability.py`** — Plan 100 P5: delete-path audit/notification immutability invariants.
- **`test_dev_stack_http_security.py`** — The example env and the dev-secure overlay let ui-shell call core-api at http://core-api:8010 (plan 193 BUG-20) and each image HEALTHCHECK reach its service on localhost (plan 191 F_containers).
- **`test_einvoice_decoder.py`** — dibaso_einvoice decoder: input safety, EN 16931 mapping, and the same verdict as the KoSIT validator on its test suite and on faulty variants.
- **`test_einvoice_payment_terms.py`** — dibaso_einvoice Skonto syntax of XRechnung payment terms (BR-DE-18).
- **`test_error_code_catalog_coverage.py`** — Guardrail: every ``AppError("CODE")`` raised and every ``AdmissionReason("CODE")``
- **`test_error_message_contributors.py`** — Tests for composed AppError message catalog contributors (plan 030).
- **`test_error_messages.py`** — Tests for error message resolution with locale fallback.
- **`test_event_envelope.py`** — Unit tests for dibaso_common.eventing (EventEnvelope + EventCategory).
- **`test_example_workflows_compile.py`** — Compile every YAML in ``examples/workflows/`` against the native engine.
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Execution plans of the customer extension previews: deterministic order, reported conflicts, overrides.
- **`test_extension_preview_access.py`** — Extension preview routes need an authenticated principal and reject unsupported prompts with an AppError.
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_generate_project_map.py`** — generate_project_map output does not depend on the filesystem's directory listing order.
- **`test_generate_query_catalog.py`** — generate_query_catalog dry run and the Makefile catalog-audit recipe.
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
- **`test_job_worker_example_metadata.py`** — job_worker runs execute_activation, so its composition root must hand the example metadata to the catalog recompile.
- **`test_locale_config.py`** — Tests for the locale configuration registry.
- **`test_locale_formatters.py`** — Tests for locale-aware formatters.
- **`test_match_scoring.py`** — Unit tests for the match scoring pipeline (L7).
- **`test_measure_cases_script.py`** — Plan 213 G2: the measure script prints each character that is not printable as an escape, because a tenant user writes the node keys and the conditions.
- **`test_metrics_contract.py`** — Defines: test_metric_symbols_exist
- **`test_migration_separation.py`** — Tests for Alembic / CCF migration separation (W6).
- **`test_normalization_parity.py`** — Cross-backend parity tests for normalization and Cologne phonetic.
- **`test_observability_context.py`** — Defines: test_request_context_roundtrip
- **`test_observability_logging.py`** — Defines: test_json_formatter_contains_expected_fields, test_python_formatter_writes_the_text_of_the_rust_formatter, test_python_formatter_refuses_a_status_code_outside_u16, test_formatter_writes_a_payload_value_that_is_not_json_as_text
- **`test_observability_metrics.py`** — Defines: test_metrics_response_contains_prometheus_payload
- **`test_observability_operators.py`** — Tests for the structured-call logging operator.
- **`test_observability_redaction.py`** — Defines: Creds, Key, Level, test_redacts_sensitive_fields, test_a_value_that_is_not_json_becomes_text_or_its_type_name
- **`test_omnibar_service.py`** — OmnibarService with a stubbed pool: resolver registration, dispatch, search fallback, command logging, verb classifier.
- **`test_organization_matching.py`** — Organization keys and scoring (plan 200 P2): legal forms, umlaut spellings, word order, VAT IDs and addresses.
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_reference_address_loop.py`** — The reference address loop runs the address-ref backfill every cycle and survives its failure.
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity of the Rust bindings with their Python versions; the file is skipped when dibaso_rust is not installed.
- **`test_security_deps.py`** — Defines: test_get_security_context_in_dev_mode_reads_extended_headers, test_roles_and_scopes_are_extracted_from_claims, test_require_any_role_rejects_missing_role
- **`test_sql_classifier.py`** — Plan 160 E2b — parser-based SQL classifier tests.
- **`test_sqlalchemy_metadata.py`** — Defines: test_sqlalchemy_metadata_contains_customer_notes, test_sqlalchemy_metadata_contains_customer_linkedin_profile_url
- **`test_suite_runner_manifest.py`** — Unit tests for the suite runner manifest parser.
- **`test_system_step_registry.py`** — A1 unit tests — pluggable system_step handler registry.
- **`test_tool_registry.py`** — H2 — agent tool registry: register/resolve/clear; capability + approval flags.
- **`test_ui_messages_contributors.py`** — Tests for composed UI label catalog contributors (plan 030).
- **`test_ui_overlay.py`** — Unit tests for the runtime UI overlay registry (plan 162 R1).
- **`test_ui_router_collision_guard.py`** — Plan 120 P1 — route collision guard tests.
- **`test_ui_runtime_bootstrap.py`** — Unit tests for dibaso_ui_runtime.bootstrap and __init__ exports.
- **`test_ui_runtime_core.py`** — Unit tests for the generic dibaso_ui_runtime primitives.
- **`test_ui_runtime_edge_cases.py`** — Additional edge-case unit tests for dibaso_ui_runtime utilities.
- **`test_ui_runtime_status_codes.py`** — Pins the HTTP status app_error_status_code returns for every code in en.json and the plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_error_meta.py`** — Every literal ``AppError("CODE", meta={...})`` in dibaso_workflows fills every placeholder of its en/de template.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_hitl_metrics.py`** — HITL metrics: an approval gate counts a request; approve and reject observe the time since the task was created.
- **`test_workflow_measure.py`** — Plan 213 G1: the terms of a condition, the false terms of the edges that the engine examined before its choice, and the cases where the measure gives no reason.
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).
- **`test_workflow_worker_heartbeat.py`** — The job worker heartbeats a running attempt and turns swept attempts into task events (BUG-30).
