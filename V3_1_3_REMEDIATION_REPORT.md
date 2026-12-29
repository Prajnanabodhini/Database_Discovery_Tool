# V3.1.3 remediation implementation report

This is a sanitized, current-candidate ledger. It does not replace the immutable v3.1.3 prompt pack or historical v3.1.2 reports. Only evidence actually executed is marked PASS.

## Executive verdict

- Product/package version: product v3.1.3 / Python package `0.3.3`; source, project metadata, local installed metadata, CLI, launcher and Web label agree.
- Current prompt completed: Prompt 11, full offline and independent security re-audit; Prompts 04-10 remain implemented and regression-green.
- Reference audited SHA: `f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b`.
- Prompt 04 start: branch `v3.1.3-remediation`, HEAD `87d5d6fde48675f29b1935d97a970a273f459d79`.
- Candidate state: uncommitted combined Prompt 04-11 tree; no candidate commit or CI claim. Pre-existing untracked `.vscode/` remains untouched.
- Prompt 04 acceptance: P01-P14 PASS on synthetic offline evidence.
- Prompt 05 acceptance: E01-E11 PASS on synthetic offline evidence.
- Prompt 06 acceptance: C01-C14 PASS on synthetic offline evidence.
- Prompt 07 acceptance: H01-H09 PASS on synthetic offline evidence.
- Prompt 08 acceptance: I01-I09 PASS on synthetic offline integration evidence.
- Prompt 09 acceptance: T01-T08 PASS on targeted synthetic offline evidence and machine-checked traceability.
- Prompt 10 acceptance: M01-M07 PASS on bounded version/documentation evidence.
- Prompt 11 acceptance: O01-O10 PASS on fresh isolated Windows offline evidence.
- Current decision: not ready to freeze. Prompts 12-17 and their authorizations/evidence remain outstanding.
- Next prompt: Prompt 12 only after Prompt 11 owner acceptance and explicit authorization.

## Prompt 04 finding closure

| Finding | Priority | Baseline reproduction | Source change | Permanent evidence | Acceptance | Status |
|---|---:|---|---|---|---|---|
| B-02 | P1 | Before the fix, a malformed unreviewed `int` profile cell containing a harmless text marker survived the actual exporter and the independent audit returned PASS (`canary_survived=True`, `audit_passed=True`, zero violations). | Versioned typed admission specification, independently implemented producer/verifier parsing, authoritative identity/classification/native-extrema proof, strict source admission, safe staged policy/inventory/counters and atomic destination checks. | `TypedPublicationContractTests` plus existing four-policy, derivative, masking, audit, path and cross-process tests; full offline suite PASS. | P01-P14 | PASS |

No actual disclosure or real school-data publication was observed. The reproduction and all new tests use temporary synthetic runs only.

## Prompt 04 scope

| Path | Purpose |
|---|---|
| `src/mssql_database_documenter/publication_contract.py` | Publication contract v3; typed-value/provenance specification; strict CSV projection; formula neutralization; documented source-to-stage-to-final flow. |
| `src/mssql_database_documenter/git_export.py` | Source manifest/checksum admission; authoritative profile proof; typed parsing/range/precision checks; safe classification evidence; per-artifact transformations; destination/source preservation. |
| `src/mssql_database_documenter/evidence_safety.py` | Independent staged-byte typed verifier; policy, schema, inventory, checksum, derivative and per-artifact counter reconciliation. |
| `tests/test_git_export_policy.py` | Malformed/valid typed matrices, recomputed-digest tamper, source corruption, policy pairs, formula/CSV/path/atomicity regressions. |
| `tests/test_evidence_safety.py` | Synthetic source fixtures updated to mirror real manifest/checksum and authoritative profile contracts. |
| `tests/test_file_browser.py` | Synthetic manifested-run fixtures updated for exact source inventory/checksum coverage. |
| `tests/test_web_app.py` | Web Git-export fixture updated for the required real source-admission contract. |

The implementation does not change SQL Server types, native extrema production, query/driver behavior, connection policy, mode policy, database scope or live evidence. It adds no dependency.

## Typed publication and source contract

- Publication contract: `3`.
- Typed profile-value contract: `typed-profile-v1`.
- Required native provenance: `native-sql-v1`, with matching declared/base type, serializer, extrema semantics/status, column identity and classification identity.
- Admitted families: bit; SQL integer ranges; exact decimal/numeric precision and scale; money ranges; finite round-trippable float/real; strict supported date/time/datetime/datetime2/smalldatetime/datetimeoffset representations.
- Unsupported, malformed, stale, conflicting, unproved or legacy values are masked/withheld or the source is rejected. Credential, sensitive and binary precedence remains stronger than typed admission.
- Reviewed raw non-typed labels require a coherent `Non-sensitive` override, `PRESERVE`, `HIGH` confidence and canonical reviewed provenance; arbitrary label claims do not bypass masking.
- The exact spreadsheet-neutralized representation is decoded only for semantic validation; valid negatives are neutralized exactly once. Direct and leading control/Unicode-whitespace formula forms are protected.
- The source must be a contained, complete lifecycle-v1 run whose manifest exactly matches actual files and whose non-circular SHA-256 inventory exactly covers and validates those files.
- The isolated stage is independently parsed from its actual bytes. Manifest, checksums, allowed paths/fields, deterministic derivatives, policy counters and per-artifact transformations must reconcile before atomic publication.
- Human review remains mandatory. The output explicitly makes no absolute de-identification claim and excludes local reports/definitions/comparisons unless positively contracted.

## Acceptance P01-P14

| ID | Status | Actual evidence |
|---|---|---|
| P01 | PASS | `PUBLICATION_CSV_COLUMNS` and generated-path allowlist enumerate admitted artifacts/fields; unlisted reports/definitions/logs are omitted with reasons; generated README records the admission → projection → transformation → independent verification → atomic publication flow. No raw policy exists. |
| P02 | PASS | Actual exporter regression covers malformed `int` and date extrema plus a distribution label; emitted bytes contain no raw marker and the final audit passes only after masking. |
| P03 | PASS | Staged profile bytes are semantically altered, staged SHA-256 records are recomputed, and the independent verifier still rejects the unproved typed value without echoing it in diagnostics. |
| P04 | PASS | Declared/system/profile type, normalized identity, classification, semantics, version, serializer and status are reconciled. Alias-with-base proof passes; missing, duplicate, conflicting and legacy/unproved cases fail closed or mask. |
| P05 | PASS | Executable invalid matrix covers integer overflow, Decimal precision/scale, NaN/Infinity/malformed exponent, oversize payload, invalid calendar, offset and temporal precision. |
| P06 | PASS | Executable positive matrix covers bit false, zero, negative integers/Decimal/money/float, null/blank, leap date, time/datetime variants, offsets, Unicode reviewed label and exact single formula neutralization. |
| P07 | PASS | Sensitive numeric is masked; credential is redacted; binary is binary-redacted; valid reviewed override is retained; an unproved reviewed-looking label is masked. |
| P08 | PASS | Producer and verifier enforce strict CSV parsing, case-fold duplicate headers, row width, normalized path identity and formula protection before/after representation escaping. |
| P09 | PASS | Missing/extra/stale files, missing/duplicate/malformed checksum records, invalid digest, duplicate manifest paths and lifecycle conflict are rejected before a public target exists. |
| P10 | PASS | Containment and real junction/reparse suite remains green; a deterministic source-reparse regression rejects before staging; partial/stale source protections remain green. |
| P11 | PASS | Existing actual derivative pipeline test executes all `exclude`/`masked_only` × `aggregate_only`/`mask_unknown_text` pairs, scans emitted files, checks structured output and requires independent audit PASS. |
| P12 | PASS | Source bytes/hashes remain unchanged; mid-stage source mutation, staged-audit failure and copy failure leave no final target; pre-existing destination sentinel is preserved; cross-process readability passes. |
| P13 | PASS | Policy and manifest record contract/provenance versions, source scope/hash/checksum status, omissions, per-artifact transformations and reconciled counters, staged verification flags, human review and no-anonymization statement. Counter/policy tampering is rejected after digests are recomputed. |
| P14 | PASS | Permanent offline integration regressions cover malformed and valid typed values, actual exporter/verifier, source admission, tamper, policy pairs, failure/containment and durable output. No live or real evidence was used. |

## Prompt 05 finding closure

| Finding | Priority | Baseline reproduction | Source change | Permanent evidence | Acceptance | Status |
|---|---:|---|---|---|---|---|
| B-04 (reopens A-04) | P2 | A synthetic real-shaped row with `profile_status=ERROR_RECORDED`, structured `column_profile` object error, parent stage `PASS`, and lifecycle `COMPLETED_WITH_WARNINGS` was incorrectly loaded as `AVAILABLE_COMPLETE` with absence/value support. | Availability contract v2; exact structured error scopes; strict artifact, identity and value validation; producer-stable empty schema; identity/row/field evidence; compatibility-aware pair semantics; diagnostic-only status changes; browser and export propagation. | `PartialProfileEvidenceTests`, producer empty-schema regression, comparison/loader tests, Web filter/pagination regression, and full offline suite. | E01-E11 | PASS |

No live database or private runtime evidence was used. All new Prompt 05 fixtures are synthetic and temporary.

## Prompt 05 implementation scope

| Path | Purpose |
|---|---|
| `src/mssql_database_documenter/comparison/availability.py` | Versioned v2 category/identity/row/field contract; exact producer/error scopes; strict CSV/value/identity checks; conservative legacy inference; explicit partial, skipped, failed, inaccessible, unsupported, masked, not-requested, not-applicable, bounded and complete-empty states. |
| `src/mssql_database_documenter/comparison/loaders.py` | Parse v2, validate persisted evidence against actual artifacts, recompute row/field evidence, reject contradictions and preserve v1/missing contracts as read-only conservative evidence. |
| `src/mssql_database_documenter/comparison/diff.py` | Field-compatible pair status, partial status, delta suppression, diagnostic separation and no unsupported timeline events. |
| `src/mssql_database_documenter/comparison/engine.py` | Column-profile field evidence enforcement; row-count exact/estimate compatibility; diagnostic fields separated from value comparisons. |
| `src/mssql_database_documenter/comparison/exporters.py` | Field evidence and diagnostics in CSV and static HTML as well as JSON. |
| `src/mssql_database_documenter/profiling/stages.py` | Full stable `COLUMN_PROFILE.csv` producer schema even for a genuinely queried empty catalogue. |
| `src/mssql_database_documenter/reporting/stages.py` | Producer mode, threshold, low-cardinality and count context passed into the v2 contract. |
| `src/mssql_database_documenter/web/compare_api.py`, `web/static/js/compare.js`, `web/templates/compare.html`, `web/templates/help.html` | Partial-evidence filtering, reconciled summaries/pagination, field/diagnostic rendering and operator semantics. |
| `tests/test_partial_profile_evidence.py`, `tests/test_comparison.py`, `tests/test_fullrun.py`, `tests/test_web_app.py` | Actual status reproduction, state/compatibility matrices, producer-loader-comparison-export flow, empty producer output, legacy behavior and Web reconciliation. |

## Acceptance E01-E11

| ID | Status | Actual evidence |
|---|---|---|
| E01 | PASS | Canonical `column_profile` and `low_cardinality` stages use structured schema/object/column identity where `query_name` is the actual column name. Optional external/RLS and size/count aliases use exact names; unrelated table evidence is not contaminated by an external-feature limitation. No substring error matching is used. |
| E02 | PASS | The pre-fix `ERROR_RECORDED` + stage `PASS` + warning lifecycle case now yields `AVAILABLE_PARTIAL`; identity coverage remains complete, matching structured access evidence is `INACCESSIBLE`, and metrics do not support false deltas or absence. |
| E03 | PASS | `comparison-evidence-availability-v2` emits and reloads category state, identity coverage, row state, per-field state/definition/unit/population/mode/threshold/count or extrema semantics, reason, provenance, visibility and query context. Loader recomputation rejects contradictory persisted evidence. |
| E04 | PASS | Mixed good/failed rows preserve good fields and complete catalog identity coverage while the affected row remains inaccessible/partial. A changed compatible field plus unavailable extrema yields `CHANGED_PARTIAL`, not a whole-row unchanged claim. |
| E05 | PASS | Tests distinguish complete empty, missing artifact, malformed/missing/case-colliding schema, malformed typed values, duplicate profile identities, duplicate catalogue identities, missing metric, legacy v1 and unsupported-feature evidence. The actual empty producer now emits its complete stable schema. |
| E06 | PASS | Tests cover zero and false as available, explicit `NOT_EVALUATED`, all-null extrema, large-table/type/computed/read-safety skips, structured access limitations, unstructured producer failure, unsupported type, masked value, missing metric and bounded representation. Reasons preserve the actual producer status. |
| E07 | PASS | Field pairs require matching definition, unit, population, mode, profile threshold and count semantics; extrema additionally require status, native semantics/version, base type and serialization. Exact/estimated row counts, mixed mode, masks and bounded extrema are not compared as equivalent; incompatible deltas are `null`. |
| E08 | PASS | Partial/unavailable fields cannot emit `CHANGED`, `UNCHANGED`, reverted or other timeline events. `profile_status`, `extrema_status` and `row_count_type` changes are diagnostics and do not drive value status. |
| E09 | PASS | The warning reproduction retains `COMPLETED_WITH_WARNINGS`; no lifecycle failure is fabricated. The complete suite keeps cancellation, partial/failed export, source-integrity and privacy gates green. |
| E10 | PASS | Synthetic producer/persist/load/2- and 3-run comparison covers Web filter/pagination and reconciled filtered/category/global counts, compatibility wrapper, and JSON/CSV/static HTML export. Source hashes are identical before/after; temporary fixtures create no default output or Git-export roots. |
| E11 | PASS | Missing/v1/header-only evidence is conservative and never rewritten; it cannot prove category absence. The v2 document records reader and legacy policies, and unsupported future contract versions remain `UNKNOWN_LEGACY`. |

## Prompt 05 audit boundary

- Direct optional-feature mappings for external tables, row-level security, SQL Agent and other metadata categories remain exact-name based; a feature error is not applied to every category.
- Row counts and table shapes now reject exact-versus-estimated equivalence through their producer `row_count_type`; extending full per-field v2 evidence to every non-profile derived category would be broader than B-04 and remains outside Prompt 05.
- Derived lineage, pipeline, risk and quality categories retain their existing stage contracts. No unrelated defect requiring a Prompt 05 safety stop was reproduced.
- Availability v2 is a reader/producer transition only. Existing snapshots are not migrated, edited or written back.

## Prompt 06 finding closure

| Finding | Priority | Baseline reproduction | Source change | Permanent evidence | Acceptance | Status |
|---|---:|---|---|---|---|---|
| B-03 (reopens A-04) | P2 | Two synthetic runs containing the same logical column and directly observed comparable `int`/`bigint` types were globally suppressed as `NOT_COMPARABLE` solely because the old visibility fingerprint differed. | Safe versioned source/principal/coverage identity; explicit same-source, cross-source and uncertain pair intent; exact logical identity matching; independent observed-value and absence decisions; pair-specific three-run semantics; API/UI/export propagation. | `CrossSourceComparisonTests`, updated comparison/full-run/metadata/Web tests and the complete offline suite. | C01-C14 | PASS |

No live database or real school mapping was used. All Prompt 06 source identities, structures and permission states in tests are synthetic.

## Prompt 06 implementation scope

| Path | Purpose |
|---|---|
| `src/mssql_database_documenter/comparison/source_identity.py` | Versioned allowlisted durable source, principal and coverage-capability identity; conservative persisted-contract coercion; explicit pair intent and compatibility. |
| `src/mssql_database_documenter/queries.py`, `reporting/stages.py` | Extend the existing connection-identity result with sanitized digests and permission capability scalars, then persist only the safe source-identity contract; retain SELECT-only execution and add no query. |
| `src/mssql_database_documenter/comparison/availability.py`, `loaders.py`, `normalizers.py` | Persist/reload safe source identity, fail conflicting or legacy evidence to UNKNOWN, and preserve exact NFC/trimmed logical identities without case-fold merging. |
| `src/mssql_database_documenter/comparison/diff.py`, `engine.py` | Compare positively observed compatible fields across sources; require positive compatible absence proof; distinguish temporal, structural and uncertain pairs; suppress unsupported temporal events and deltas. |
| `src/mssql_database_documenter/comparison/exporters.py` | Carry source identity, pair context, absence status and reasons through JSON, CSV and static HTML. |
| `src/mssql_database_documenter/web/compare_api.py`, `web/static/js/compare.js`, `web/templates/compare.html`, `web/templates/help.html` | Expose safe source/pair semantics, observed-only and ambiguous statuses, reasons, filtering and reconciled counts without migration-causality claims. |
| `tests/test_cross_source_comparison.py` and updated comparison/full-run/metadata/Web tests | B-03 reproduction, safe identity, permission changes, same-name/different-server, exact-case ambiguity, local-ID rejection, legacy/projection behavior, mixed three-run pairs and output reconciliation. |

## Acceptance C01-C14

| ID | Status | Actual evidence |
|---|---|---|
| C01 | PASS | `comparison-source-identity-v1` separates durable instance/database identity, principal evidence and coverage capability. Persisted/API/export values are allowlisted SHA-256 identities and scalar states; unexpected raw host/login keys are discarded. |
| C02 | PASS | The already-registered SELECT-only `connection_identity` query supplies precomputed instance, database and principal digests plus effective permission scalars. No extra query, permission change, secret hash or cross-database SQL was added. Producer tests prove raw host/login values do not persist. |
| C03 | PASS | `comparison-pair-context-v1` distinguishes `SAME_SOURCE_HISTORY`, `SAME_SOURCE_STRUCTURAL_UNORDERED`, `CROSS_SOURCE_STRUCTURAL` and `UNCERTAIN_SOURCE`; history additionally requires strictly increasing timestamps. Same-name databases on different servers are not inferred to be one timeline. |
| C04 | PASS | Cross-source matching uses logical names rather than server-local object/principal/file/index/policy identifiers. Exact NFC/trim identity preserves case-distinct objects; case-fold-equivalent collisions produce `IDENTITY_MAPPING_AMBIGUOUS` instead of a guessed match. |
| C05 | PASS | Directly observed, semantically compatible fields compare as `CHANGED` or `UNCHANGED` across known distinct sources even when coverage differs. The pre-fix B-03 reproduction now reports the observed type difference without claiming surrounding inventory completeness. |
| C06 | PASS | One-sided rows become `ONLY_IN_A`/`ONLY_IN_B` only with positive compatible complete coverage and known mapping. Partial, unknown or incompatible missing-side coverage yields `PRESENT_ONLY_ON_A_OBSERVED`/`PRESENT_ONLY_ON_B_OBSERVED` with explicit unknown/not-comparable absence evidence. |
| C07 | PASS | Same-source chronological pairs retain genuine `ADDED`, `REMOVED`, changed/unchanged and reversion behavior only when identity, time and coverage evidence support it. A changed permission capability cannot create a false removal; matching observed fields remain usable. |
| C08 | PASS | Mixed-source or non-temporal three-run comparisons retain A-B, B-C and A-C evidence under `PAIR_SPECIFIC`; they emit no unsupported `REVERTED_TO_A` or other temporal event. Existing genuine same-source three-run/reversion regressions remain green. |
| C09 | PASS | Pair evidence is reason-coded and field-semantic compatibility from Prompt 05 remains authoritative. Omitted definitions/metrics, incompatible units/populations/modes/count semantics and unknown values emit no invented zero, raw diff, absolute delta or percent delta. |
| C10 | PASS | Legacy/missing/conflicting source identity and sanitized projections fail conservatively to `UNKNOWN`/uncertain intent. Positively observed compatible projected fields remain useful, while omitted fields and absence remain unproved; historical files are never rewritten. |
| C11 | PASS | Producer-to-loader tests persist the same safe source contract in run summary and evidence availability, reconcile them, and downgrade conflicts. Same SID with changed permission evidence is explicitly not coverage compatibility or source/visibility proof. |
| C12 | PASS | JSON, CSV, static HTML and Web API/UI carry source identity, pair context, pair/absence evidence and reasons. Status filtering, pagination, category/global counts and exports reconcile without a fake zero-change success when rows are uncertain or observed-only. |
| C13 | PASS | The required synthetic matrix covers distinct DB names with same/different observed types, proved/unproved one-sided presence, permission changes, same-name DB on distinct servers, exact-case ambiguity, legacy/projection omissions, mixed three-run pairs and server-local-ID changes. Prior same-database comparison tests remain green. |
| C14 | PASS | All comparison work remained offline and in memory unless tests wrote temporary local exports. No real DB1/DB2 data, private owner mapping, network publication, source merge or business-rule decision occurred; actual DB1-vs-DB2 smoke remains owned by Prompt 15. |

## Prompt 06 audit boundary

- Source identity describes evidence provenance and comparison intent; it does not establish business equivalence, migration direction, school ordering or causal change.
- Coverage compatibility requires known matching source identity plus compatible capability evidence. Database name, display label, login/SID equality or a successful parent stage is never sufficient by itself.
- The existing connection-identity query was extended without adding a round trip. Its raw transient values remain subject to the Prompt 03 connection sanitization boundary; only allowlisted digests and capability scalars enter comparison artifacts.
- RLS and other cross-source identities now use logical names rather than local numeric IDs. The RLS producer adds policy schema/name to its existing bounded registered query result; it does not add a query.
- Actual private DB1-vs-DB2 execution and evidence remain outside this prompt and require Prompt 15 authorization.

## Prompt 07 finding closure

| Finding | Priority | Baseline reproduction | Source change | Permanent evidence | Acceptance | Status |
|---|---:|---|---|---|---|---|
| B-05 (inherited A-04/C07 issue) | P2 | `SELECT N'A  B' AS [CaseName]` and `select n'a b' AS [casename]` produced the same legacy digest; comparison reported `UNCHANGED` while simultaneously carrying a unified diff. | Domain-separated exact captured-text fingerprint v1; explicit status/reason/provenance; strict reliable equal-version comparison; sanitized rendering separated from digest evidence; contradiction and redaction-aware difference states; schema/API/export/UI propagation. | `DefinitionFingerprintTests`, upgraded comparison/Web producer fixtures, focused compatibility suite and complete offline suite. | H01-H09 | PASS |

No definition was executed, repaired, externally transmitted or retrieved from a live database. All Prompt 07 definitions and secrets are synthetic.

## Prompt 07 implementation scope

| Path | Purpose |
|---|---|
| `src/mssql_database_documenter/lineage/static_sql.py` | Define `sql-definition-exact-v1`, domain-separated SHA-256 over exact UTF-8 captured text with preserved line endings; emit and validate status, reason, scheme, encoding, algorithm and provenance. |
| `src/mssql_database_documenter/lineage/stages.py` | Apply the same producer to views, procedures, functions and triggers and preserve a stable fingerprint/status schema for header-only catalogues. |
| `src/mssql_database_documenter/reporting/stages.py` | Label local object documentation as a versioned definition fingerprint with scheme/status/reason instead of an unexplained legacy hash. |
| `src/mssql_database_documenter/comparison/diff.py`, `comparison/engine.py` | Compare only reliable equal-version fingerprints, separate exact fingerprint decisions from sanitized diffs, fail legacy/malformed/unavailable/contradictory evidence closed and prevent false temporal events. |
| `src/mssql_database_documenter/comparison/exporters.py` | Propagate safe fingerprint evidence and redacted/withheld difference reasons through JSON, CSV and static HTML. |
| `src/mssql_database_documenter/web/compare_api.py`, `web/static/js/compare.js`, `web/templates/compare.html`, `web/templates/help.html` | Expose comparison schema 7, fingerprint scheme/reasons and textual-not-semantic guidance; retain existing status filtering and pagination behavior. |
| `tests/test_definition_fingerprints.py` and updated comparison/Web fixtures | Exact-text matrix, legacy/error states, redaction/contradiction behavior, all four producers, two/three-run semantics, safe exports, filter/count reconciliation and publication boundary. |

## Acceptance H01-H09

| ID | Status | Actual evidence |
|---|---|---|
| H01 | PASS | The audit traced the sole shared definition producer through views, stored procedures, functions and triggers, local object reports, combined definition catalogues, pair/timeline comparison, JSON/CSV/static HTML/Web display and Git publication policy. SQL Agent command hashing is separately bounded and unchanged. |
| H02 | PASS | `sql-definition-exact-v1` hashes `SchoolERP MSSQL definition fingerprint\0v1\0` plus the exact captured Python Unicode string encoded strictly as UTF-8. Line endings are preserved. Tests distinguish literal case/whitespace, escaped bracket and double-quoted identifiers, identifier case, comments, CRLF/LF and formatting-only differences; identical input is deterministic. |
| H03 | PASS | Fingerprinting occurs in memory before sanitized rendering is persisted. Fingerprint and rendering are separate contracts. Synthetic password literals never appear in catalogues or JSON/CSV/HTML exports, and programmable-object catalogues/definition hashes remain excluded from the sanitized Git publication allowlist. |
| H04 | PASS | `AVAILABLE`, `AVAILABLE_EMPTY`, `UNAVAILABLE` and `INVALID_CAPTURE` are distinct. Empty captured text has a reliable non-empty fingerprint; unavailable evidence has no digest. Legacy unversioned, malformed digest, unsupported contract and missing/permission/encryption-style evidence are explicitly not comparable. |
| H05 | PASS | Only reliable matching scheme/algorithm/encoding/line-ending/provenance contracts can yield definition `CHANGED` or `UNCHANGED`. Different fingerprints with identical sanitized rendering are `CHANGED` plus `WITHHELD_OR_REDACTED`; equal fingerprints with different renderings are a `CONTRADICTORY_SANITIZED_RENDERING` diagnostic and `NOT_COMPARABLE`, never false unchanged. |
| H06 | PASS | Canonical programmable catalogues and local reports carry scheme, algorithm, encoding, line-ending policy, provenance, availability, status and reason. Comparison schema 7, API rows, JSON, CSV, static HTML and Web UI carry fingerprint evidence and per-pair difference visibility without claiming SQL semantic equivalence. |
| H07 | PASS | Two-run same/different definitions and three-run genuine reversion remain supported only with reliable v1 evidence. An unknown/legacy middle run emits no bogus reversion; unsupported intervals remain `NOT_COMPARABLE`. No definition metrics or numeric deltas are invented. |
| H08 | PASS | Web `CHANGED_ONLY` filtering finds versioned three-run definition changes and reconciles filtered row counts. Exported category/global counts remain internally consistent. Sanitized diffs appear only for reliable changed pairs; redacted differences carry a reason instead of exposing a literal or fabricating an empty diff. |
| H09 | PASS | All four real producer paths were exercised with temporary synthetic rows; the complete offline suite remains green. Registered SQL remains read-only, no definitions were invoked, no live DB was contacted, historical manifests were not rewritten and no private definition was published. |

## Prompt 07 audit boundary

- Fingerprint equality proves equality only of the exact captured representation under the recorded scheme. It does not prove SQL semantic, behavioral, collation or business equivalence.
- Formatting-only changes intentionally produce a textual change. This conservative choice avoids corrupting quoted identifiers, literals, comments or whitespace-sensitive content.
- The persisted `definition_sha256` field name is retained for catalogue compatibility, but reliability now requires the complete versioned fingerprint contract. Legacy digest values cannot be upgraded from sanitized text.
- Sanitized definitions remain the only rendered SQL channel under the existing private local evidence contract. A digest difference can be reported without a visible diff when redaction removes the changed content.
- SQL Agent `command_sha256` remains its existing separately produced SQL-side command hash. It was audited but not silently migrated into the programmable-definition contract.
- Prompt 08 owns legacy snapshot contract documentation, and Prompt 10 owns broader user documentation/version work, as required by the pack.

## Prompt 08 integration finding and correction

| Finding | Baseline audit | Correction | Permanent evidence | Status |
|---|---|---|---|---|
| Offline regeneration used obsolete programmable-object catalogue paths | `report_regeneration.py` looked only for `10_Views/VIEW_CATALOGUE.csv` and `11_Programmable_Objects/*`, so current v3.1.3 view/procedure/function/trigger catalogues could appear `NOT AVAILABLE` in a regenerated presentation despite being present. | Current canonical paths are selected first; recognized historical paths remain explicit read-only `LEGACY_FALLBACK` inputs with a reason. Neither source layout is moved, renamed, rewritten or silently upgraded. | Current-path and legacy-path regeneration tests, CLI/Web regeneration suite, I08-FX-02, focused integration gate and full suite. | PASS |

No new dependency, endpoint, SQL query or framework change was required. No other material product risk was found in the Prompt 03-07 integration flow.

## Prompt 08 cross-domain map

| Boundary | Public entry or producer | Contract/control | Downstream consumer and outcome |
|---|---|---|---|
| Launch | `main.py`, package `__main__`, `mssql-documenter`, `run_dashboard.bat`, `run_metadata.bat` | Explicit CLI command and configured `.env`; no import-time discovery | Web startup, dry-run, connection check, staged/full discovery or explicitly selected offline regeneration. Help/default dispatch creates no evidence root. |
| Web | `create_app`, localhost request guard, JobManager/API, selected run browser | Loopback host, CSRF/same-origin, action allowlist, configured output/publication roots and contained file references | Explicit live job, offline regeneration, comparison or Git export. Test client uses no socket; selected-file traversal is rejected. |
| Live SQL | CLI/Web discovery -> `connect` -> `ReadOnlyCursor` -> registered stages | Configured exact database allowlist, SELECT-only validation, rollback/close lifecycle, sanitized cleanup errors | Metadata/programming/profile/sample/relationship/lineage evidence. Prompt 08 hard-blocks driver/socket access and does not execute this path. |
| Read safety | Profile/sample/relationship producers | Complete local dependency graph plus exact `DataReadProofContext`; missing proof fails closed | Eligible local-only bounded read, or explicit skip/reason propagated to profile/sample evidence. |
| Persistence/finalization | Runtime writers, ReportingStagesMixin, lifecycle, manifest and checksum writer | Canonical local run, stable schemas, availability v2, safe source identity, exact definition fingerprint, source inventory | Loader, browser, report, comparison and explicit publication inputs. Partial/cancelled/warning coverage stays visible. |
| Offline comparison | `load_run` -> availability/source/definition validation -> comparison engine | Conservative legacy reader; exact identities; pair intent; field compatibility; exact definition scheme | JSON/API rows, filters, pagination, JSON/CSV/static HTML and Web rendering with reconciled counts and no unsupported deltas/timeline. |
| Offline regeneration | CLI/Web selected manifested run -> `regenerate_reports` | Contained canonical source, before/after inventory, current-first plus reason-coded legacy catalogue paths | New versioned presentation directory only; canonical source unchanged; no DB and no publication-safe claim. |
| Publication | Explicit CLI/Web `create_git_export` | Complete lifecycle, exact manifest/checksums, typed admission v3, masking policies, staging verification and atomic destination | Sanitized allowlisted derivative or fail with no final target. Local reports, comparisons, definitions and regenerations are not implicitly published. |
| Independent verification | `audit_run_evidence` | Reparse/path, secret, schema, typed value, sample/profile, manifest, checksum, policy and counter reconciliation | PASS only for the actual staged bytes; malformed/tampered sources and derivatives fail closed. |

## Prompt 08 schema compatibility matrix

| Domain | Old/missing/invalid evidence | Current contract | Allowed use | Withheld claim and surface behavior |
|---|---|---|---|---|
| Read safety | No proof context, incomplete catalogues or legacy eligibility text | Complete dependency/catalogue proof plus exact read surface | Metadata remains useful; an independently proved local read may proceed | Data read is skipped as `SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY`; no missing proof defaults to safe. CLI/Web/report retain the reason. |
| Run lifecycle | Missing/non-v1 lifecycle -> `UNKNOWN_LEGACY`; partial/cancelled remains partial/cancelled | `run-lifecycle-v1` with intended operation, terminal state and coverage | Conservative inspection, browser and offline comparison/regeneration of manifested evidence | Publication requires a complete v1 lifecycle; legacy/partial/cancelled source is rejected, never upgraded from status text. |
| Source manifest/checksums | Missing, incomplete, duplicate, malformed, stale or mismatched inventory | Exact contained source file inventory and SHA-256 coverage | Read-only local inspection may explain the defect | Git export rejects before a final destination. Missing integrity proof is never treated as valid and canonical bytes are not repaired. |
| Publication policy | Missing/older/unverified derivative policy is not final publication proof | Publication contract `3` with independent staged-byte verification | Canonical local utility is preserved | Only positively contracted fields enter the derivative; omitted artifacts/fields receive reasons. Existing output is not silently relabeled safe. |
| Typed profile values | Legacy lexical extrema, missing native provenance or malformed/type-conflicting proof | `typed-profile-v1` plus `native-sql-v1` semantics and type-specific serialization | Safe structural/aggregate fields and independently admitted exact values | Unproved values are masked/withheld or source admission fails. Aggregate-only omits labels; masked-only transforms every nonempty payload cell. |
| Availability/field evidence | Missing/v1/unknown/contradictory contract -> conservative `UNKNOWN_LEGACY` or failed field | `comparison-evidence-availability-v2` with identity/row/field evidence | Positively observed compatible fields may compare | Absence, unavailable fields, metrics and deltas are withheld; no historical file is backfilled or rewritten. |
| Source identity/pair intent | Missing, malformed or conflicting identity -> `UNKNOWN` / `UNCERTAIN_SOURCE` | `comparison-source-identity-v1` and `comparison-pair-context-v1` | Direct observed structural evidence can remain useful | No inferred chronology, coverage, same server, migration or school order from names/SID/display labels. |
| Definition fingerprints | Legacy normalized hash, missing/invalid scheme, unavailable definition or contradiction | `sql-definition-exact-v1`, exact UTF-8 captured text with preserved line endings | Reliable equal-version textual equality/difference only | Legacy/invalid pairs are `NOT_COMPARABLE`; no rehash from sanitized text, false unchanged or unsupported reversion. Redacted difference may be withheld visibly. |
| Comparison output | Earlier generated comparison remains an immutable historical derivative | Comparison schema `7` with source and definition contract metadata | Explicitly regenerate from source snapshots when current semantics are required | Old comparison files are not edited in place or interpreted as current proof. JSON/CSV/HTML/Web report their own schema and reasons. |
| Regeneration catalogue paths | Recognized historical programmable paths | Current `08_Views`, `09_Stored_Procedures`, `10_Functions`, `11_Triggers` paths | Current preferred; legacy path may be read as `LEGACY_FALLBACK` | Missing current and legacy paths are `NOT_AVAILABLE`; fallback path/reason is rendered, and source paths are never moved. |
| Selected file paths | Absolute, traversal, outside-root, reparse or malformed references rejected | Contained output/Git-export reference under configured roots | Safe raw/preview/download of selected evidence | No old or new schema bypasses containment; unsafe request receives controlled rejection and no external path is touched. |

## Prompt 08 integrated fixtures and source preservation

| Fixture ID | Executed flow | Key result | Source digest evidence |
|---|---|---|---|
| I08-FX-01 | Incomplete dependency proof plus legacy availability/source/definition contracts | User-data read denied; availability/source/definition legacy evidence remains unknown/not comparable and is not upgraded. | In-memory synthetic contract; no canonical source created. |
| I08-FX-02 | Actual writers -> current persisted catalogues/availability/source/definition contracts -> loader -> cross-source comparison -> Web filters/pagination -> JSON/CSV/HTML export -> selected file browser -> offline regeneration, with driver and sockets hard-blocked | Column type and exact definition are `CHANGED`; incomplete profile is `NOT_COMPARABLE` with no invented delta; counts reconcile; current procedure path appears in regeneration; no synthetic private literal survives. | SchoolA: 9-file aggregate `fcce7bacab898a02501644fe3a2cc822a14e2a7fab87c95a23a85740e8767f1c` before and after. SchoolB: 10-file aggregate `6e7e8fed5e1696699b25b1dda50be827c833bcb73d979c287eb0ea5fa8f52bc3` before and after. |
| I08-FX-03 | Complete typed source -> accepted projection; malformed typed canary -> masked safe projection; post-manifest mutation -> rejected publication; aggregate-only and masked-only policies -> independent verifier | Exact native zero/negative values preserved; malformed canary absent; stale checksum creates no publication target; aggregate labels omitted; every nonempty sample cell transformed; verifier PASS only for safe derivatives. | Per-fixture before/after file-SHA maps are asserted equal for accepted, malformed and aggregate sources; publication destinations are separate and rejected source creates none. |
| I08-FX-04 | Current and historical report catalogue layouts -> contained offline regeneration | Current path selected as `CURRENT`; historical procedure path selected as `LEGACY_FALLBACK` with an explicit no-upgrade reason. | Full source file-SHA maps asserted unchanged for both layouts. |

## Prompt 08 actual paths reviewed

`main.py`; `pyproject.toml`; `run_dashboard.bat`; `run_metadata.bat`; package `__main__.py` and `cli.py`; `web/app.py`, `web/api.py`, `web/compare_api.py`, `web/job_manager.py`, `web/security.py`, routes, browser and JavaScript callers; `connection.py`, `safety.py`, `inventory.py`, `fullrun.py`; profiling read-safety/sampler/stages, relationship and lineage stages; reporting finalizer and lifecycle; comparison availability/loaders/source identity/diff/engine/exporters; `report_regeneration.py`; `publication_contract.py`, `git_export.py`, `evidence_safety.py`; all directly affected Prompt 03-07 and containment/CLI/Web regression modules.

## Acceptance I01-I09

| ID | Status | Actual evidence |
|---|---|---|
| I01 | PASS | Top-level launcher, package CLI, Windows launchers, Web jobs/API, selected-run browser, staged/full producer paths, finalizer, regeneration, comparison and Git export were traced. Existing live paths still converge on configured allowlists and `ReadOnlyCursor`; no alternate SQL, shell or HTTP execution endpoint was added. |
| I02 | PASS | I08-FX-01 through FX-04 use temporary synthetic evidence and actual writers/loaders/exporters. FX-02 hard-blocks `pyodbc`, `connection.connect` and socket connect while driving the Flask test client; no blocked call occurs and no hidden default output root is created. |
| I03 | PASS | The schema compatibility matrix covers read proof, lifecycle/integrity, publication/typed values, availability/identity/fields, definitions, comparison output, regeneration paths and selected files. Old/missing/unknown behavior is conservative and reason-coded; no silent upgrade or source rewrite occurs. |
| I04 | PASS | Prompt 04 publication safeguards and protected A-03/A-05-A-08 behavior remain green: masked-only transforms every nonempty cell, aggregate-only omits labels, native exact extrema and bounded serializers remain enforced, mode thresholds/flags/read proof remain fail closed, and rollback/close/sanitized cleanup regressions pass. |
| I05 | PASS | Same-source, cross-source, one-side observed, mixed three-run, partial metric and exact-definition statuses reconcile across row/field/event summaries, filters, pagination and exports. FX-02 proves changed structure/definition with unavailable profile metrics and no false delta or timeline. |
| I06 | PASS | Canonical/private evidence and publication derivatives remain separate. Source/staged manifests/checksums, malformed typed proof, copy/audit failure and atomic destination behavior pass. No actual private evidence was read; omitted local reports/definitions/comparisons/regenerations have explicit policy reasons. |
| I07 | PASS | Current and legacy selected paths remain contained; absolute/traversal/reparse/outside-root cases are rejected. Database allowlist, operation/partial/cancelled coverage, independent rollback/close and sanitized cleanup-error suites remain green. |
| I08 | PASS | The one integration defect—obsolete regeneration catalogue paths—was corrected with current-first and explicit legacy fallback handling. No new dependency, framework rewrite, network action or broader feature was introduced. |
| I09 | PASS | Focused integration gate and complete offline suite pass; cross-domain map, matrix, fixture IDs, before/after digests, paths, finding and correction are recorded. No Prompt 09 work, DB connection or Git mutation occurred. |

## Prompt 09 targeted regression and traceability

No new product defect was found. Prompt 09 added the tracked sanitized ledger `V3_1_3_TEST_TRACEABILITY.md` and an executable traceability contract in `tests/test_v3_1_3_traceability.py`. An initial harness-only wording/self-match issue in that new self-check was corrected by using AST-based executable skip/xfail detection; it did not affect product code or weaken any test.

| Evidence area | Coverage | Actual result |
|---|---|---|
| Red-to-green provenance | B-01 through B-05, each tied to its production decision boundary and candidate oracle | Five baseline reds retained; all targeted candidate runners PASS. |
| Acceptance trace | Every `ACCEPTANCE_MATRIX.json` ID owned by Prompts 01-09 | Exact 89-ID set, each exactly once; referenced test nodes and source symbols exist. |
| Synthetic regression catalogue | SR-01..08, PR-01..09, ER-01..05, CR-01..08 and HR-01..05 | Exact 35-scenario set, each exactly once and mapped to executable production-path evidence. |
| Negative and recovery boundaries | Driver call prevention, publication target atomicity, unsafe-value absence, source/destination preservation and tamper rejection | Explicitly named and exercised; no expected denial is counted without its boundary oracle. |
| Historical/protected scope | A-01/A-02 reconciled; A-03 and A-05-A-08 protected; final live/Windows/freeze gates not promoted | No unresolved synthetic P0/P1/P2 finding and no premature final claim. |
| Integrity and test policy | Prompt-pack SHA-256 catalogue plus new remediation tests | Pack checksums match; AST scan finds no executable new skip/xfail marker. |

The five red reproductions remain the isolated, non-mutating results already recorded: B-01 allowed an unproved remote dependency chain; B-02 allowed a malformed typed canary through export and audit; B-04 classified structured object error evidence as complete; B-03 suppressed directly observed compatible cross-source fields; and B-05 gave distinct captured SQL the same normalized digest and an inconsistent unchanged result. Their corrected production boundaries are exercised by the S/P/E/C/H runners in the traceability ledger. No red was recreated by destructive checkout.

## Acceptance T01-T08

| ID | Status | Actual evidence |
|---|---|---|
| T01 | PASS | The machine-delimited acceptance ledger contains the exact 89 IDs owned by Prompts 01-09 once each; every backticked test node and source symbol is resolved by the self-check. |
| T02 | PASS | B-01 through B-05 each retain sanitized baseline-red provenance, candidate oracle, owning production boundary and green runner reference. |
| T03 | PASS | Negative regressions require the actual boundary plus zero affected driver calls, no final target, no unsafe value or unchanged source/destination state as applicable. |
| T04 | PASS | Positive oracles cover complete local reads, admitted typed values, partial-field preservation, observed cross-source comparisons and exact fingerprint changes. |
| T05 | PASS | All 35 scenarios in the synthetic catalogue are present exactly once and mapped to actual test evidence. |
| T06 | PASS | No new executable skip/xfail marker exists in remediation tests; immutable prompt-pack checksums recompute exactly. Existing platform skips remain disclosed. |
| T07 | PASS | Individual runner counts, the traceability self-check and the consolidated Prompt 09 gate are recorded from actual executions. |
| T08 | PASS | Historical and protected findings are linked without promoting later live/Windows/final gates; no unresolved synthetic P0/P1/P2 issue remains. |

## Prompt 10 version, documentation and compatibility record

Prompt 10 changed version and presentation/documentation surfaces only. It made no SQL,
connection, read-safety, publication-admission, comparison-semantic, schema-contract,
workflow, dependency or runtime-output behavior change. The only executable additions
are side-effect-free `--version` labels and the Web template version value.

| Surface | Current result |
|---|---|
| Product/package identity | v3.1.3 / `0.3.3` in `pyproject.toml`, package runtime, installed local metadata, package CLI, `main.py` launcher and Web footer/help. |
| Historical status | The v3.1.2 113-PASS/freeze statement remains explicitly historical; historical packs, reports, manifests and checksums are unchanged and no historical exposure is asserted. |
| Read and permission guidance | Exact configured identity, least privilege, `ApplicationIntent=ReadOnly` limitation, complete root/projection/dependency proof and fail-closed denial before data-driver calls are documented. |
| Publication guidance | Contract `3`, `typed-profile-v1`, exact source manifest/checksum admission, independent staged-byte verification, local/publication separation, residual disclosure and mandatory human review are documented. |
| Comparison/compatibility | Availability v2, source identity/pair intent, observed-field/one-side presence semantics, exact definition fingerprint limitation, cross-school versus chronology and conservative v3.1.2 reading without in-place migration are documented. |
| Operator sequence | Offline candidate/CI, separately authorized DB1 metadata then logic then safe-profile, DB2 only after DB1 review, offline comparison, explicit private export/regeneration and final exact-SHA CI/freeze are documented. Full-readonly live is excluded from this remediation flow. |
| Current authority | `Prompts/README.md` marks only the v3.1.3 pack active and sequential; v3.1.2 and earlier packs remain historical. The checksum-protected v3.1.3 pack itself was not edited. |

The first local editable-install refresh used normal PEP 517 build isolation and was
blocked before download because the offline environment could not obtain a build
dependency. A no-build-isolation retry then disclosed that `wheel` is absent. No
dependency was installed. The stale local 0.3.2 editable metadata was removed and the
same local project was registered as 0.3.3 through the already-installed setuptools
editable/develop path with `--no-deps`; runtime and installed metadata then agreed.

## Acceptance M01-M07

| ID | Status | Actual evidence |
|---|---|---|
| M01 | PASS | Runtime, `pyproject.toml`, local installed metadata, both CLI version commands and Web label report `0.3.3`; distribution/package names are unchanged and no tag/package publication occurred. |
| M02 | PASS | This sanitized ledger identifies the audited SHA, candidate state, five closures, executed counts, historical supersession and outstanding Prompts 11-17 without a release/freeze claim. |
| M03 | PASS | README, operator guide, safety model, runtime contract and Web help document computed read proof, typed admission, manifest/checksum verification, canonical/private versus publication boundaries and mandatory human review. |
| M04 | PASS | Documentation distinguishes durable source identity, principal/visibility, coverage, observed compatible fields, unproved absence, cross-school structural use, history, partial/unknown availability and exact-text definition fingerprints. |
| M05 | PASS | Conservative legacy reading, no in-place migration, actual CLI syntax, exact target/least-privilege preflight, staged authorization sequence, full-readonly exclusion and private explicit export/regeneration are documented. |
| M06 | PASS | v3.1.2 and v3.1.3 prompt-pack status is clean; the Prompt 09 checksum self-check remains green and `Prompts/README.md` alone records current authority. |
| M07 | PASS | Focused version/help/docs/config/Web/integration/traceability gate passed 46 tests and 29 subtests; scope review found only authorized version/label/docs/test changes and no hidden semantic fix. |

## Prompt 11 full offline and independent security re-audit

Prompt 11 used a temporary isolated candidate alias `P11-ISO` built from Git-tracked
files plus the eight untracked candidate files, excluding ignored/private material and
the unrelated `.vscode/` directory. The usable copy contained 287 files and no `.git`,
`.env`, `output/` or `git_export/` root. An initial PowerShell array-shaping error
created an unusable empty temporary attempt; no test or candidate claim came from it.
The corrected copy was verified before execution. Prompt 11 changed no product,
contract, configuration, workflow or test file; this report is the only Prompt 11
working-tree update.

### Fresh offline gate

| Gate | Actual result |
|---|---|
| Platform and version | Windows 10 `10.0.19045`, CPython 3.11.9; runtime and installed package both `0.3.3`. |
| Compile/import/application | `compileall` PASS; imports PASS; Flask app constructed with 22 routes; configured temporary output/export roots remained absent. |
| Dependency sanity | `pip check`: no broken requirements. No package installation or network operation occurred in Prompt 11. |
| Help/dry-run | Package and launcher help PASS; documented dry-run validated 37 registered queries, reported `connection_attempted=False`, and created no roots. |
| Fixed self-test | PASS: 330 passed, 2 skipped, 393 subtests in 35.84s; reported no connection and no output/export creation. |
| Independent complete runner | PASS: 330 passed, 2 skipped, 393 subtests in 36.43s using `pytest -q -p no:cacheprovider -m "not live" tests`. |
| Self-test argument boundary | Arbitrary argument and `-m live` injection each rejected by argparse with exit 2; no pytest override or live selection occurred. |
| Post-run isolation | `.env`, `output/` and `git_export/` remained absent. Compilation cache existed only inside the temporary copy. |

The two skips are `tests/test_file_browser.py` symlink-creation cases at lines 64 and
130 because this Windows identity cannot create symlinks. They are not counted as PASS.
The deterministic reparse checks and applicable real junction/containment tests passed;
Prompt 12 must disclose and verify the exact CI platform result.

### Independent security analysis

| Area | Mechanical scan and manual semantic result |
|---|---|
| SQL/read boundary | The corpus exposes five direct driver execution sites through `ReadOnlyCursor`; registered/dynamic SQL is validated again at the final cursor boundary. The 37-query dry-run passed. No `executemany`, arbitrary/discovered SQL invocation, write/admin/transaction, `SELECT INTO`, external pass-through or cross-database read path was found. Quoted dynamic identifiers remain bounded to proved catalogue identities. B-01 missing/ambiguous root, transitive remote/opaque leaf, RLS, incomplete catalogue, cycle/budget and all-caller zero-call denials passed alongside complete-local and safe-projection positives. |
| Target/connection/lifecycle | Exact configured database selection is required before reservation/connection; databases run sequentially. One guarded connection uses timeout, `autocommit=False`, rollback then close exactly once with primary-error preservation and sanitized cleanup diagnostics. Mode ceilings, cancellation and lazy roots remained green. Offline execution had no ODBC call. |
| Publication/admission | Contract `3` / `typed-profile-v1` admits 12 explicit CSV paths plus six generated control/publication paths; local reports, definitions, errors, comparisons and regenerations are excluded. Malformed numeric/date, range/precision, provenance/type/classification conflicts, formula/CSV ambiguity, manifest/checksum/path tamper, source mutation, copy/audit failure and policy-counter tamper were challenged. Positive typed values and four policy pairs passed. The verifier independently reparsed staged bytes; source/existing destination preservation and no-final-target failure behavior passed. |
| Path/Web | Containment, traversal, absolute/outside-root, reparse/junction, durable publication, preview/raw/download and safe renderer tests passed subject to the two disclosed symlink skips. Web remains loopback-only with Host/origin/CSRF controls, allowlisted actions, one job, sanitized logs/configuration and no arbitrary SQL/shell/Python/file endpoint or new listener. |
| Comparison/evidence | Cross-source observed positive/negative, positive absence proof, unknown absence, permission/identity change, same-source chronology, mixed-source three-run, partial-field, empty/missing/legacy, definition exact-text/version mismatch, filters, counts and JSON/CSV/HTML outcomes passed. Source hashes remained unchanged and no legacy input was upgraded. No causal, migration or business-equivalence claim is supported. |
| Corpus/privacy | Candidate-path scan found zero tracked runtime/database/archive/log files, zero high-risk token/private-key signatures, zero staged paths and no tracked real `.env`; `.env.example` is tracked and `.env`, `output/`, `git_export/` are ignored. Sixteen credential-assignment heuristic paths (14 tracked plus two untracked synthetic tests) were limited to configuration/redaction implementation and synthetic tests; values were not emitted. Heuristic scanning is not proof that every possible secret is absent. |
| Historical integrity | v3.1.3 pack working bytes matched all 30 checksum records. v3.1.2 Git blobs matched all 24 checksum records; the Windows checkout has CRLF conversion, so raw working-byte hashes differ while Git status is clean. Historical report/trace SHA-256 values were recorded without modification. No prompt-pack or historical report path is modified/staged. |

No new P0, P1 or P2 finding was identified. This is a bounded source/test/security
review, not a claim of exhaustive vulnerability detection and not a substitute for
Prompt 12 exact-candidate CI or later separately authorized live/private gates.

### Candidate and baseline inventory

- Current candidate corpus: 279 tracked plus eight untracked candidate files = 287
  files; 2,358,055 bytes; 39,535 lines across 287 text files.
- Audited-reference-to-candidate delta: 87 paths, 8,527 added and 453 deleted text
  lines; zero binary diffs, symlinks or submodules. The delta includes 30 source/entry
  paths, 18 test paths and 38 documentation/prompt paths; classifications overlap and
  `pyproject.toml` is separate.
- Current Prompt 04-10 working candidate excluding this report and `.vscode/`: 46
  files. Documentation/config/entry paths: `main.py`, `OPERATOR_RUN_GUIDE.md`,
  `Prompts/README.md`, `pyproject.toml`, `README.md`, `RUNTIME_OUTPUT_CONTRACT.md`,
  `SAFETY_MODEL.md`, `V3_1_3_TEST_TRACEABILITY.md`.
- Source paths: `src/mssql_database_documenter/__init__.py`, `cli.py`;
  `comparison/availability.py`, `diff.py`, `engine.py`, `exporters.py`, `loaders.py`,
  `normalizers.py`, `source_identity.py`; `evidence_safety.py`, `git_export.py`;
  `lineage/stages.py`, `lineage/static_sql.py`; `profiling/stages.py`;
  `publication_contract.py`, `queries.py`, `report_regeneration.py`;
  `reporting/stages.py`; `web/app.py`, `web/compare_api.py`,
  `web/static/js/compare.js`, `web/templates/base.html`, `compare.html`, `help.html`.
- Test paths: `tests/test_comparison.py`, `test_config.py`,
  `test_cross_domain_integration.py`, `test_cross_source_comparison.py`,
  `test_definition_fingerprints.py`, `test_evidence_safety.py`,
  `test_file_browser.py`, `test_fullrun.py`, `test_git_export_policy.py`,
  `test_metadata_completeness.py`, `test_partial_profile_evidence.py`,
  `test_report_regeneration.py`, `test_v3_1_3_traceability.py`, `test_web_app.py`.

### Acceptance O01-O10

| ID | Status | Actual evidence |
|---|---|---|
| O01 | PASS | Fresh isolated Windows gate passed version/install comparison, compileall, imports/app construction, help, 37-query dry-run, `pip check`, fixed self-test and independent full pytest with actual counts/skips disclosed. |
| O02 | PASS | Registered and dynamic execution inventory, final `ReadOnlyCursor` validation and B-01 adversarial/positive matrix passed; no arbitrary/discovered/write/admin/external/cross-database action was found. |
| O03 | PASS | Exact allowlist, one connection, timeout, rollback/close, mode bounds, cancellation, lazy roots and fixed self-test boundaries passed; isolated execution made no ODBC call or runtime root. |
| O04 | PASS | All 12 CSV and six generated publication representations, typed/source admission, independent verifier and adversarial canary/policy/source-preservation matrix passed using synthetic fixtures only. |
| O05 | PASS | Containment/reparse/junction/atomic/durable publication and Web loopback/origin/CSRF/actions/renderers passed; two unavailable symlink-creation cases are explicitly deferred to Prompt 12 platform disclosure. |
| O06 | PASS | Cross-source, partial, definition, legacy, positive/negative, filter/export/count/source-preservation matrix passed 50 tests and 50 subtests. |
| O07 | PASS | Sanitized path/corpus heuristics found no forbidden runtime/DB/archive or high-risk key/token path; both packs verified at their authoritative byte boundary and historical reports remain unchanged. |
| O08 | PASS | 287-file corpus and 87-path audited-baseline delta were enumerated; changed owners/public entry points/SQL/P1/Web boundaries were reviewed; candidate and influence fingerprints are recorded. |
| O09 | PASS | All 96 prior mandatory Prompt 01-10 IDs remain PASS in their owning ledgers; no failed gate or open P0/P1/P2 was found. Platform skips and Prompt 12 re-entry are explicit. |
| O10 | PASS | Prompt 11 used only an isolated temporary corpus and authorized report update; no source/test/workflow mutation, DB connection, operational network connection, Git mutation or real evidence processing occurred. Candidate evidence is ready to request Prompt 12, not yet a checkpoint/CI claim. |

## Commands and actual results

| Command/evidence | Exit/result |
|---|---|
| Pre-fix temporary actual-export reproduction | `canary_survived=True`, `audit_passed=True`, `violations=0` (red reproduced). |
| `.\.venv\Scripts\python.exe -m pytest tests/test_git_export_policy.py -q -p no:cacheprovider` | Exit 0; 31 passed, 27 subtests. |
| Pre-fix temporary Prompt 05 reproduction | `state=AVAILABLE_COMPLETE`, `absence_supported=True`, `observed_supported=True` despite actual `ERROR_RECORDED` object evidence (red reproduced). |
| `.\.venv\Scripts\python.exe -m pytest tests/test_partial_profile_evidence.py -q -p no:cacheprovider` | Exit 0; 7 passed. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_comparison.py tests/test_fullrun.py tests/test_partial_profile_evidence.py -q -p no:cacheprovider` | Exit 0; 49 passed, 119 subtests. |
| Pre-fix temporary Prompt 06 reproduction | Same logical column with directly observed compatible fields but differing old visibility scope returned `NOT_COMPARABLE` instead of the observed type difference (red reproduced). |
| `.\.venv\Scripts\python.exe -m pytest tests/test_cross_source_comparison.py -q -p no:cacheprovider` | Exit 0; 10 passed. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_cross_source_comparison.py tests/test_comparison.py tests/test_fullrun.py -q -p no:cacheprovider` | Exit 0; 54 passed, 119 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_metadata_completeness.py -q -p no:cacheprovider` | Exit 0; 40 passed, 87 subtests. |
| Pre-fix temporary Prompt 07 reproduction | `same_digest=True`, `status=UNCHANGED`, `diff_present=True` for distinct captured literal/identifier text (red reproduced). |
| `.\.venv\Scripts\python.exe -m pytest tests/test_definition_fingerprints.py -q -p no:cacheprovider` | Exit 0; 8 passed, 4 producer-path subtests. |
| Focused Prompt 07 comparison/full-run/Web/metadata/publication suite | Exit 0; 123 passed, 203 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_report_regeneration.py tests/test_cli_report_semantics.py tests/test_web_app.py -q -p no:cacheprovider` | Exit 0; 27 passed, 14 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_cross_domain_integration.py -q -p no:cacheprovider` | Exit 0; 2 passed. |
| Prompt 08 focused entry-point/read-safety/publication/comparison/Web/connection/containment suite | Exit 0; 158 passed, 130 subtests. |
| I08-FX-02 deterministic source aggregate replay | SchoolA and SchoolB before/after aggregates identical; structure `CHANGED`, definition `CHANGED`, incomplete profile `NOT_COMPARABLE`. |
| `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` | Exit 0; 326 passed, 2 skipped, 380 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_read_safety.py -q -p no:cacheprovider` | Exit 0; 20 passed, 19 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_git_export_policy.py -q -p no:cacheprovider` | Exit 0; 32 passed, 27 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_partial_profile_evidence.py -q -p no:cacheprovider` | Exit 0; 7 passed. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_cross_source_comparison.py -q -p no:cacheprovider` | Exit 0; 10 passed. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_definition_fingerprints.py -q -p no:cacheprovider` | Exit 0; 8 passed, 4 subtests. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_cross_domain_integration.py tests/test_report_regeneration.py -q -p no:cacheprovider` | Exit 0; 5 passed. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_v3_1_3_traceability.py -q -p no:cacheprovider` | Exit 0; 3 passed. |
| Prompt 09 consolidated targeted gate | Exit 0; 85 passed, 50 subtests. |
| Runtime/install metadata comparison | `runtime=0.3.3`, `installed=0.3.3`. |
| `.\.venv\Scripts\python.exe -m mssql_database_documenter --version` | Exit 0; `mssql-documenter 0.3.3`. |
| `.\.venv\Scripts\python.exe main.py --version` | Exit 0; `main.py 0.3.3`. |
| Package `--help` | Exit 0; current command/mode syntax and side-effect-free `--version` shown. |
| Initial local editable metadata refresh | PEP 517 attempt blocked before dependency download; no-build-isolation attempt disclosed absent local `wheel`; no dependency installed. |
| Local no-dependency editable metadata reconciliation | Exit 0; obsolete 0.3.2 metadata removed, local setuptools registration installed 0.3.3. |
| `.\.venv\Scripts\python.exe -m pytest tests/test_config.py tests/test_cli_report_semantics.py tests/test_web_app.py tests/test_cross_domain_integration.py tests/test_v3_1_3_traceability.py -q -p no:cacheprovider` | Exit 0; 46 passed, 29 subtests. |
| Isolated candidate construction | Corrected attempt: exit 0; 287 files; no `.git`, `.env`, output or export root. Initial array-shaped attempt was unusable and supplied no evidence. |
| Python/version/compile/import/app gate in `P11-ISO` | Exit 0; Windows Python 3.11.9, runtime/install 0.3.3, compileall/import PASS, 22 routes, no roots. |
| `.\.venv\Scripts\python.exe -m pip check` | Exit 0; no broken requirements. |
| Package/launcher help plus documented dry-run | Exit 0; both help surfaces PASS; 37 registered queries SAFE; `connection_attempted=False`; no roots. |
| `.\.venv\Scripts\python.exe main.py self-test` | Exit 0; 330 passed, 2 skipped, 393 subtests in 35.84s; no connection/root. |
| `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -m "not live" tests` | Exit 0; 330 passed, 2 skipped, 393 subtests in 36.43s. |
| Self-test arbitrary/live argv probes | Expected exit 2 for both; fixed offline argv could not be overridden. |
| Prompt 11 read/connection/lifecycle focus | Exit 0; 74 passed, 75 subtests. |
| Prompt 11 publication/path/Web focus with `-rs` | Exit 0; 70 passed, 2 disclosed symlink skips, 42 subtests. |
| Prompt 11 comparison/partial/definition focus | Exit 0; 50 passed, 50 subtests. |
| Candidate secret/runtime/artifact scan | Zero forbidden runtime/DB/archive paths; zero high-risk token/key paths; 16 expected implementation/synthetic heuristic paths across all 287 candidate files; zero staged paths. |
| v3.1.2/v3.1.3 pack verification | v3.1.2 authoritative Git blobs 24/24; v3.1.3 working bytes 30/30; zero mismatch. |
| `git diff --check` | Exit 0; no whitespace errors. |

The two skips are pre-existing file-browser tests whose temporary symlink creation is unavailable to this Windows identity. They are disclosed rather than converted to PASS. The exporter reparse behavior required by Prompt 04 has deterministic coverage, and the existing real-junction containment tests passed.

## Candidate fingerprint

Ordered UTF-8 records of `relative-path`, two spaces, and lowercase file SHA-256 were themselves hashed with SHA-256. Combined Prompt 04-10 implementation/configuration/documentation/test aggregate:

`90f5c156694c0ef5693fac57313f90b6fa2aa8b138e654807f15c1f46763a81e`

This fingerprint covers the 46 modified Prompt 04-10 implementation, configuration,
current documentation, traceability and test files listed by the candidate inventory.
It excludes this report to avoid a circular report hash and excludes the unrelated
pre-existing `.vscode/` directory. It supersedes the Prompt 09 source/test-only
fingerprint because Prompt 10 intentionally changes version/configuration/docs/tests.
Any later modification invalidates the fingerprint and affected evidence.

The wider source/workflow/configuration/SQL/test influence corpus contains 118 ordered
files and hashes to:

`aa4280d99d2af47c8e9834f793487a9ae56c5c381024bef7ce7e83cd101ab7ed`

This SHA-256 is over ordered UTF-8 records of relative path, two spaces and each file's
lowercase SHA-256. It includes `.env.example`, the Windows workflow, launchers,
packaging/requirements, `config/`, `sql/`, all candidate `src/` and all candidate
`tests/`, including untracked Prompt 04-09 source/tests. It excludes private/ignored
roots, prompt/report prose and `.vscode/`.

## Protected scope and stop

- No database connection or SQL execution occurred.
- No private runtime evidence was read, copied or published.
- No network search, external upload or dependency installation occurred.
- No Git add, commit, push, merge, reset, stash, cleanup, tag or release occurred.
- Canonical source fixtures were checked for before/after equality; all synthetic roots were temporary.
- Existing architecture, read-only controls, four modes, masking precedence and human-review requirement remain in force.

Prompt 11 stops here. Prompt 12 has not started.

## December 30, 2026 freeze follow-up

**W06 passes on the original pre-DB1 sign-off.** The archived owner exchange
records acceptance of the Prompt 12 checkpoint before the separate bounded
authorization for the initial read-only DB1 identity and metadata checks. The
audit verified both approvals preceded the first recorded DB1 discovery.

The original checkpoint pinned commit
`6f5d08fd46cd6ee88ee32ab87f084df4506ffec7` and tree
`532766be4b7693f58393a77fb611675af2260ab6`. The exact-candidate Windows job
checked out that commit and passed with 332 tests and 393 subtests.
[Original Windows CI job](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51172553772/job/158045954576).

This finding closes the historical W06 approval dependency in F03 and F09.
The formal freeze is qualified by the separately approved reader and historical
label dispositions. The approval record and live evidence are retained in the
private local audit.
