# Dibaso Core — Project Map

Auto-generated AST-derived index of every Python module. Run
`scripts/generate_project_map.py` to refresh.

## `tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, dev_auth_headers

## `tests/contracts`

- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `tests/integration`

- **`test_ai_runtime_demo_api.py`** — Defines: test_ai_runtime_demo_chat_uses_openai_compatible_mock
- **`test_ai_runtime_metrics.py`** — Defines: test_ai_metrics_surface
- **`test_ai_runtime_retry_fallback.py`** — Defines: test_ai_demo_chat_returns_error_or_success_under_mock_failure_modes, test_ai_demo_chat_succeeds_with_ok_mock, test_ai_demo_chat_upstream_5xx_returns_error
- **`test_ai_runtime_streaming.py`** — Defines: test_ai_demo_stream_endpoint_returns_ndjson, test_ai_demo_stream_abort_returns_error
- **`test_ai_runtime_trace_correlation.py`** — Defines: test_request_id_and_traceparent_echo
- **`test_ai_step_executor_onprem.py`** — Live integration test against on-prem vLLM endpoint.
- **`test_alembic_customer_notes_revision.py`** — Defines: test_alembic_revision_adds_notes_column
- **`test_all_services_health_metrics.py`** — Defines: test_services_expose_metrics_or_health_in_source
- **`test_audit_trace_linking.py`** — Defines: test_write_audit_event_persists_trace
- **`test_collab_security.py`** — Security integration tests for the Collaboration Foundation.
- **`test_core_composition_framework_api.py`** — Defines: test_extensions_plan_endpoint_returns_bundle_plan, test_extensions_activate_endpoint_persists_plan_snapshot_and_activation
- **`test_customer_extension_bundle_pipeline.py`** — Defines: test_customer_bundle_execution_plan_is_deterministic_and_non_conflicting, test_customer_bundle_spec_endpoint_exposes_zero_downtime_plan
- **`test_customer_linkedin_extension_api.py`** — Defines: test_customer_linkedin_spec_endpoint_returns_generated_artifacts
- **`test_customer_linkedin_extension_chat_preview.py`** — Defines: test_customer_linkedin_from_prompt_returns_preview
- **`test_customer_linkedin_extension_migration.py`** — Defines: test_customer_linkedin_example_includes_real_alembic_revision
- **`test_customer_master_data_stewardship_api.py`** — Integration tests for the Customer Master Data Stewardship flagship workflow — API paths.
- **`test_customer_master_data_stewardship_mcp.py`** — Integration tests for the Customer Master Data Stewardship flagship workflow — MCP paths.
- **`test_customer_notes_extension_api.py`** — Defines: test_customer_notes_spec_endpoint_returns_generated_artifacts
- **`test_customer_notes_extension_chat_preview.py`** — Defines: test_customer_notes_from_prompt_returns_preview
- **`test_customer_notes_extension_migration.py`** — Defines: test_customer_notes_example_includes_real_alembic_revision
- **`test_customer_ui_plugin.py`** — Integration tests for the customer_ui_plugin against a live DB.
- **`test_customer_vendor_bank_accounts_extension_api.py`** — Defines: test_customer_vendor_bank_accounts_spec_endpoint_returns_full_artifacts
- **`test_customer_vendor_bank_accounts_extension_chat_preview.py`** — Defines: test_customer_vendor_bank_accounts_from_prompt_returns_preview
- **`test_customer_vendor_bank_accounts_extension_migration.py`** — Defines: test_customer_vendor_bank_accounts_example_includes_real_alembic_revision
- **`test_enterprise_core_capabilities.py`** — Integration tests — capability probe and ServiceRegistry.
- **`test_enterprise_core_graceful_degradation.py`** — Integration tests — graceful degradation when Enterprise Core is unavailable.
- **`test_enterprise_core_mock_integration.py`** — Integration tests — Enterprise Core mock + client end-to-end.
- **`test_entity_identifier_alias_ddl.py`** — DDL sanity tests for ui.entity_identifier_alias.
- **`test_error_envelope_redaction.py`** — Defines: test_error_envelope_does_not_leak_api_key, test_error_envelope_has_request_id
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).

## `tests/unit`

- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_bank_account_extension_planner.py`** — Defines: test_bank_account_extension_concurs_with_existing_customer_extensions, test_bank_account_example_defaults_to_hitl_promotion
- **`test_catalog_ownership_isolation.py`** — Plan 100 P3/P7 guardrail: customer-owned keys/codes never live in base.
- **`test_circuit_breaker.py`** — Defines: test_circuit_opens_after_threshold, test_circuit_stays_closed_under_threshold, test_circuit_resets_on_success, test_half_open_limits_trials
- **`test_collab_authorization.py`** — Unit tests for dibaso_collaboration.authorization.
- **`test_collab_contracts.py`** — Unit tests for dibaso_collaboration.contracts (Pydantic DTOs).
- **`test_collab_events.py`** — Unit tests for dibaso_collaboration.events.
- **`test_collab_selectors.py`** — Unit tests for dibaso_collaboration.selectors.
- **`test_component_catalog.py`** — Unit tests for the component catalog generator.
- **`test_composition_observability.py`** — Unit tests for Phase 2 composition/activation observability (B3).
- **`test_concurrency_limits.py`** — Defines: test_concurrency_reject_mode_rejects_when_full
- **`test_core_composition_framework.py`** — Defines: test_customer_master_data_bundle_discovery_is_versioned, test_customer_master_data_bundle_plan_is_deterministic, test_composition_plan_has_no_hard_conflicts_for_builtin_bundle, test_bundle_validation_requires_version_pin, test_discover_packages_rejects_duplicate_versioned_manifests
- **`test_customer_sql_query_builder.py`** — Defines: test_customer_list_queries_honor_sort_filter_and_pagination, test_customer_list_queries_support_or_filter_groups
- **`test_customer_ui_plugin_policy.py`** — Unit tests for the customer_ui_plugin policy + plugin assembly.
- **`test_customer_writer_rename.py`** — Plan 100 P2 — argument-validation tests for `_CustomerWriter` and
- **`test_deadlines.py`** — Defines: test_deadline_expires_when_no_time_left, test_deadline_remaining_decreases, test_deadline_with_large_budget
- **`test_delete_immutability.py`** — Plan 100 P5: delete-path audit/notification immutability invariants.
- **`test_error_code_catalog_coverage.py`** — Guardrail: every ``AppError("CODE")`` raised in libs/ or apps/ must have a
- **`test_error_message_contributors.py`** — Tests for composed AppError message catalog contributors (plan 030).
- **`test_error_messages.py`** — Tests for error message resolution with locale fallback.
- **`test_event_envelope.py`** — Unit tests for dibaso_common.eventing (EventEnvelope + EventCategory).
- **`test_example_workflows_compile.py`** — Compile every YAML in ``examples/workflows/`` against the native engine.
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_locale_config.py`** — Tests for the locale configuration registry.
- **`test_locale_formatters.py`** — Tests for locale-aware formatters.
- **`test_match_scoring.py`** — Unit tests for the match scoring pipeline (L7).
- **`test_metrics_contract.py`** — Defines: test_metric_symbols_exist
- **`test_migration_separation.py`** — Tests for Alembic / CCF migration separation (W6).
- **`test_normalization_parity.py`** — Cross-backend parity tests for normalization and Cologne phonetic.
- **`test_observability_context.py`** — Defines: test_request_context_roundtrip
- **`test_observability_logging.py`** — Defines: test_json_formatter_contains_expected_fields
- **`test_observability_metrics.py`** — Defines: test_metrics_response_contains_prometheus_payload
- **`test_observability_operators.py`** — Tests for the structured-call logging operator.
- **`test_observability_redaction.py`** — Defines: test_redacts_sensitive_fields
- **`test_omnibar_service.py`** — Plan 120 P6 — OmnibarService unit tests.
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_security_deps.py`** — Defines: test_get_security_context_in_dev_mode_reads_extended_headers, test_roles_and_scopes_are_extracted_from_claims, test_require_any_role_rejects_missing_role
- **`test_sqlalchemy_metadata.py`** — Defines: test_sqlalchemy_metadata_contains_customer_notes, test_sqlalchemy_metadata_contains_customer_linkedin_profile_url
- **`test_suite_runner_manifest.py`** — Unit tests for the suite runner manifest parser.
- **`test_ui_messages_contributors.py`** — Tests for composed UI label catalog contributors (plan 030).
- **`test_ui_router_collision_guard.py`** — Plan 120 P1 — route collision guard tests.
- **`test_ui_runtime_bootstrap.py`** — Unit tests for dibaso_ui_runtime.bootstrap and __init__ exports.
- **`test_ui_runtime_core.py`** — Unit tests for the generic dibaso_ui_runtime primitives.
- **`test_ui_runtime_edge_cases.py`** — Additional edge-case unit tests for dibaso_ui_runtime utilities.
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.

## `tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: lifespan, health, metrics, diagnostics_services, get_inventory
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`settings_api.py`** — Defines: set_pool, _require_pool, SettingsPreferencesPatch, EmailChangeRequest, _require_identity
- **`workflow_api.py`** — Workflow control plane API routes.

## `apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_settings_api.py`** — Defines: FakeConn, _dev_auth, test_get_settings_returns_profile_and_preferences, test_patch_preferences_updates_settings, test_patch_preferences_rejects_invalid_locale

## `apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `apps/core_api/alembic/versions`

- **`0001_baseline.py`** — baseline framework schema
- **`0002_composition_framework.py`** — composition framework tables
- **`0003_collaboration_schema.py`** — collaboration schema
- **`0004_business_workflow_schema.py`** — business workflow schema
- **`0005_user_settings.py`** — user settings
- **`0006_omnibar_command_log.py`** — omnibar command log
- **`0007_deferrable_fk_for_pk_rename.py`** — Plan 100 P6 — DEFERRABLE FK conversion for entities supporting PK rename
- **`0008_native_workflow_engine_hardening.py`** — native workflow engine hardening
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health

## `apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, check_inventory_levels, generate_unpaid_invoice_report, _extract_query_surname

## `apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata

## `libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, app_error_status_code, app_error_handler, unhandled_exception_handler, register_exception_handlers
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, AlembicUrlPair, to_sync_sqlalchemy_url, database_urls_from_env, select_run_events_by_trace

## `libs/dibaso_common/src/dibaso_common/observability`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`audit.py`** — Defines: make_audit_payload, write_audit_event
- **`config.py`** — Defines: ObservabilityConfig, load_observability_config
- **`context.py`** — Defines: RequestContext, new_request_id, new_trace_id, new_span_id, _hash_value
- **`logging.py`** — Defines: DibasoJsonFormatter, configure_logging
- **`metrics.py`** — Defines: record_http_request, record_ai_request, record_ai_retry, record_ai_fallback, set_ai_circuit_open
- **`middleware.py`** — Defines: RequestContextMiddleware
- **`operators.py`** — Async-call duration logging operator.
- **`redaction.py`** — Defines: _mask_text, redact_value, redact_mapping
- **`testing.py`** — Defines: reset_observability_context
- **`tracing.py`** — Defines: TraceContext, init_tracing, extract_or_create_trace_context, build_traceparent, get_current_trace_id

## `libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _require_jose, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`security_context.py`** — Defines: SecurityContext

## `libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_ui_label_catalogs, register_error_message_catalogs, register_ui_entities
- **`_customer_sql.py`** — Pure SQL/schema helpers for the customer domain.
- **`customer_extension_bundle.py`** — Defines: build_customer_bundle_example, customer_bundle_spec
- **`customer_linkedin_extension.py`** — Defines: _customer_linkedin_manifest, _customer_contact_badge_manifest, build_customer_linkedin_example, CustomerLinkedinFromPromptRequest, customer_linkedin_spec
- **`customer_notes_extension.py`** — Defines: _customer_notes_manifest, _customer_logistics_banner_manifest, _customer_notes_conflict_manifest, build_customer_notes_example, CustomerNotesFromPromptRequest
- **`customer_ui_plugin.py`** — Customer entity plugin for dibaso_ui_runtime.
- **`customer_vendor_bank_accounts_extension.py`** — Defines: _bank_manifest, _load_json, build_customer_vendor_bank_accounts_example, PromptRequest, customer_vendor_bank_accounts_spec
- **`extension_pipeline.py`** — Defines: _is_additive_sql, build_zero_downtime_delivery_pipeline
- **`extensions_model.py`** — Defines: ExtensionPatch, ExtensionManifest, ExtensionConflict, ExtensionExecutionPlan, _field_signature
- **`master_data.py`** — Defines: ContactCreateRequest, ContactCreateResponse, UpsertResult, _normalized_address_dict, _reset_place_alias_cache
- **`match_scoring.py`** — Match scoring pipeline — five-tier duplicate detection.
- **`rust_hooks.py`** — Defines: NameToken, ContactNormalization, ContactNormalizer, _strip_accents, _canonical_token
- **`session_api.py`** — Defines: get_session, get_session_claims
- **`sqlalchemy_models.py`** — _(no module docstring or top-level definitions)_
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, _migration_class, _load_sql, build_plan, _build_plan_impl
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`manifest.py`** — Defines: _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: ExtensionPackage, ExtensionBundle, Conflict, EffectiveSnapshot, ActivationPlan
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`validator.py`** — Defines: validate_package, validate_bundle

## `libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, DeadlineBudget, RetryPolicy, CircuitPolicy, ConcurrencyPolicy
- **`openai_compatible.py`** — Defines: build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

- **`__init__.py`** — dibaso_ui_runtime — framework-level generic entity UI runtime.
- **`alias_service.py`** — ui.entity_identifier_alias CRUD + lookup.
- **`bootstrap.py`** — Bootstrap helper — composition root calls this once at startup.
- **`captcha_service.py`** — In-process math-CAPTCHA service (DEV-ONLY for multi-replica).
- **`cascade_discovery.py`** — Cascade discovery for generic entity delete (P1 implementation).
- **`collision_guard.py`** — Route-collision guard for the generic UI runtime (plan 120 P1).
- **`default_card_view.py`** — Default CardView builder.
- **`delete_service.py`** — Generic delete service orchestrating preview + commit.
- **`etag.py`** — Canonical JSON + SHA-256 etag computation.
- **`fk_discovery.py`** — FK deferrability discovery via pg_constraint.
- **`labels_resolver.py`** — Thin wrapper over ``dibaso_common.ui_messages`` for the UI runtime.
- **`models.py`** — Pydantic response models for the generic /v1/ui routes.
- **`omnibar.py`** — Generic omnibar service.
- **`omnibar_router.py`** — Generic omnibar HTTP surface — plan 120 P6.
- **`policy.py`** — EntityPolicy ABC + DenyAllPolicy default.
- **`prefs_service.py`** — Sparse-override user preferences service.
- **`preview_tokens.py`** — In-process TTL store for delete preview tokens.
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `libs/dibaso_collaboration/src/dibaso_collaboration`

- **`__init__.py`** — dibaso_collaboration — Shared Collaboration Foundation library.
- **`authorization.py`** — Authorization helpers for the Collaboration Foundation.
- **`contracts.py`** — Pydantic request/response contracts for the Collaboration API.
- **`events.py`** — Collaboration-specific event wrappers around the platform EventEnvelope.
- **`models.py`** — Domain enums for the Collaboration Foundation.
- **`repository.py`** — Async repository functions for collaboration tables.
- **`selectors.py`** — W3C Web Annotation-inspired selector validation.
- **`services.py`** — High-level service functions that combine repository + authorization + events.
- **`sse.py`** — SSE helper for streaming collaboration events.
- **`testing.py`** — Test helpers and factories for collaboration fixtures.

## `libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor — not yet implemented in native runtime.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — sets task to WAITING_INPUT.
- **`robot_call.py`** — Robot call executor — STUB-ONLY in v1.
- **`system_step.py`** — System step executor — deterministic function execution.

## `libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `scripts/skill_extractor`

- **`__init__.py`** — DibasoCore Skill Extractor Swarm — governed repository-analysis pipeline.
- **`__main__.py`** — DibasoCore Skill Extractor Swarm — CLI entry point.
- **`component_catalog.py`** — Component catalog generator — maps every repo component with metadata.
- **`config.py`** — Load and validate the swarm configuration YAML.
- **`emitter.py`** — Schema emitter — format classified findings into tool schemas.
- **`models.py`** — Data models for the skill extraction pipeline.
- **`policy.py`** — Extraction policy engine — allowlist/blocklist enforcement and labeling.
- **`preflight.py`** — Repo cartographer — preflight step that builds the active repo map.
- **`prompt_catalog.py`** — Prompt catalog generator — indexes curated agent workflow prompts.
- **`resource_catalog.py`** — Resource catalog generator — indexes authoritative docs, contracts, manifests.
- **`scanner.py`** — AST-based function/model extraction for Python and Rust source files.
- **`source_map.py`** — Source map generator — provenance tracking for all catalog entries.
