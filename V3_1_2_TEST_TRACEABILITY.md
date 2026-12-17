# v3.1.2 remediation test traceability

This is the executable acceptance-to-test index for Prompt 11. All listed tests are synthetic or offline. They must not connect to SQL Server. The companion test `tests/test_remediation_traceability.py` verifies that every acceptance ID is present, every named test method exists, and every named implementation or contract file exists.

## Red-to-green provenance

| Finding | Prompt 11 baseline disposition | Permanent green evidence |
| --- | --- | --- |
| A-01 | Baseline nonreproduction documented: the protected sequential working tree already contained Prompt 03 changes, and reconstructing a pre-fix tree would require unauthorized/destructive Git work. | S01-S10 below, including nested UDF coverage added by Prompt 11. |
| A-02 | Baseline nonreproduction documented for the same protected-working-tree reason. | P01-P09 below exercise actual report derivatives, publication policy, verification, failure atomicity, and containment. |
| A-03 | Baseline nonreproduction documented for the same protected-working-tree reason. | P10-P15 below exercise malformed, unknown, binary, credential, Unicode, null, false, zero, and provenance cases. |
| A-04 | Baseline nonreproduction documented for the same protected-working-tree reason. | C01-C09 below exercise unavailable evidence, three-run uncertainty, compatibility, rendering, and source integrity. |
| A-05 | Baseline nonreproduction documented for the same protected-working-tree reason. | D01-D06 below exercise native ordering, precision, nulls, unsupported types, history, bounds, and privacy. |
| A-06 | Baseline nonreproduction documented for the same protected-working-tree reason. | L01-L05 below exercise all public selection boundaries and offline operation. |
| A-07 | Observed pre-fix reproducer: a one-stage full run reported `COMPLETED` at `1/20`; the assertion failed before the lifecycle implementation. | R01-R08 below, plus explicit CLI lifecycle output added by Prompt 11. |
| A-08 | Observed pre-fix reproducer: rollback failure prevented `close()` (expected once, called zero times); timeout setup was outside cleanup protection. | X01-X06 below exercise acquisition, timeout, interrupts, dual cleanup failure, caller lifecycle, and driver contract. |

## Acceptance index

| ID | Primary executable evidence | Implementation or contract source |
| --- | --- | --- |
| S01 | `tests/test_read_safety.py::test_local_transitive_chain_is_allowed` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S02 | `tests/test_read_safety.py::test_transitive_other_database_is_denied_with_path` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S03 | `tests/test_read_safety.py::test_nested_tsql_udf_chain_is_traversed_to_its_remote_leaf` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S04 | `tests/test_read_safety.py::test_opaque_ambiguous_caller_dependent_and_missing_targets_fail_closed` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S05 | `tests/test_read_safety.py::test_cycles_and_traversal_budget_fail_closed` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S06 | `tests/test_read_safety.py::test_same_database_multipart_and_case_distinct_names_are_safe_only_when_exact` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S07 | `tests/test_read_safety.py::test_external_table_rls_clr_and_incomplete_catalogues_are_denied` | `src/mssql_database_documenter/profiling/read_safety.py` |
| S08 | `tests/test_read_safety.py::test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls` | `src/mssql_database_documenter/fullrun.py` |
| S09 | `tests/test_sampler.py::test_external_view_is_skipped_in_safe_and_full_modes_with_coverage` | `src/mssql_database_documenter/profiling/sampler.py` |
| S10 | `tests/test_sampler.py::test_sampler_source_and_generated_sql_forbid_random_and_tablesample` | `src/mssql_database_documenter/profiling/sampler.py` |
| P01 | `tests/test_git_export_policy.py::test_actual_report_derivative_canary_is_removed_for_policy_matrix` | `src/mssql_database_documenter/git_export.py` |
| P02 | `tests/test_git_export_policy.py::test_default_profile_policy_masks_unknown_sensitive_and_binary_values` | `src/mssql_database_documenter/git_export.py` |
| P03 | `tests/test_git_export_policy.py::test_aggregate_only_removes_payloads_and_retains_aggregate_metrics` | `src/mssql_database_documenter/git_export.py` |
| P04 | `tests/test_git_export_policy.py::test_default_excludes_payload_but_retains_control_evidence` | `src/mssql_database_documenter/publication_contract.py` |
| P05 | `tests/test_git_export_policy.py::test_metadata_only_export_preserves_structure_and_records_dropped_legacy_fields` | `src/mssql_database_documenter/git_export.py` |
| P06 | `tests/test_git_export_policy.py::test_independent_verifier_rejects_tampered_derivative_and_unexpected_path` | `src/mssql_database_documenter/evidence_safety.py` |
| P07 | `tests/test_git_export_policy.py::test_profile_policy_manifest_counters_and_checksums_are_accurate` | `src/mssql_database_documenter/git_export.py` |
| P08 | `tests/test_git_export_policy.py::test_failed_publication_audit_leaves_no_final_target` | `src/mssql_database_documenter/git_export.py` |
| P09 | `tests/test_git_export_policy.py::test_actual_report_derivative_canary_is_removed_for_policy_matrix` | `OPERATOR_RUN_GUIDE.md` |
| P10 | `tests/test_git_export_policy.py::test_masked_only_transforms_every_edge_case_with_export_scoped_tokens` | `src/mssql_database_documenter/git_export.py` |
| P11 | `tests/test_git_export_policy.py::test_masked_only_transforms_every_edge_case_with_export_scoped_tokens` | `src/mssql_database_documenter/git_export.py` |
| P12 | `tests/test_git_export_policy.py::test_masked_only_rejects_duplicate_headers_and_row_width_mismatches` | `src/mssql_database_documenter/git_export.py` |
| P13 | `tests/test_git_export_policy.py::test_independent_verifier_rejects_raw_and_local_mask_tokens_in_samples` | `src/mssql_database_documenter/evidence_safety.py` |
| P14 | `tests/test_git_export_policy.py::test_raw_policy_is_rejected_without_partial_target` | `src/mssql_database_documenter/publication_contract.py` |
| P15 | `tests/test_evidence_safety.py::test_final_catalogue_classification_catches_earlier_unknown_profile` | `src/mssql_database_documenter/evidence_safety.py` |
| C01 | `tests/test_comparison.py::test_availability_document_distinguishes_complete_skipped_failed_and_unsupported` | `src/mssql_database_documenter/comparison/availability.py` |
| C02 | `tests/test_comparison.py::test_persisted_complete_empty_category_supports_genuine_added` | `src/mssql_database_documenter/comparison/loaders.py` |
| C03 | `tests/test_comparison.py::test_header_only_legacy_placeholder_does_not_create_false_added` | `src/mssql_database_documenter/comparison/availability.py` |
| C04 | `tests/test_comparison.py::test_changed_visibility_scope_suppresses_absence_and_field_claims` | `src/mssql_database_documenter/comparison/engine.py` |
| C05 | `tests/test_comparison.py::test_three_run_uncertainty_does_not_emit_false_timeline_events_or_deltas` | `src/mssql_database_documenter/comparison/engine.py` |
| C06 | `tests/test_comparison.py::test_all_required_three_run_timeline_patterns` | `src/mssql_database_documenter/comparison/diff.py` |
| C07 | `tests/test_comparison.py::test_procedure_hash_change_and_mixed_mode_warning` | `src/mssql_database_documenter/comparison/engine.py` |
| C08 | `tests/test_comparison.py::test_static_html_export_survives_safe_renderer_with_full_evidence` | `src/mssql_database_documenter/comparison/exporters.py` |
| C09 | `tests/test_comparison.py::test_manifested_runs_compare_and_export_without_merging_data` | `src/mssql_database_documenter/comparison/engine.py` |
| D01 | `tests/test_profiling_extrema.py::test_stage_uses_native_decimal_then_serializes_exactly` | `src/mssql_database_documenter/profiling/extrema.py` |
| D02 | `tests/test_profiling_extrema.py::test_lossless_and_stable_serialization_fixtures` | `src/mssql_database_documenter/profiling/extrema.py` |
| D03 | `tests/test_profiling_extrema.py::test_bit_and_unsupported_specialized_type_policy` | `src/mssql_database_documenter/profiling/extrema.py` |
| D04 | `tests/test_profiling_extrema.py::test_empty_or_all_null_keeps_other_metrics_and_truthful_extrema_status` | `src/mssql_database_documenter/profiling/stages.py` |
| D05 | `tests/test_comparison.py::test_legacy_lexical_extrema_are_not_compared_with_native_v1` | `src/mssql_database_documenter/comparison/engine.py` |
| D06 | `tests/test_profiling_extrema.py::test_distribution_is_native_and_hard_bounded` | `src/mssql_database_documenter/fullrun.py` |
| L01 | `tests/test_database_allowlist.py::test_single_multi_and_whitespace_selection_preserve_canonical_identity` | `src/mssql_database_documenter/config.py` |
| L02 | `tests/test_database_allowlist.py::test_cli_rejects_unknown_and_empty_explicit_target_without_connection_or_output` | `src/mssql_database_documenter/cli.py` |
| L03 | `tests/test_database_allowlist.py::test_web_rejects_invalid_selection_before_job_submission` | `src/mssql_database_documenter/web/app.py` |
| L04 | `tests/test_database_allowlist.py::test_offline_dry_run_remains_available_without_live_configuration` | `src/mssql_database_documenter/cli.py` |
| L05 | `tests/test_web_app.py::test_operator_guide_has_required_safe_sequence` | `OPERATOR_RUN_GUIDE.md` |
| R01 | `tests/test_run_lifecycle.py::test_all_modes_require_exact_unique_plan_with_policy_consistent_skips` | `src/mssql_database_documenter/lifecycle.py` |
| R02 | `tests/test_cli_report_semantics.py::test_staged_cli_reports_success_separately_from_partial_discovery` | `src/mssql_database_documenter/cli.py` |
| R03 | `tests/test_run_lifecycle.py::test_direct_inventory_has_an_independent_two_stage_completion_contract` | `src/mssql_database_documenter/inventory.py` |
| R04 | `tests/test_run_lifecycle.py::test_missing_duplicate_and_invalid_mode_skip_never_complete` | `src/mssql_database_documenter/lifecycle.py` |
| R05 | `tests/test_run_lifecycle.py::test_warnings_failure_and_cancellation_do_not_mask_coverage` | `src/mssql_database_documenter/lifecycle.py` |
| R06 | `tests/test_file_browser.py::test_partial_manifest_is_indexed_without_mutable_registry` | `src/mssql_database_documenter/runtime.py` |
| R07 | `tests/test_run_lifecycle.py::test_recoverable_finalization_error_cannot_leave_a_green_summary` | `src/mssql_database_documenter/reporting/stages.py` |
| R08 | `tests/test_git_export_policy.py::test_partial_run_is_rejected_before_publication_destination_creation` | `src/mssql_database_documenter/git_export.py` |
| X01 | `tests/test_connection_lifecycle.py::test_timeout_setup_failure_is_primary_and_connection_is_cleaned` | `src/mssql_database_documenter/connection.py` |
| X02 | `tests/test_connection_lifecycle.py::test_rollback_failure_still_attempts_close_exactly_once` | `src/mssql_database_documenter/connection.py` |
| X03 | `tests/test_connection_lifecycle.py::test_acquisition_failure_performs_no_cleanup_and_no_retry` | `src/mssql_database_documenter/connection.py` |
| X04 | `tests/test_connection_lifecycle.py::test_primary_error_wins_and_receives_sanitized_cleanup_notes` | `src/mssql_database_documenter/connection.py` |
| X05 | `tests/test_connection_lifecycle.py::test_fullrun_cleanup_failure_is_manifested_as_partial_failure` | `src/mssql_database_documenter/fullrun.py` |
| X06 | `tests/test_connection_lifecycle.py::test_driver_contract_remains_read_only_single_connection` | `src/mssql_database_documenter/connection.py` |
| T01 | `tests/test_remediation_traceability.py::test_every_acceptance_id_links_to_existing_test_and_source` | `V3_1_2_TEST_TRACEABILITY.md` |
| T02 | `tests/test_read_safety.py::test_nested_tsql_udf_chain_is_traversed_to_its_remote_leaf` | `V3_1_2_TEST_TRACEABILITY.md` |
| T03 | `tests/test_remediation_traceability.py::test_every_acceptance_id_links_to_existing_test_and_source` | `V3_1_2_TEST_TRACEABILITY.md` |
| T04 | `tests/test_remediation_traceability.py::test_prompt11_tests_have_no_skip_or_xfail_directives` | `tests/test_remediation_traceability.py` |
| T05 | `tests/test_inventory.py::test_all_metadata_queries_pass_safety_gate` | `src/mssql_database_documenter/safety.py` |

## Interpretation constraints

- A passing synthetic suite proves the application contract against controlled inputs; it does not claim live SQL Server integration.
- The two Prompt 11 additions exercise public behavior and contain negative assertions: nested UDF traversal denies a remote leaf without disclosing its database, and the staged CLI exposes successful requested work separately from partial discovery without connecting.
- Platform-specific reparse-point tests may skip only when the operating system cannot create the required primitive. Prompt 11 adds no skip or xfail directive.
- Prompt 12, release freeze, packaging, deployment, commit, push, and live database validation remain outside this prompt.
