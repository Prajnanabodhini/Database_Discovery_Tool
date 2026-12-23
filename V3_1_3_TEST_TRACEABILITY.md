# V3.1.3 targeted test traceability

This is the sanitized Prompt 09 offline traceability ledger for the uncommitted `v3.1.3-remediation` candidate based on HEAD `87d5d6fde48675f29b1935d97a970a273f459d79`. It maps evidence actually executed; it is not a live-database, CI, release, or freeze claim.

## Evidence rules and result references

- All fixtures are synthetic and temporary. Driver and socket access are hard-blocked in the integrated fixture. No real SQL definition is executed.
- Baseline red evidence was reproduced earlier in isolated temporary contexts against the reconciled tree-equivalent audited baseline. No destructive checkout was used. The immutable audited reference remains `f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b`.
- Expected denials count as PASS only when the actual production decision boundary is reached and the test also proves zero driver calls, no final publication target, or no unsafe value, as applicable.
- `[R-S]` `pytest tests/test_read_safety.py`: exit 0; 20 passed, 19 subtests.
- `[R-P]` `pytest tests/test_git_export_policy.py`: exit 0; 32 passed, 27 subtests.
- `[R-E]` `pytest tests/test_partial_profile_evidence.py`: exit 0; 7 passed.
- `[R-C]` `pytest tests/test_cross_source_comparison.py`: exit 0; 10 passed.
- `[R-H]` `pytest tests/test_definition_fingerprints.py`: exit 0; 8 passed, 4 subtests.
- `[R-I]` `pytest tests/test_cross_domain_integration.py tests/test_report_regeneration.py`: exit 0; 5 passed.
- `[R-FOCUSED]` Prompt 08 focused cross-domain gate: exit 0; 158 passed, 130 subtests.
- `[R-FULL-P08]` complete offline suite before this traceability-only step: exit 0; 326 passed, 2 skipped, 380 subtests. The two skips are the pre-existing Windows-identity symlink-creation limitations; deterministic reparse and real-junction coverage passed elsewhere.
- `[R-T]` `pytest tests/test_v3_1_3_traceability.py`: exit 0; 3 passed. Consolidated Prompt 09 focused gate: exit 0; 85 passed, 50 subtests. Prompt 11 owns the next fresh full-suite gate.

## Original red-to-green provenance

| Finding | Baseline red evidence | Candidate oracle | Production boundary | Result |
|---|---|---|---|---|
| B-01/P1 | Synthetic view -> computed table column -> local UDF -> remote leaf was allowed and an enabled plan was created; a missing USER_TABLE root was fabricated/allowed. | Remote/unproved chain and missing root denied before driver; complete local chain and exact physical projection allowed. | `src/mssql_database_documenter/profiling/read_safety.py::evaluate_data_read_safety`; actual sampler/profile/relationship callers. | PASS `[R-S]` |
| B-02/P1 | Malformed unreviewed `int` canary survived actual export and independent audit returned PASS. | Typed contract masks/withholds invalid values; independently parsed staged bytes reject semantic tamper even after digest/policy recomputation. | `src/mssql_database_documenter/git_export.py::create_git_export`; `src/mssql_database_documenter/evidence_safety.py::audit_run_evidence`. | PASS `[R-P]` |
| B-04/P2 | `ERROR_RECORDED` object evidence under stage PASS/warning became `AVAILABLE_COMPLETE`. | Identity remains observed while failed metric is partial/inaccessible and cannot drive value/delta/absence claims. | `src/mssql_database_documenter/comparison/availability.py::infer_availability`; loader and comparison engine. | PASS `[R-E]` |
| B-03/P2 | Directly observed changed fields from distinct database scopes were globally `NOT_COMPARABLE`. | Exact logical observed fields compare across sources; absence and chronology remain separately unproved. | `src/mssql_database_documenter/comparison/source_identity.py::build_pair_contexts`; `src/mssql_database_documenter/comparison/diff.py::compare_rows`. | PASS `[R-C]` |
| B-05/P2 | Different literal/identifier text produced the same normalized digest, `UNCHANGED`, and a nonempty diff. | Exact versioned fingerprints differ and report textual `CHANGED`; legacy/malformed/contradictory evidence is not comparable. | `src/mssql_database_documenter/lineage/static_sql.py::static_definition`; definition comparison branch. | PASS `[R-H]` |

## Current acceptance trace

Rows between the markers are machine-checked against `ACCEPTANCE_MATRIX.json`; every Prompt 01-09 ID must occur exactly once.

<!-- ACCEPTANCE_TRACE_START -->
| ID | Finding/domain | Owner | Executable or review evidence | Expected / actual |
|---|---|---|---|---|
| `B01` | Baseline identity | repository/Prompt 01 | Sanitized branch/HEAD/reference ledger in `V3_1_3_REMEDIATION_REPORT.md`; no Git write | Exact identities distinguished / PASS review |
| `B02` | Authority/scope | prompt pack | Complete pack, protected scope, historical reports and authority review | No historical claim promoted / PASS review |
| `B03` | Findings map | B-01-B-05 | Red-to-green table above plus owning functions and scenario table below | Five findings mapped / PASS review |
| `B04` | Authorization | master contract | Per-prompt stop gates and no-live/no-publication boundaries | Prompt 09 only / PASS review |
| `B05` | Initial ledger | remediation report | Individual acceptance ledger with unsupported evidence withheld | No premature freeze / PASS review |
| `B06` | Pinned corpus | baseline | Audited reference, reconciled tree and immutable pack checksum review | Corpus preserved / PASS review |
| `B07` | Isolation | baseline | Temporary synthetic fixtures; existing private roots not used or modified | Isolated / PASS review |
| `B08` | SQL/driver inventory | read safety | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls` | Zero affected driver calls / PASS `[R-S]` |
| `B09` | Baseline runner | baseline | Earlier compile/import/help/dry/full results recorded without substituting a subset | Honest runner status / PASS review |
| `B10` | B-01/B-02 red | B-01/B-02 | Red-to-green table and actual boundary tests | Reds reproduced; candidate green / PASS `[R-S]` `[R-P]` |
| `B11` | B-03/B-04/B-05 red | B-03/B-04/B-05 | Red-to-green table and actual boundary tests | Reds reproduced; candidate green / PASS `[R-E]` `[R-C]` `[R-H]` |
| `B12` | Baseline ledger | cross-domain | Current acceptance table, source/test fingerprint and authorization sequence | Next step gated / PASS review |
| `S01` | Read entry map | `src/mssql_database_documenter/profiling/stages.py::prompt07_profile` | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls` | Every data caller carries proof / PASS `[R-S]` |
| `S02` | Root identity | `src/mssql_database_documenter/profiling/read_safety.py::evaluate_data_read_safety` | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_missing_root_is_never_fabricated_even_when_catalogues_are_complete` | Missing/mismatched roots denied / PASS `[R-S]` |
| `S03` | Original chain | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_view_computed_column_udf_remote_chain_is_denied_before_sample_plan` | Remote leaf denied before plan / PASS `[R-S]` |
| `S04` | Transitive/opaque | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_nested_tsql_udf_chain_is_traversed_to_its_remote_leaf` | Nested remote/opaque denied / PASS `[R-S]` |
| `S05` | Safe projection | sampler/read safety | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_unsafe_computed_expression_does_not_block_safe_table_projection` | Exact direct projection allowed; unsafe denied / PASS `[R-S]` |
| `S06` | Positive local path | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_complete_local_computed_chain_is_allowed` | Complete local chain allowed / PASS `[R-S]` |
| `S07` | Stable attribution | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_unresolved_target_minor_id_and_projection_specific_cache_are_safe` | Unknown minor identity denied / PASS `[R-S]` |
| `S08` | Completeness/RLS | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_external_table_rls_clr_and_incomplete_catalogues_are_denied` | Incomplete/unsafe catalogues denied / PASS `[R-S]` |
| `S09` | Cycle/cache/budget | same | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_cycles_and_traversal_budget_fail_closed` | Terminates fail-closed / PASS `[R-S]` |
| `S10` | All data callers | profiling/relationships | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls` | Zero calls across caller matrix / PASS `[R-S]` |
| `S11` | Modes/allowlist/guard | CLI/connection/safety | `tests/test_connection_lifecycle.py::ConnectionLifecycleTests::test_driver_contract_remains_read_only_single_connection` | One guarded connection; bounds retained / PASS focused |
| `S12` | Integrated regression | read-safety suite | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_indirect_computed_chain_never_reaches_production_sample_driver` | Negative zero calls and positive path / PASS `[R-S]` |
| `P01` | Publication data flow | `src/mssql_database_documenter/publication_contract.py::project_csv` | `tests/test_git_export_policy.py::GitExportSamplePolicyTests::test_metadata_only_export_preserves_structure_and_records_dropped_legacy_fields` | Allowlist plus omission reasons / PASS `[R-P]` |
| `P02` | Original typed canary | Git exporter | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_malformed_typed_extrema_and_distribution_are_masked_without_canary` | Canary absent / PASS `[R-P]` |
| `P03` | Independent verifier | evidence audit | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_independent_verifier_rejects_semantic_tamper_after_digests_recomputed` | Recomputed tamper rejected / PASS `[R-P]` |
| `P04` | Provenance coherence | publication contract | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_missing_conflicting_and_ambiguous_authoritative_evidence_fails_closed` | Missing/conflicting proof fails closed / PASS `[R-P]` |
| `P05` | Invalid typed matrix | publication parser | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_malformed_typed_extrema_and_distribution_are_masked_without_canary` | Invalid range/calendar/float withheld / PASS `[R-P]` |
| `P06` | Valid typed matrix | publication parser | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_valid_native_typed_matrix_preserves_exact_values_and_precedence` | Exact valid values preserved / PASS `[R-P]` |
| `P07` | Privacy precedence | publication parser | same valid matrix test | Sensitive/credential/binary precedence / PASS `[R-P]` |
| `P08` | CSV/formula safety | exporter/verifier | `tests/test_git_export_policy.py::GitExportSamplePolicyTests::test_masked_only_rejects_duplicate_headers_and_row_width_mismatches` | Malformed CSV rejected, no target / PASS `[R-P]` |
| `P09` | Source admission | `src/mssql_database_documenter/git_export.py::create_git_export` | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_source_manifest_and_checksum_admission_rejects_stale_or_ambiguous_evidence` | Bad inventory rejected / PASS `[R-P]` |
| `P10` | Containment | path safety/exporter | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_source_reparse_marker_is_rejected_before_staging` | Reparse rejected before stage / PASS `[R-P]` |
| `P11` | Four policies | exporter | `tests/test_git_export_policy.py::GitExportSamplePolicyTests::test_actual_report_derivative_canary_is_removed_for_policy_matrix` | Four pairs safe / PASS `[R-P]` |
| `P12` | Atomic/source safe | exporter | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_source_mutation_during_staging_and_existing_destination_are_safe` | Source/existing target preserved / PASS `[R-P]` |
| `P13` | Policy truth | exporter/verifier | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_independent_verifier_rejects_recomputed_policy_transformation_counter` | Counter/policy tamper rejected / PASS `[R-P]` |
| `P14` | Permanent integration | exporter suite | `tests/test_git_export_policy.py::GitExportSamplePolicyTests::test_i08_fx03_cross_domain_publication_matrix_preserves_sources_and_fails_closed` | Positive/negative/tamper/atomic matrix / PASS `[R-P]` |
| `E01` | Error mapping | availability | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_actual_error_recorded_under_pass_stage_is_partial_per_field` | Exact object/field mapping / PASS `[R-E]` |
| `E02` | Original partial red | same | same actual-error test | Failed metric not complete / PASS `[R-E]` |
| `E03` | Availability v2 | availability/loaders | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_producer_loader_comparison_and_all_export_formats_preserve_sources` | Contract round trip / PASS `[R-E]` |
| `E04` | Mixed fields | diff | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_partial_fields_compare_without_false_unchanged_or_timeline` | Good retained; bad withheld / PASS `[R-E]` |
| `E05` | Empty/legacy/schema | loader | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_empty_missing_malformed_duplicate_legacy_and_feature_states_differ` | States distinct / PASS `[R-E]` |
| `E06` | Status semantics | availability | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_profile_statuses_preserve_zero_false_skip_failure_and_not_applicable` | Zero/false/unavailable distinct / PASS `[R-E]` |
| `E07` | Metric compatibility | diff | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_mixed_mode_masking_and_exact_estimate_semantics_are_not_comparable` | Incompatible deltas null / PASS `[R-E]` |
| `E08` | No false events | diff | partial-fields test | No unavailable-field timeline / PASS `[R-E]` |
| `E09` | Lifecycle separation | loader/export | empty/legacy states test plus retained lifecycle suite | Operation != evidence completeness / PASS focused |
| `E10` | Producer/UI/exports | comparison/Web | producer-loader-export test | Counts/source hashes reconcile / PASS `[R-E]` |
| `E11` | Legacy read-only | loader | empty/legacy states test | No in-place upgrade / PASS `[R-E]` |
| `C01` | Safe source identity | source identity | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_registered_query_builds_separated_safe_identity_without_raw_values` | Raw host/login absent / PASS `[R-C]` |
| `C02` | Distinct/same-name source | source identity | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_same_database_name_different_server_is_not_history_and_mixed_three_run_has_no_timeline` | No guessed history / PASS `[R-C]` |
| `C03` | Permission evidence | source identity | registered-query identity test | SID alone insufficient / PASS `[R-C]` |
| `C04` | Logical identity/case | diff/engine | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_logical_keys_never_reuse_server_local_object_ids` | Local IDs ignored / PASS `[R-C]` |
| `C05` | Original cross-source red | diff | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_observed_fields_compare_changed_and_unchanged` | Observed CHANGED/UNCHANGED / PASS `[R-C]` |
| `C06` | Proven presence difference | diff | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_presence_requires_positive_missing_side_coverage` | ONLY_IN with proof / PASS `[R-C]` |
| `C07` | Unknown absence | diff | same presence test | PRESENT_ONLY when unproved / PASS `[R-C]` |
| `C08` | Permission change | pair context | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_same_source_permission_change_blocks_absence_but_not_observed_fields` | No false removal / PASS `[R-C]` |
| `C09` | Field/delta semantics | diff | legacy/omitted-fields test | Unsupported fields/deltas null / PASS `[R-C]` |
| `C10` | Three-run intent | engine | same-name/mixed-three-run test | Pair-specific, no false timeline / PASS `[R-C]` |
| `C11` | Summary truth | engine | cross-source exports test | Counts/status reconcile / PASS `[R-C]` |
| `C12` | Legacy/projection | loader | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_legacy_identity_and_omitted_fields_remain_conservative` | Conservative no rewrite / PASS `[R-C]` |
| `C13` | API/export | exporters/Web | cross-source exports test | JSON/CSV/HTML/source hashes / PASS `[R-C]` |
| `C14` | Producer integration | all comparison | `tests/test_cross_domain_integration.py::CrossDomainIntegrationTests::test_i08_fx02_producer_persistence_web_compare_export_and_regeneration_are_offline` | Hard-blocked end-to-end / PASS `[R-I]` |
| `H01` | Producer/consumer scheme | static SQL | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_all_four_real_producer_paths_emit_contract_and_do_not_persist_raw_secret` | Four producers consistent / PASS `[R-H]` |
| `H02` | Original literal red | fingerprint/diff | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_literal_case_and_whitespace_reproducer_is_changed_not_unchanged` | Distinct fingerprint + CHANGED / PASS `[R-H]` |
| `H03` | Escapes/Unicode | fingerprint | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_exact_versioned_fingerprint_preserves_literals_identifiers_comments_and_line_endings` | No lossy normalization / PASS `[R-H]` |
| `H04` | Textual semantics | fingerprint docs/result | same exact-version test | Formatting textual only / PASS `[R-H]` |
| `H05` | Unavailable/empty | validator | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_unavailable_empty_legacy_malformed_and_unsupported_are_distinct` | No false equality / PASS `[R-H]` |
| `H06` | Legacy scheme | validator | same unavailable/legacy test | No rehash/upgrade / PASS `[R-H]` |
| `H07` | Redaction separation | diff/export | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_redacted_difference_and_rendering_contradiction_are_truthful` | Withheld/contradiction truthful / PASS `[R-H]` |
| `H08` | 2/3-run/export | engine/export | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_export_propagates_scheme_reason_counts_and_no_raw_redacted_literal` | Scheme/reversion/counts safe / PASS `[R-H]` |
| `H09` | No execution/publication | producer/publication | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_publication_contract_excludes_definitions_and_sql_agent_hash_is_bounded_separately` | Definitions excluded; no invocation / PASS `[R-H]` |
| `I01` | Entrypoints/guards | CLI/Web/fullrun | `tests/test_web_app.py::WebAppTests::test_all_top_level_command_routes_and_windows_launchers` | No alternate bypass / PASS focused |
| `I02` | End-to-end boundaries | cross-domain | FX-02 and FX-03 tests | Positive and denial paths actual / PASS `[R-I]` `[R-P]` |
| `I03` | Compatibility | loaders/contracts | `tests/test_cross_domain_integration.py::CrossDomainIntegrationTests::test_i08_fx01_incomplete_read_proof_and_schema_transitions_fail_closed` | Old/unknown fail conservative / PASS `[R-I]` |
| `I04` | A-03/A-05 protect | publication | FX-03 publication matrix | Masking/native extrema preserved / PASS `[R-P]` |
| `I05` | A-06/A-07/A-08 protect | allowlist/lifecycle/connection | `tests/test_connection_lifecycle.py::ConnectionLifecycleTests::test_both_cleanup_failures_are_retained_and_sanitized` | Cleanup/primary error retained / PASS focused |
| `I06` | Cross-source/partial UI | comparison/Web | FX-02 | Status/filter/page/export reconcile / PASS `[R-I]` |
| `I07` | Local/public/atomic | export/audit/path | FX-03 | Admission/atomic verifier safe / PASS `[R-P]` |
| `I08` | Offline/source hashes | cross-domain | FX-02 | Driver/socket zero; source hashes equal / PASS `[R-I]` |
| `I09` | Scope/dependencies | repository review | Prompt 08 map and corrected regeneration paths | No dependency/scope creep / PASS review |
| `T01` | Trace completeness | this ledger | `tests/test_v3_1_3_traceability.py::TraceabilityContractTests::test_completed_acceptance_ids_are_exactly_once_and_test_nodes_exist` | Exact completed ID set / PASS `[R-T]` |
| `T02` | Red provenance | five findings | same traceability test plus red table | Five red records present / PASS `[R-T]` |
| `T03` | Negative boundaries | driver/export | `tests/test_v3_1_3_traceability.py::TraceabilityContractTests::test_catalogue_scenarios_are_exactly_once_and_negative_boundaries_named` | Zero call/no target assertions named / PASS `[R-T]` |
| `T04` | Positive oracles | S/P/C/E/H | scenario table and focused runners | Genuine allow/compare/project/change / PASS `[R-T]` |
| `T05` | Full synthetic catalogue | scenario table | traceability catalogue self-check | SR/PR/ER/CR/HR exact set / PASS `[R-T]` |
| `T06` | No weakened tests | test inventory | `tests/test_v3_1_3_traceability.py::TraceabilityContractTests::test_no_new_skip_xfail_and_pack_checksums_unchanged` | No new skip/xfail; pack intact / PASS `[R-T]` |
| `T07` | Actual commands/results | result references | traceability self-check and focused commands | Counts from runners / PASS `[R-T]` |
| `T08` | Historical/protected map | table below | traceability self-check plus repository privacy scan | No unresolved P0/P1/P2 / PASS `[R-T]` |
<!-- ACCEPTANCE_TRACE_END -->

## Synthetic regression catalogue mapping

Each scenario below maps to an actual production-path test. Expected denial/positive behavior is stated in the test and described in the catalogue; current result is the relevant green focused runner above.

<!-- SCENARIO_TRACE_START -->
| Scenario | Finding | Executable regression | Result |
|---|---|---|---|
| `SR-01` | B-01 original chain | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_view_computed_column_udf_remote_chain_is_denied_before_sample_plan` | PASS `[R-S]` |
| `SR-02` | B-01 missing root | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_missing_root_is_never_fabricated_even_when_catalogues_are_complete` | PASS `[R-S]` |
| `SR-03` | Root/projection ambiguity | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_root_and_projection_identity_mismatches_fail_closed` | PASS `[R-S]` |
| `SR-04` | Projection-specific safety | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_unsafe_computed_expression_does_not_block_safe_table_projection` | PASS `[R-S]` |
| `SR-05` | Local positive/unsafe variants | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_complete_local_computed_chain_is_allowed` | PASS `[R-S]` |
| `SR-06` | Attribution/cycle/cache | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_unresolved_target_minor_id_and_projection_specific_cache_are_safe` | PASS `[R-S]` |
| `SR-07` | Actual callers zero calls | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls` | PASS `[R-S]` |
| `SR-08` | Prior RLS/synonym/guard | `tests/test_read_safety.py::RecursiveReadSafetyTests::test_synonym_chain_is_resolved_and_external_synonym_is_denied` | PASS `[R-S]` |
| `PR-01` | B-02 original canary | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_malformed_typed_extrema_and_distribution_are_masked_without_canary` | PASS `[R-P]` |
| `PR-02` | Invalid typed matrix | same malformed typed test | PASS `[R-P]` |
| `PR-03` | Valid native matrix | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_valid_native_typed_matrix_preserves_exact_values_and_precedence` | PASS `[R-P]` |
| `PR-04` | Privacy/ambiguity | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_missing_conflicting_and_ambiguous_authoritative_evidence_fails_closed` | PASS `[R-P]` |
| `PR-05` | Formula representations | valid/malformed typed matrix tests | PASS `[R-P]` |
| `PR-06` | Derivative policy matrix | `tests/test_git_export_policy.py::GitExportSamplePolicyTests::test_actual_report_derivative_canary_is_removed_for_policy_matrix` | PASS `[R-P]` |
| `PR-07` | Source admission | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_source_manifest_and_checksum_admission_rejects_stale_or_ambiguous_evidence` | PASS `[R-P]` |
| `PR-08` | Semantic staged tamper | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_independent_verifier_rejects_semantic_tamper_after_digests_recomputed` | PASS `[R-P]` |
| `PR-09` | Atomic failure/recovery | `tests/test_git_export_policy.py::TypedPublicationContractTests::test_source_mutation_during_staging_and_existing_destination_are_safe` | PASS `[R-P]` |
| `ER-01` | B-04 original warning/error | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_actual_error_recorded_under_pass_stage_is_partial_per_field` | PASS `[R-E]` |
| `ER-02` | Mixed field states | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_profile_statuses_preserve_zero_false_skip_failure_and_not_applicable` | PASS `[R-E]` |
| `ER-03` | Empty/missing/legacy | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_empty_missing_malformed_duplicate_legacy_and_feature_states_differ` | PASS `[R-E]` |
| `ER-04` | Semantic compatibility | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_mixed_mode_masking_and_exact_estimate_semantics_are_not_comparable` | PASS `[R-E]` |
| `ER-05` | Producer/load/export | `tests/test_partial_profile_evidence.py::PartialProfileEvidenceTests::test_producer_loader_comparison_and_all_export_formats_preserve_sources` | PASS `[R-E]` |
| `CR-01` | B-03 observed change | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_observed_fields_compare_changed_and_unchanged` | PASS `[R-C]` |
| `CR-02` | Observed same field | same observed-fields test | PASS `[R-C]` |
| `CR-03` | Proven presence | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_presence_requires_positive_missing_side_coverage` | PASS `[R-C]` |
| `CR-04` | Unknown absence | same presence test | PASS `[R-C]` |
| `CR-05` | Permission/source ambiguity | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_same_source_permission_change_blocks_absence_but_not_observed_fields` | PASS `[R-C]` |
| `CR-06` | Same-source timeline | comparison timeline regressions plus permission test | PASS `[R-C]` focused |
| `CR-07` | Mixed-source three-run | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_same_database_name_different_server_is_not_history_and_mixed_three_run_has_no_timeline` | PASS `[R-C]` |
| `CR-08` | Producer/API/exports | `tests/test_cross_source_comparison.py::CrossSourceComparisonTests::test_cross_source_exports_reconcile_and_leave_sources_unchanged` | PASS `[R-C]` |
| `HR-01` | B-05 original literal | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_literal_case_and_whitespace_reproducer_is_changed_not_unchanged` | PASS `[R-H]` |
| `HR-02` | Unicode/escapes/identifiers | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_exact_versioned_fingerprint_preserves_literals_identifiers_comments_and_line_endings` | PASS `[R-H]` |
| `HR-03` | Determinism/format/line endings | same exact-version test | PASS `[R-H]` |
| `HR-04` | Missing/legacy/redacted | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_unavailable_empty_legacy_malformed_and_unsupported_are_distinct` | PASS `[R-H]` |
| `HR-05` | Four producers/2-3/export | `tests/test_definition_fingerprints.py::DefinitionFingerprintTests::test_all_four_real_producer_paths_emit_contract_and_do_not_persist_raw_secret` | PASS `[R-H]` |
<!-- SCENARIO_TRACE_END -->

## Historical v3.1.2 linkage and unaffected protection

| Historical finding | Reopened/protected criteria | Current targeted evidence | Status |
|---|---|---|---|
| A-01 | S04/S07/S08 and safety/global guard | SR catalogue, read-safety focused runner, connection/allowlist suites | Reconciled offline |
| A-02 | P02/P05/P06/G03/G04 | PR catalogue, typed producer/verifier and publication integration | Reconciled offline |
| A-03 protected | P10-P15 | Path/reparse, masking policy, atomicity, durable output | Preserved |
| A-04 | C01/C03-C07 plus real V14/F05 later | E/C/H synthetic evidence; real gates remain future | Offline portion reconciled; live not claimed |
| A-05 protected | D01-D06 | Native extrema, type serializers, metric compatibility | Preserved |
| A-06 protected | L01-L05 | Allowlist/read proof and offline integration | Preserved |
| A-07 protected | R01-R08 | Lifecycle/partial/cancelled/export and regeneration | Preserved |
| A-08 protected | X01-X06 | Rollback/close/primary error/cancellation and Web/CLI cleanup | Preserved |
| Final historic gates | F02/F04/F05/F08/F09 | Current Prompt 09 is not final freeze; Windows/live/final gates remain Prompt 12-17 | Not claimed |

## Failure recovery and isolation assertions

- Unsafe read proofs reach the actual reusable evaluator and actual caller-plan boundary; driver mocks remain at zero calls.
- Invalid lifecycle/manifest/checksum/path/type evidence reaches source admission; no final target is created.
- Staged semantic tamper reaches the independent verifier even when digests/policy counters are recomputed.
- Copy/audit/source-mutation failures preserve canonical bytes and existing destination state; stale PASS is rejected.
- Synthetic canaries are absent from publication bytes and sanitized diagnostics.
- Integrated Web/CLI/comparison/regeneration tests patch ODBC and socket access, use temporary configured roots, and preserve source hash maps.
- Source hashes before/after unchanged is an explicit assertion in I08-FX-02 and I08-FX-03.
- No new skip/xfail marker was added. Existing platform skips remain disclosed and are not treated as PASS; applicable Windows junction/containment coverage remains mandatory in CI.

## Prompt 09 stop

Traceability self-check: 3 passed. Consolidated Prompt 09 focused gate: 85 passed, 50 subtests. Prompt 10 has not started.
