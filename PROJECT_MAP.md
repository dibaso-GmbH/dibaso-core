# Dibaso Core — Project Map

Auto-generated AST-derived index of every Python module. Run
`scripts/generate_project_map.py` to refresh.

## `tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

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

## `tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_query_catalog_db.py`** — Query catalog against Postgres, called the way its callers call it.
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for the snapshot-keyed query contract cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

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
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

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
- **`0009_extension_artifact_ownership_ledger.py`** — extension artifact ownership ledger (plan 160 E0)
- **`0010_workflow_task_iteration.py`** — workflow task loop iteration column (plan 170 A0 / FIT-GAP-07)
- **`0011_extension_approval_binding.py`** — extension approval binding + append-only approval event log (plan 170 B1)
- **`0012_extension_snapshot_is_active.py`** — extension snapshot is_active flag (plan 170 F1 schema-drift fix)
- **`0013_reference_addresses.py`** — reference addresses and mdm.location.address_ref (plan 192 P2)
- **`0014_reference_address_numbers.py`** — reference address house-number forms (plan 192 P3)
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25`

- **`rewrite_yaml.py`** — _(no module docstring or top-level definitions)_
- **`rewrite_yaml_2.py`** — _(no module docstring or top-level definitions)_

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/security`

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

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — Shared infrastructure for dibaso services: security context, RLS, errors, i18n and observability.
- **`errors.py`** — AppError, its HTTP status mapping and the FastAPI handlers that render the localised error envelope.
- **`http_security.py`** — HTTPS redirect, trusted hosts and HSTS for services behind the TLS-terminating Caddy, configured once at startup.
- **`jsonx.py`** — JSON through orjson: non-string keys allowed, naive datetimes serialised as UTC.
- **`matching.py`** — Fuzzy string matching backed by Rust, with Python fallbacks as the parity oracle.
- **`optional_deps.py`** — Re-exports asyncpg and pywebpush; both are declared dependencies of dibaso-common, so no fallback is needed.
- **`phonetic.py`** — Phonetic encoders (Soundex, Metaphone, Cologne) backed by Rust, with Python fallbacks as the parity oracle.
- **`responses.py`** — Default FastAPI response class; FastAPI >= 0.111 serialises via Pydantic, so ORJSONResponse is not needed.
- **`settings.py`** — Settings lookup: environment variable first, then ``settings.toml`` (read once per process), then the default.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform event envelope and categories.
- **`categories.py`** — Coarse categories that route and filter platform events; event types live in their libraries.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — AppError message templates: ``<locale>.json`` in this directory plus extension-registered catalogs.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — Postgres pool, RLS connection and SQLAlchemy metadata.
- **`pool.py`** — Postgres DSN from ``DATABASE_*`` env vars over the ``[database]`` table of settings.toml, and the asyncpg pool.
- **`rls.py`** — RLS connection: one transaction whose ``app.*`` settings carry the caller's tenant, principal, roles and scopes.
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — SQLAlchemy Core metadata of the framework tables, read by Alembic and the query-catalog introspection.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/observability`

- **`__init__.py`** — Logging, metrics, tracing, redaction and request correlation shared by every service.
- **`audit.py`** — Audit-log writer that stamps the current request and trace ids into the payload.
- **`config.py`** — Observability settings read once per service from settings.toml and the environment.
- **`context.py`** — Per-request correlation context (request, trace and span ids) held in a context variable.
- **`logging.py`** — Root logging setup: one JSON line per record, rendered by the Rust formatter, with redacted payloads.
- **`metrics.py`** — Prometheus metrics shared by every service and the recorders that update them.
- **`middleware.py`** — Middleware that binds request/trace ids, echoes them in response headers and records HTTP metrics.
- **`operators.py`** — ``log_call`` and ``logged_block``: structured ``<event>.start`` / ``.end`` / ``.error`` records with duration.
- **`redaction.py`** — Masks or drops values under sensitive keys before they reach logs, spans or error envelopes.
- **`tracing.py`** — OpenTelemetry setup, W3C traceparent handling and redacted spans.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — Interpreter threading mode and the CPU executor chosen from it.
- **`executors.py`** — Executor for CPU-bound work.
- **`free_threading.py`** — Detects a free-threaded (GIL-optional) interpreter build and whether the GIL is on at runtime.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Registry of external services (health, capabilities, availability); a new service only needs a ServiceDescriptor.
- **`cache.py`** — Thread-safe TTL cache of service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature gates for routes that depend on an external service.
- **`probe.py`** — Health and capability probe of one external service over HTTP.
- **`registry.py`** — Process-wide registry of external services and their cached availability.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry: a code such as ``de-DE`` selects the message language and the regional formats.
- **`formatters.py`** — Dates, numbers and currency in the conventions of a locale code, e.g. ``format_number(1234.5, "de-DE")`` -> ``1.234,5``.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — Security context, auth dependencies and Keycloak adapters.
- **`deps.py`** — FastAPI dependencies that build the SecurityContext from a Keycloak JWT (or dev headers) and gate roles.
- **`guardrails.py`** — Startup check that refuses dev auth or disabled audience checks outside local/dev/test.
- **`keycloak.py`** — Keycloak RS256 JWT verification against the realm JWKS (cached for ten minutes).
- **`keycloak_account.py`** — User-facing Keycloak account console links for the configured realm.
- **`keycloak_admin.py`** — Backend-only Keycloak Admin REST adapter for ``apps/core_api/settings_api.py``.
- **`rate_limit.py`** — In-process sliding-window rate limiter keyed by string, e.g. per principal for Keycloak action e-mails.
- **`security_context.py`** — The validated caller of a request, built from Keycloak JWT claims or dev headers.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog (entity titles, field labels, dialog text: everything user-visible that is not an AppError).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — Web Push delivery for collaboration notifications.
- **`web_push.py`** — Web Push (VAPID) configuration, subscription validation, payload building and delivery.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Which UI label keys and AppError codes the framework owns and which prefixes each extension declares.
- **`catalog.py`** — Locale-keyed text catalog: bundled ``<locale>.json`` base files plus extension entries that carry their owner.
- **`prefix_registry.py`** — Framework-reserved key/code prefixes and the registry of prefixes extensions own (plan 160 E1).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/skill_extractor`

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

## `.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.claude/worktrees/agent-ad4184c8cb980e966`

- **`rewrite_yaml.py`** — _(no module docstring or top-level definitions)_
- **`rewrite_yaml_2.py`** — _(no module docstring or top-level definitions)_

## `.claude/worktrees/agent-ad4184c8cb980e966/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/security`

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

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_customer_master_data_stewardship_mcp.py`** — Customer master-data stewardship through the MCP tools, called as the MCP server runs them.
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — MCP workflow tools against real Postgres: same invariants as core_api REST, and the approve_task gate end to end.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-ad4184c8cb980e966/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-ad4184c8cb980e966/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — MCP server: master-data and workflow tools over the deterministic core; tools return error dicts, never raise.

## `.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/tests`

- **`test_mcp_http_security.py`** — HTTP layer of the MCP server: operator-allowed hosts reach the MCP transport, shared HTTP security applies.
- **`test_mcp_server_auth_helpers.py`** — Security context of an MCP tool call: bearer token and locale come from the HTTP request.
- **`test_mcp_workflow_tools.py`** — MCP tools without Docker: the approve_task gate (docs/architecture/mcp_task_approval_gate.md) and error dicts instead of raised errors.

## `.claude/worktrees/agent-ad4184c8cb980e966/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/observability`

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

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-ad4184c8cb980e966/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-ad4184c8cb980e966/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-ad4184c8cb980e966/scripts/skill_extractor`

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

## `.claude/worktrees/agent-ad4184c8cb980e966/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.claude/worktrees/agent-a2fe4e06e95ef1503`

- **`rewrite_yaml.py`** — _(no module docstring or top-level definitions)_
- **`rewrite_yaml_2.py`** — _(no module docstring or top-level definitions)_

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/security`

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

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_query_catalog_db.py`** — Query catalog against Postgres, called the way its callers call it.
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for the snapshot-keyed query contract cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Merge all metadata scans and write platform.column_catalog / platform.relationship_catalog.
- **`extension_scan.py`** — Read extension-owned columns and relationships from a CCF snapshot's metadata_patches.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData (Column.info) into column and foreign-key relationship entries.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/observability`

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

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — Query contract cache keyed by (snapshot_id, query_key); snapshots are immutable, so no TTL.
- **`compiler.py`** — Compile source-controlled query specs into read-only QueryContract entries.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`repository.py`** — platform.query_catalog access and audit trail; every load verifies sql_text against sha256.
- **`runtime_loader.py`** — Resolve approved query contracts at runtime through a snapshot-keyed cache.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/skill_extractor`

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

## `.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.claude/worktrees/agent-a78141bd1fd24bd48`

- **`rewrite_yaml.py`** — _(no module docstring or top-level definitions)_
- **`rewrite_yaml_2.py`** — _(no module docstring or top-level definitions)_

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/security`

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

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_every_ai_code_is_in_the_catalog, test_ai_error_reads_the_table
- **`test_ai_runtime_config.py`** — AI runtime config: env over settings.toml [ai] over the model registry over defaults.
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app, _provider, _call, test_upstream_failure_codes, test_malformed_body
- **`test_ai_runtime_service.py`** — AIRuntimeService resilience: retry, circuit breaker, fallback exhaustion, cancelled streams.
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-a78141bd1fd24bd48/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-a78141bd1fd24bd48/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.
- **`test_ai_error_envelope.py`** — AI runtime errors answer with their HTTP status and the catalog message in the request locale.

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-a78141bd1fd24bd48/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/observability`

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

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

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

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-a78141bd1fd24bd48/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-a78141bd1fd24bd48/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-a78141bd1fd24bd48/scripts/skill_extractor`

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

## `.claude/worktrees/agent-a78141bd1fd24bd48/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.claude/worktrees/agent-a8bb81e84adc3df83`

- **`rewrite_yaml.py`** — _(no module docstring or top-level definitions)_
- **`rewrite_yaml_2.py`** — _(no module docstring or top-level definitions)_

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/security`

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

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_enterprise_core_mock_context.py`** — Integration — the Enterprise Core mock builds its RAG context from a real dibaso schema.
- **`test_enterprise_core_mock_integration.py`** — Integration tests — Enterprise Core mock + client end-to-end.
- **`test_entity_identifier_alias_ddl.py`** — DDL sanity tests for ui.entity_identifier_alias.
- **`test_error_envelope_redaction.py`** — Defines: test_error_envelope_does_not_leak_api_key, test_error_envelope_has_request_id
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-a8bb81e84adc3df83/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-a8bb81e84adc3df83/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Enterprise Core mock service — FastAPI app; the DB pool is created lazily and closed on shutdown.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — contract routes on seed data and vLLM-backed RAG routes; `X-Mock-Error-Mode` simulates failures.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — enterprise_core_gateway — optional authenticated facade that delegates to EnterpriseCoreClient.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — edge_gateway — scaffold for the edge/robotics integration surface; dispatch is a stub.

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-a8bb81e84adc3df83/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/observability`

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

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core, with circuit breaker and trace propagation.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-a8bb81e84adc3df83/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-a8bb81e84adc3df83/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-a8bb81e84adc3df83/scripts/skill_extractor`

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

## `.claude/worktrees/agent-a8bb81e84adc3df83/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests`

- **`conftest.py`** — Defines: pg_factory, pg_env, _seed_place_aliases_sql, seed_place_aliases, seed_reference_addresses

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/contracts`

- **`test_agent_tool_compiles.py`** — H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
- **`test_agentic_research_definition.py`** — H4 — the CORE agentic_research example workflow definition.
- **`test_enterprise_core_mock_contract.py`** — Contract compliance tests — validate mock responses match contract DTOs.
- **`test_extension_admission_policy.py`** — Plan 165 G1 — extension admission policy contract tests.
- **`test_extension_artifact_verifier.py`** — Contract tests for the capsule artifact verifier (plan 165 G3).
- **`test_extension_uninstall_clean.py`** — Plan 162 R6 — extension clean-uninstall contract.
- **`test_generic_approval_payloads.py`** — A3 contract tests — generic approval payload shapes are stable and
- **`test_ui_runtime_router.py`** — Contract tests for the dibaso_ui_runtime FastAPI router.

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/lint`

- **`test_authoring_no_raw_provider.py`** — Plan 165 G0 — authoring code must not call raw LLM provider SDKs.
- **`test_extension_e2e_scenarios.py`** — Plan 162 R4 — extension-owned e2e scenario contracts.
- **`test_extension_manifest_schema.py`** — Plan 165 A5 — every example capsule manifest validates against the schema.
- **`test_no_extension_keys_in_base_catalogs.py`** — Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.
- **`test_no_raw_app_error_messages.py`** — Plan 160 E3 — ban raw English messages passed into AppError.
- **`test_ui_messages_key_parity.py`** — Guardrail: the bundled UI label catalogs must have identical key sets.
- **`test_workspace_dependency_closure.py`** — Every import a service can execute must be in that service's install closure.

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/load`

- **`phase1_runtime_load_validation.py`** — Phase 1 bounded load validation.
- **`test_ai_runtime_load.py`** — Defines: test_ai_runtime_load_placeholder

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/security`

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

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/integration`

- **`conftest.py`** — Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool.
- **`test_address_identity.py`** — Defines: test_resolve, test_reload_retires_missing_rows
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
- **`test_extension_activate_starts_workflow.py`** — D1 + E1 integration — activation routes through the extension-approval
- **`test_extension_activation_runner.py`** — Integration tests for the extension activation runner (B2).
- **`test_extension_approval_binding.py`** — B1 integration — extension_activation ↔ workflow_run binding and the
- **`test_extension_approval_e2e.py`** — F1 mandatory e2e — extension approval good path and reject path.
- **`test_hermetic_preview_runner.py`** — Integration test for the hermetic preview runner (plan 165 G2).
- **`test_inventory_scenario.py`** — Defines: test_inventory_process_scenario_isolated
- **`test_master_data_api.py`** — Defines: test_master_data_fastapi_endpoint_creates_contact
- **`test_master_data_chat_hitl.py`** — Defines: test_master_data_chat_hitl_duplicate_review_flow
- **`test_master_data_example.py`** — Defines: test_master_data_clean_slate_creates_party_and_location, test_master_data_known_address_links_existing_location, test_master_data_similar_name_new_address_requires_review, test_master_data_swiss_acid_test_finds_existing_match
- **`test_mcp_workflow_tools_integration.py`** — Integration tests for the MCP workflow tools against real Postgres.
- **`test_metrics_endpoints.py`** — Defines: test_metrics_endpoint_available, test_mcp_metrics_route_declared_if_dependency_missing
- **`test_request_context_headers.py`** — Defines: test_health_returns_request_headers_and_metrics_endpoint_available
- **`test_rls_isolation.py`** — Defines: test_postgres_rls_enforces_tenant_isolation
- **`test_robot_call_callback.py`** — Integration test for plan 170 I1 — robot_call callback resume + safety.
- **`test_session_api.py`** — Defines: test_session_endpoint
- **`test_ssr_trace_propagation.py`** — Defines: test_backend_ts_forwards_request_headers
- **`test_standard_suite_runner.py`** — Integration tests for the standard suite runner.
- **`test_tenant_snapshot_service.py`** — Integration tests for the per-tenant snapshot service (plan 165 G5 + D2).
- **`test_ui_customer_data_api.py`** — Defines: test_ui_customer_data_endpoints_return_list_and_card
- **`test_ui_customer_metadata_api.py`** — Defines: test_ui_customer_schema_endpoint_reflects_extension_columns
- **`test_ui_omnibar_execute_api.py`** — Defines: _headers, test_omnibar_execute_report, test_omnibar_execute_hitl, test_report_job_create_and_get, test_hitl_approve_reject_flow
- **`test_ui_runtime_alias_db.py`** — Integration tests for AliasService against ui.entity_identifier_alias.
- **`test_ui_runtime_app_wiring.py`** — Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.
- **`test_ui_runtime_fk_discovery.py`** — Integration tests for fk_discovery against the live mdm schema.
- **`test_ui_runtime_prefs_db.py`** — Integration tests for PreferencesService sparse-override semantics.
- **`test_vllm_openai_mock.py`** — Defines: test_openai_sdk_can_talk_to_vllm_mock
- **`test_workflow_approval_resume.py`** — Integration tests for plan 170 A0 — gateway-aware materialization, the
- **`test_workflow_loop_accumulation.py`** — Integration test for plan 170 I2 — loop gateway state accumulation.
- **`test_workflow_native_hardening.py`** — Integration tests for the native workflow hardening (N0/N2/N6/N9).
- **`test_workflow_reject_and_self_approval.py`** — A2 integration tests — reject path, REJECTED run outcome, and

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/unit`

- **`test_address_providers.py`** — Defines: _sample, test_parse_sample, test_street_ids_keep_code_spaces_apart, test_de_assumed_layout_is_pinned, test_de_building_keeps_its_addresses_apart
- **`test_address_sources.py`** — Defines: test_configured, test_sample_and_local_licensed, test_unknown_country, test_no_open_source
- **`test_address_street.py`** — Defines: test_split_street_line, test_equivalent_names_share_a_key, test_different_street_types_stay_apart, test_key_shape
- **`test_agent_tool_allowlist.py`** — H1 — agent_tool allowlist guard (fail closed, nothing executed).
- **`test_agent_tool_budget.py`** — H1 — agent_tool budget cut-off (fail closed).
- **`test_agent_tool_executor.py`** — H1 — agent_tool bounded tool-calling executor.
- **`test_ai_error_classification.py`** — Defines: test_error_factory_codes
- **`test_ai_runtime_openai_compatible.py`** — Defines: test_openai_compatible_provider_from_mock_app
- **`test_ai_runtime_tool_contract.py`** — H0 — AI runtime tool-calling contract.
- **`test_ai_step_executor.py`** — Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.
- **`test_app_error_locale_envelopes.py`** — Plan 160 E3 — locale-aware AppError envelope tests.
- **`test_architecture_imports.py`** — Plan 100 P7: architectural import boundary.
- **`test_authoring_contract.py`** — Plan 165 G0 — agent authoring contract + narrow tool boundary.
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
- **`test_extension_approval_definition.py`** — E1 unit tests — the CORE extension-approval workflow definition.
- **`test_extension_i18n_manifest_artifacts.py`** — Plan 160 E2 — manifest-driven extension i18n loader tests.
- **`test_extension_lifecycle.py`** — Unit tests for the extension lifecycle state machine (plan 165 G4).
- **`test_extension_lifecycle_isolation.py`** — Plan 160 E6 — extension lifecycle isolation runtime loader tests.
- **`test_extension_migration_capsules.py`** — Plan 160 E2b — migration capsule loader tests.
- **`test_extension_ownership_ledger.py`** — Plan 160 E0 — ownership ledger + signing tests.
- **`test_extension_package_contract.py`** — Plan 160 E0 — package contract (manifest schema + dependency edges).
- **`test_extension_planner.py`** — Defines: test_customer_notes_extension_order_is_deterministic, test_customer_notes_conflict_is_reported, test_user_override_changes_order, test_customer_linkedin_extension_order_is_deterministic, test_customer_bundle_extensions_concur_without_overwrite
- **`test_extension_ui_runtime.py`** — Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2).
- **`test_extension_version_resolution.py`** — Plan 160 E0 — version constraint resolution tests.
- **`test_extension_workflow_steps.py`** — C1 unit tests — composition system-step handlers.
- **`test_fallback_policy.py`** — Defines: Provider, factory, test_fallback_chain_used
- **`test_fk_discovery_rewrite_filter.py`** — Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.
- **`test_free_threading.py`** — Defines: test_is_free_threaded_returns_bool
- **`test_human_form_approval_mode.py`** — A2 unit tests — human_form approval vs input mode selection.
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
- **`test_ownership_prefix_registry.py`** — Plan 160 E1 — ownership prefix registry unit tests.
- **`test_preview_required_mode.py`** — Unit tests for preview required-mode gating + evidence (plan 165 G2).
- **`test_pseudo_locale.py`** — Unit tests for the en-XA QA pseudo-locale (plan 165 F0).
- **`test_query_compiler.py`** — Tests for the query catalog compiler.
- **`test_query_introspection.py`** — Tests for the query introspection pipeline.
- **`test_query_runtime.py`** — Tests for query catalog runtime loader and cache.
- **`test_query_validation.py`** — Tests for query validation (join safety and approval rules).
- **`test_resource_prompt_catalog.py`** — Unit tests for resource and prompt catalog generators.
- **`test_retry_policy.py`** — Defines: test_retry_async_retries_retryable
- **`test_robot_call_executor.py`** — Unit tests for the robot_call executor (plan 170, I1).
- **`test_rust_bindings_parity.py`** — Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09).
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
- **`test_ui_runtime_status_codes.py`** — Unit tests for app_error_status_code on plan-010 codes.
- **`test_web_push.py`** — Defines: test_generate_vapid_keypair_returns_browser_and_server_material, test_normalize_push_subscription_rejects_missing_keys, test_build_web_push_payload_uses_default_data_and_assets, test_send_web_push_message_marks_410_as_expired, test_send_web_push_message_raises_when_pywebpush_is_missing
- **`test_workflow_cel_typed_context.py`** — A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec.
- **`test_workflow_contracts.py`** — Unit tests for workflow contracts: statuses, DSL, and API DTOs.
- **`test_workflow_gateway_execution.py`** — A0 unit tests — gateway-aware branch materialization (FIT-GAP-01).
- **`test_workflow_native_hardening.py`** — Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
- **`test_workflow_projection_parity.py`** — Parity + mapping-completeness tests for R09 native workflow projection.
- **`test_workflow_runtime.py`** — Unit tests for workflow compiler, runtime, and executors.
- **`test_workflow_statuses.py`** — Tests for the workflow status metadata layer.
- **`test_workflow_task_input_envelope.py`** — A0 unit tests — canonical task-input envelope (FIT-GAP-03).

## `.claude/worktrees/agent-ae6ad557068ead3c3/tests/e2e`

- **`run_scenarios.py`** — End-to-end scenario runner for dibaso-core dev-fast deployment.
- **`test_customer_flow.py`** — Customer hero-flow e2e test.
- **`test_ecore_rag_mock.py`** — End-to-end test for the vLLM-backed Enterprise Core RAG mock.
- **`test_omnibar_command_log.py`** — End-to-end test for the omnibar command-log feature.
- **`test_ui_customer_flow.py`** — End-to-end UI test for the customer flow.
- **`test_ui_delete_flow.py`** — DOM-level verification of the generic Delete flow (P1).
- **`test_ui_grid_render.py`** — End-to-end UI render tests using headless Chrome (Playwright).
- **`test_ui_select_column.py`** — DOM-level verification of the generic multi-select column on every grid.

## `.claude/worktrees/agent-ae6ad557068ead3c3/_devel/archive`

- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/mocks/enterprise_core_mock/src/enterprise_core_mock`

- **`__init__.py`** — Enterprise Core mock service — FastAPI app.
- **`context_builder.py`** — Context builder for the Enterprise Core RAG mock.
- **`main.py`** — Module entrypoint for uvicorn: ``enterprise_core_mock.main:app``.
- **`prompts.py`** — Strict RAG-style system prompt template for the Enterprise Core mock.
- **`routes.py`** — Enterprise Core mock — FastAPI routes.
- **`seed.py`** — Deterministic seed data for the Enterprise Core mock.
- **`vllm_rag_client.py`** — Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/src/core_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_api.py`** — Collaboration Foundation API routes.
- **`main.py`** — Defines: mount_ui_runtime, lifespan, health, metrics, diagnostics_services
- **`master_data_example.py`** — _(no module docstring or top-level definitions)_
- **`push_api.py`** — Defines: set_pool, _require_pool, _require_identity, PushSubscriptionKeys, PushSubscriptionRegistration
- **`seed_demo.py`** — Demo seed runner (plan 162 R3).
- **`settings_api.py`** — Defines: set_pool, set_admin_client, _reset_rate_limiters_for_tests, _get_admin_client, _require_pool
- **`workflow_api.py`** — Workflow control plane API routes.

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/tests`

- **`test_composition_api_security.py`** — Defines: test_plan_requires_auth_when_keycloak_mode_enabled, test_activate_requires_admin_role_even_in_dev_mode, test_plan_returns_versioned_extension_refs_in_dev_mode
- **`test_core_api_health.py`** — Defines: test_health
- **`test_cpu_demo_guard.py`** — The CPU debug route needs a principal and bounds its input.
- **`test_push_api.py`** — Defines: FakeConn, _dev_auth, test_public_key_endpoint_reports_disabled_without_vapid, test_register_push_subscription_persists_current_principal_subscription, test_send_test_push_notification_deletes_expired_subscriptions
- **`test_robot_callback_signature.py`** — Robot callbacks without a configured secret are accepted in dev auth mode only.
- **`test_settings_api.py`** — Defines: FakeConn, FakeAdmin, _dev_auth, _reset_settings_state, test_get_settings_returns_profile_and_preferences

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/alembic`

- **`env.py`** — Defines: get_url, run_migrations_offline, run_migrations_online

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/alembic/versions`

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
- **`20260226_0001_add_notes_to_customer_profile_ext.py`** — add notes column to mdm.customer_profile_ext
- **`20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`** — add linkedin_profile_url column to mdm.customer_profile_ext
- **`20260226_0003_create_party_bank_accounts_tables.py`** — create party bank accounts tables

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/job_worker/src/job_worker`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`collaboration_jobs.py`** — Collaboration background jobs for the job_worker.
- **`contracts.py`** — Job worker contract definitions.
- **`main.py`** — Defines: _demo_cpu_work, _check_overdue_invoices, _run_cpu_demo, heartbeat_loop, collab_poll_loop
- **`reference_address_jobs.py`** — Scheduled load of official reference addresses (plan 192).
- **`workflow_jobs.py`** — Workflow background jobs for the job_worker.

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/src/agent_api`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`ai_runtime_demo.py`** — Defines: _demo_enabled, AIDemoRequest, build_demo_service, ai_demo_chat, ai_demo_stream
- **`customer_bundle_redesign.py`** — Defines: BundlePromptRequest, redesign_customer_bundle_from_prompts
- **`customer_linkedin_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_linkedin_from_prompt
- **`customer_notes_redesign.py`** — Defines: RedesignPromptRequest, redesign_customer_notes_from_prompt
- **`customer_vendor_bank_accounts_redesign.py`** — Defines: PromptRequest, customer_vendor_bank_accounts_from_prompt
- **`main.py`** — Defines: ChatRequest, ChatResponse, lifespan, _ai_runtime_error_handler, health
- **`master_data_chat.py`** — Defines: PendingReview, set_pool, ChatCreateRequest, ChatCreateResponse, ChatResolveRequest

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/tests`

- **`test_agent_api_health.py`** — Defines: test_health
- **`test_ai_demo_gate.py`** — Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on.

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/src/enterprise_core_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, _get_client, health, metrics, capabilities

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/edge_gateway/src/edge_gateway`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: lifespan, health, metrics, dispatch, main

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/src/mcp_server`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`main.py`** — Defines: _try_extract_bearer_from_ctx, _ctx_security, mcp_task_approval_enabled, _mcp_error, _mcp_error_from

## `.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/tests`

- **`test_mcp_server_auth_helpers.py`** — Defines: _RequestContext, _Context, test_ctx_security_uses_dev_context_when_access_token_missing, test_ctx_security_prefers_authorization_header_from_context, test_try_extract_bearer_from_ctx_handles_missing_metadata
- **`test_mcp_workflow_tools.py`** — Unit tests for the MCP workflow tools and MCP error-result convention.

## `.claude/worktrees/agent-ae6ad557068ead3c3/.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Orchestrate metadata scanning from all sources and write compiled catalogs.
- **`extension_scan.py`** — Scan CCF extension snapshots for extension-owned columns and relationships.
- **`gateway_scan.py`** — Stub for gateway/contract metadata scanning.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData objects and produce catalog entries.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
- **`responses.py`** — _(no module docstring or top-level definitions)_
- **`settings.py`** — Centralized settings loader for dibaso services.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/eventing`

- **`__init__.py`** — Platform eventing primitives.
- **`categories.py`** — Platform-wide event categories.
- **`envelope.py`** — CloudEvents-inspired platform event envelope.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/error_messages`

- **`__init__.py`** — Error message resolution from locale-specific translation files.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/db`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`pool.py`** — Defines: PostgresDsn, _load_database_section, load_database_dsn, create_pool, fetch_one
- **`rls.py`** — Defines: rls_connection
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/observability`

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

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`executors.py`** — Defines: cpu_executor
- **`free_threading.py`** — Defines: ThreadingMode, detect_threading_mode, explain_threading_mode, is_free_threaded

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/service_availability`

- **`__init__.py`** — Service availability abstraction for dibaso-core.
- **`cache.py`** — TTL-based cache for service probe results.
- **`models.py`** — Service availability models.
- **`policy.py`** — Feature-gate helpers for service-dependent routes.
- **`probe.py`** — Generic service probing.
- **`registry.py`** — Service registry — singleton for service availability tracking.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/locale`

- **`__init__.py`** — Locale registry and configuration for dibaso-core.
- **`formatters.py`** — Locale-aware formatting utilities.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/security`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`deps.py`** — Defines: _parse_uuid, _split_tokens, _parse_uuid_list, _scopes_from_claims, _roles_from_claims
- **`guardrails.py`** — Defines: enforce_safe_auth_configuration
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/artifact`

- **`__init__.py`** — Trusted extension capsule artifacts (plan 165 G3).
- **`capsule.py`** — Capsule artifact builder + digest helpers (plan 165 G3).
- **`contract.py`** — Capsule artifact + provenance + verification result types (plan 165 G3).
- **`cosign_signer.py`** — Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3).
- **`provenance.py`** — SLSA-style provenance builder for capsule artifacts (plan 165 G3).
- **`sbom.py`** — CycloneDX SBOM generation for capsule artifacts (plan 165 G3).
- **`verifier.py`** — Capsule artifact verifier (plan 165 G3).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/authoring`

- **`__init__.py`** — Agent authoring contract (plan 165 G0).
- **`contract.py`** — Authoring contract types (plan 165 G0).
- **`evidence.py`** — Evidence builder for authored capsule drafts (plan 165 G0).
- **`workspace.py`** — Draft workspace + narrow tool boundary (plan 165 G0).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/lifecycle`

- **`__init__.py`** — Extension promotion lifecycle (plan 165 G4).
- **`machine.py`** — Extension lifecycle state vocabulary, health contract, and rollback policy.
- **`states.py`** — Extension promotion lifecycle states + transition rules (plan 165 G4).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/preview`

- **`__init__.py`** — Hermetic extension preview runner (plan 165 G2).
- **`contract.py`** — Preview runner contracts (plan 165 G2).
- **`required_mode.py`** — Required-mode evaluation for preview scenarios (plan 165 G2).
- **`runner.py`** — Hermetic preview runner (plan 165 G2).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/src/dibaso_composition/sandbox`

- **`__init__.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3).
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.
- **`specs.py`** — Source-controlled query specifications (input to the compiler).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — In-process snapshot-aware cache for query contracts.
- **`compiler.py`** — Compile QuerySpecV1 definitions into QueryContract entries for the catalog.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`query_helper.py`** — Thin helper for resolving catalog-backed SQL in service code.
- **`repository.py`** — Async repository for platform.query_catalog CRUD.
- **`runtime_loader.py`** — High-level API for resolving queries at runtime.
- **`validation.py`** — Join safety, classification gates, and deterministic approval rules.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/src/dibaso_testkit`

- **`__init__.py`** — dibaso-testkit
- **`postgres_env.py`** — Defines: _normalize_pg_url, _replace_db, _connect, _wait_ready, PostgresTestEnv
- **`vllm_openai_mock.py`** — Defines: _deterministic_vector, create_vllm_openai_mock_app

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/src/dibaso_testkit/suite_runner`

- **`__init__.py`** — dibaso suite runner — manifest-driven test execution for framework, extension, and bundle suites.
- **`manifest.py`** — Suite manifest parsing and validation.
- **`reporters.py`** — Reporters for suite runner results — DB persistence and structured output.
- **`runner.py`** — Suite runner — executes test cases from a parsed SuiteManifest.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/src/dibaso_address`

- **`__init__.py`** — Address identity from official reference data (plan 192).
- **`files.py`** — Read a provider source that is a zip, a directory, a gzip file or a plain file.
- **`importer.py`** — Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.
- **`model.py`** — ``RefAddress``: one official address in the shape every country provider produces.
- **`resolver.py`** — Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.
- **`sources.py`** — Resolve a configured reference-address source to a local file.
- **`street.py`** — Street-line parsing and the language-neutral street key.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/src/dibaso_address/providers`

- **`__init__.py`** — Country providers: each parses its official source into ``RefAddress`` rows.
- **`at.py`** — Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).
- **`ch.py`** — Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).
- **`cz.py`** — Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).
- **`de.py`** — Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).
- **`fr.py`** — France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/src/dibaso_ui_runtime`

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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
- **`validators.py`** — FieldSchema.validation enforcement (server-authoritative).
- **`writer.py`** — EntityWriter and RenameCapability Protocols.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_contracts/src/dibaso_enterprise_core_contracts`

- **`__init__.py`** — dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_collaboration/src/dibaso_collaboration`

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

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/src/dibaso_workflows`

- **`__init__.py`** — dibaso_workflows — Business workflow orchestration library.
- **`_sandbox_check.py`** — Static deterministic-zone sandbox check.
- **`clock.py`** — Deterministic clock and jitter abstractions for the native runtime.
- **`compiler.py`** — Workflow DAG compiler: YAML → CompiledWorkflow.
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `.claude/worktrees/agent-ae6ad557068ead3c3/scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `.claude/worktrees/agent-ae6ad557068ead3c3/scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

## `.claude/worktrees/agent-ae6ad557068ead3c3/scripts/skill_extractor`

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

## `.claude/worktrees/agent-ae6ad557068ead3c3/scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).

## `.semgrep/rules`

- **`python-guardrails.py`** — Defines: http_error, app_error, evaluate, run, load

## `libs/dibaso_query_introspection/src/dibaso_query_introspection`

- **`__init__.py`** — dibaso_query_introspection — Metadata scanning for the query catalog pipeline.
- **`compile_catalog.py`** — Merge all metadata scans and write platform.column_catalog / platform.relationship_catalog.
- **`extension_scan.py`** — Read extension-owned columns and relationships from a CCF snapshot's metadata_patches.
- **`sqlalchemy_scan.py`** — Scan SQLAlchemy MetaData (Column.info) into column and foreign-key relationship entries.

## `libs/dibaso_common/src/dibaso_common`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`errors.py`** — Defines: AppError, _request_locale, app_error_status_code, app_error_handler, unhandled_exception_handler
- **`http_security.py`** — Shared HTTP security middleware for HTTPS-aware FastAPI services.
- **`jsonx.py`** — Defines: dumps, loads
- **`logging.py`** — _(no module docstring or top-level definitions)_
- **`matching.py`** — Rust-backed fuzzy matching primitives (R02).
- **`optional_deps.py`** — Defines: _MissingAsyncpgPool, _MissingAsyncpgConnection, _MissingAsyncpgRecord, _missing_create_pool, _MissingWebPushException
- **`otel.py`** — _(no module docstring or top-level definitions)_
- **`phonetic.py`** — Python facade for Rust-backed phonetic encoders (R01).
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
- **`sql.py`** — PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.
- **`sqlalchemy_collab.py`** — SQLAlchemy Core table definitions for the Collaboration Foundation.
- **`sqlalchemy_core.py`** — Defines: _info, _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT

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
- **`keycloak.py`** — Defines: KeycloakConfig, _OidcCache, _select_jwk, decode_and_verify_jwt
- **`keycloak_account.py`** — Defines: KeycloakAccountLinks, keycloak_account_links
- **`keycloak_admin.py`** — Backend-only Keycloak Admin adapter.
- **`rate_limit.py`** — Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
- **`security_context.py`** — Defines: SecurityContext

## `libs/dibaso_common/src/dibaso_common/ui_messages`

- **`__init__.py`** — UI label catalog resolver.

## `libs/dibaso_common/src/dibaso_common/notifications`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`web_push.py`** — Defines: _b64url_no_padding, WebPushConfig, generate_vapid_keypair, normalize_push_subscription, build_web_push_payload

## `libs/dibaso_common/src/dibaso_common/ownership`

- **`__init__.py`** — Ownership and namespace governance for runtime text.
- **`prefix_registry.py`** — Framework vs extension key/code ownership registry (plan 160 E1).

## `libs/dibaso_enterprise_core_client/src/dibaso_enterprise_core_client`

- **`__init__.py`** — dibaso_enterprise_core_client — Canonical typed client for Enterprise Core.
- **`client.py`** — Enterprise Core typed client with resilience primitives.
- **`config.py`** — Configuration for Enterprise Core client.
- **`errors.py`** — Client-specific error types.
- **`testing.py`** — Test helpers for Enterprise Core client.

## `libs/dibaso_examples/src/dibaso_examples`

- **`__init__.py`** — Defines: register_customer_core_capsule, register_ui_entities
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
- **`sqlalchemy_models.py`** — Defines: _TENANT_ID, _PK_UUID, _CREATED_AT, _UPDATED_AT, _STATUS
- **`ui_action_flows.py`** — Defines: set_pool, _require_pool, OmnibarExecuteRequest, ReportJobCreate, HitlDecision

## `libs/dibaso_composition/src/dibaso_composition`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`activator.py`** — Defines: ActivationStatus, build_plan, _build_plan_impl, _insert_test_runs, activate_bundle
- **`agent_web_tools.py`** — Read-only agent web tools (H2) — egress-allowlist gated.
- **`api.py`** — Defines: set_pool, PlanRequest, ActivateRequest, list_packages, list_bundles
- **`conflict_detector.py`** — Defines: _load_json, _is_field_definition_patch, detect_conflicts
- **`framework_objects.py`** — Canonical framework-owned database objects (plan 165 Phase B / F1).
- **`i18n_loader.py`** — Manifest-driven extension i18n loader (plan 160 E2).
- **`manifest.py`** — Defines: _parse_edges, _parse_provides, _validate_match_config, load_extension_manifest, load_bundle_manifest
- **`merger.py`** — Defines: _load_json, merge_effective_snapshot
- **`migration_capsule.py`** — Migration capsule loader (plan 160 E2b).
- **`migration_graph.py`** — Per-extension migration graph + ordering (plan 160 E2b).
- **`migrator.py`** — Defines: classify_sql_migration, _checksum, build_migration_plan, _check_migration_state, _record_migration
- **`models.py`** — Defines: DependencyEdge, CapabilityDecl, ExtensionPackage, ExtensionBundle, Conflict
- **`observability.py`** — Composition/activation observability — spans, metrics, and structured logging.
- **`ownership_ledger.py`** — Package ownership ledger (plan 160 E0).
- **`package_resolver.py`** — Dependency / version resolution for extension packages (plan 160 E0).
- **`planner.py`** — Defines: resolve_order, _resolve_order_impl
- **`registry.py`** — Defines: default_examples_dir, package_registry_key, bundle_registry_key, _semver_key, _register_unique
- **`rollback.py`** — Defines: explain_rollback_policy
- **`runtime_loader.py`** — Extension lifecycle isolation for runtime i18n loading (plan 160 E6).
- **`signing.py`** — Artifact checksums and ed25519 manifest signing (plan 160 E0).
- **`snapshot.py`** — Defines: stable_hash, publish_snapshot
- **`snapshot_service.py`** — Per-tenant active-snapshot service (plan 165 G5 + D2).
- **`sql_classifier.py`** — SQL classification via a real parser (sqlglot) — plan 160 E2b.
- **`validator.py`** — Defines: _manifest_schema, validate_manifest_dict, validate_manifest_file, validate_package, validate_bundle
- **`version_range.py`** — Version constraints and ranges for extension dependency resolution.
- **`workflow_definitions.py`** — CORE workflow definition seeding (plan 170 E1).
- **`workflow_steps.py`** — Composition system-step handlers (plan 170 C1).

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

## `libs/dibaso_composition/src/dibaso_composition/admission`

- **`__init__.py`** — Policy-as-code admission for extension capsules (plan 165 G1).
- **`contract.py`** — Admission input/decision contract (plan 165 G1).
- **`evaluator.py`** — Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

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
- **`runner.py`** — Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
- **`shell_tool.py`** — ``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

## `libs/dibaso_query_contracts/src/dibaso_query_contracts`

- **`__init__.py`** — dibaso_query_contracts — Pydantic models for the query catalog system.
- **`models.py`** — Core data models and enumerations for the query catalog system.

## `libs/dibaso_ai_runtime/src/dibaso_ai_runtime`

- **`__init__.py`** — _(no module docstring or top-level definitions)_
- **`circuit.py`** — Defines: CircuitState, CircuitBreakerRegistry
- **`concurrency.py`** — Defines: ConcurrencyRegistry
- **`config.py`** — Defines: AIRuntimeConfig, _json_env, _load_registry_config, _load_settings_toml, load_ai_runtime_config
- **`deadlines.py`** — Defines: Deadline, deadline_from_request
- **`errors.py`** — Defines: AIRuntimeError, ai_timeout, ai_rate_limited, ai_upstream_5xx, ai_auth_failed
- **`models.py`** — Defines: AIChatMessage, AIToolSpec, AIToolCall, DeadlineBudget, RetryPolicy
- **`openai_compatible.py`** — Defines: _serialise_tool, _serialise_tool_choice, _parse_tool_calls, build_http_client, OpenAICompatibleProvider
- **`policy.py`** — Defines: AIResiliencePolicy
- **`provider_base.py`** — Defines: AIProvider
- **`retry.py`** — Defines: retry_async
- **`runtime_service.py`** — Defines: AIRuntimeService, build_default_runtime_service
- **`streaming.py`** — Defines: monitored_stream
- **`telemetry.py`** — Defines: payload_hash, measure_ai_request, record_first_token, record_fallback
- **`testing.py`** — Defines: provider_from_asgi_app

## `libs/dibaso_query_catalog/src/dibaso_query_catalog`

- **`__init__.py`** — dibaso_query_catalog — Compiler, repository, loader, and cache for the query catalog.
- **`cache.py`** — Query contract cache keyed by (snapshot_id, query_key); snapshots are immutable, so no TTL.
- **`compiler.py`** — Compile source-controlled query specs into read-only QueryContract entries.
- **`env_reference.py`** — CRUD for platform.environment_reference.
- **`repository.py`** — platform.query_catalog access and audit trail; every load verifies sql_text against sha256.
- **`runtime_loader.py`** — Resolve approved query contracts at runtime through a snapshot-keyed cache.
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
- **`pseudo_locale.py`** — Pseudo-localization for QA (plan 165 F0 / 152 P9).
- **`reader.py`** — EntityReader Protocol — list + read by primary key.
- **`registry.py`** — EntityRegistry + EntityRegistration.
- **`router.py`** — FastAPI router factory mounting /v1/ui generic routes.
- **`schema_provider.py`** — SchemaProvider ABC.
- **`ui_overlay.py`** — Runtime UI overlay registry (plan 162 R1).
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
- **`control.py`** — Workflow control-plane operations shared by every caller surface.
- **`launcher.py`** — Reusable workflow run launcher (boundary code).
- **`notifications.py`** — Workflow notification helpers that delegate to collab services.
- **`replayer.py`** — Native replay & versioning — Temporal-philosophy ideas
- **`runtime.py`** — Core workflow runtime logic — pure functions, no DB, no network.
- **`scheduler.py`** — Scheduler primitives — DB-aware but service-agnostic.
- **`testing.py`** — ``native_time_skipping`` pytest fixture — Temporal-style time-skipping

## `libs/dibaso_workflows/src/dibaso_workflows/executors`

- **`__init__.py`** — Pluggable task executors.
- **`agent_tool.py`** — Agent tool executor (H1) — bounded tool-calling loop.
- **`ai_step.py`** — AI step executor — runs an LLM call through dibaso_ai_runtime.
- **`base.py`** — Base executor ABC.
- **`external_call.py`** — External call executor — not yet implemented in native runtime.
- **`human_form.py`** — Human form executor — pauses the task for a human decision.
- **`robot_call.py`** — Robot call executor (plan 170, I1).
- **`system_step.py`** — System step executor — deterministic function execution via a registry.
- **`tool_registry.py`** — Agent tool registry (H2) — executor layer, NOT the deterministic zone.

## `libs/dibaso_workflows/src/dibaso_workflows/contracts`

- **`__init__.py`** — Workflow contracts: status enums, DSL models, and API DTOs.
- **`api.py`** — Pydantic request/response DTOs for the workflow API surface.
- **`approval.py`** — Engine-neutral approval substrate (plan 170 A3).
- **`dsl.py`** — Pydantic models for the workflow definition DSL.
- **`engine.py`** — Engine-neutral contracts shared by the native runtime and any future adapter.
- **`statuses.py`** — Status enums and actor kinds for the workflow module.

## `examples/customer_master_data_stewardship/tests`

- **`test_workflow_api.py`** — Integration tests for the Customer Master Data Stewardship workflow — example-level.

## `scripts`

- **`_release_common.py`** — Shared constants and helpers for release packaging and verification.
- **`audit_readme_dates.py`** — Audit and optionally refresh ``Last reviewed:`` dates in README files.
- **`backfill_phonetic_columns.py`** — Backfill phonetic/normalization columns on existing mdm.person rows.
- **`bench_workflow_projection.py`** — Micro-benchmark for R09 native workflow event projection.
- **`check_devel_plans.py`** — Lint the `_devel/` planning taxonomy.
- **`check_lockfiles.py`** — Defines: fail, check_uv_lock, check_pnpm_lock, main
- **`check_markdown_links.py`** — Check local markdown links for broken references.
- **`check_no_hardcoded_strings.py`** — Plan 120 P5 — grep guard against hardcoded English in UI components.
- **`check_router_prefixes.py`** — Plan 120 P7 — guard against duplicate FastAPI router prefixes.
- **`check_ui_dom.py`** — Live-stack UI DOM probe — curl + HTMLParser based.
- **`compute_extension_checksums.py`** — Compute / verify extension migration checksums (plan 165 A5).
- **`generate_project_map.py`** — Generate PROJECT_MAP.md — an AST-derived index of every .py file.
- **`generate_query_catalog.py`** — CLI tool: compile and load the query catalog.
- **`generate_readme_index.py`** — Defines: is_excluded, _strip_bold_prefix, extract_metadata, classify, is_example_subfolder
- **`generate_vapid_keys.py`** — Defines: main
- **`import_geonames_aliases.py`** — Import GeoNames alternate place names into semantic_place / semantic_place_alias.
- **`package_release.py`** — Create a clean release zip for dibaso-framework.
- **`verify_artifact.py`** — Verify a dibaso-framework release zip.
- **`verify_skill_registry.py`** — Verify skill registry freshness — regenerate and diff against checked-in catalogs.

## `scripts/security`

- **`security_gate.py`** — Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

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

## `scripts/github_admin`

- **`apply_github_settings.py`** — Apply declarative GitHub repository settings (plan 181, Phase 0).
