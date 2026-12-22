# Runtime Output and Git Export Contract

No source import, installation, dashboard startup, dry run, or connection check creates
runtime roots. A real discovery action lazily creates
`output/<database>/run_<UTC timestamp>/`; individual stage folders are created only by
their writers. A completed full run covers:

```text
00_Run_Metadata              12_Synonyms_Sequences
01_Executive_Summary         13_Data_Profiling
02_Server_Database           14_Samples
03_Schemas                   15_Lineage
04_Tables                    16_Pipelines
05_Columns                   17_Data_Quality
06_Keys_Relationships        18_Risks_Uncertainties
07_Indexes_Constraints       19_Diagrams
08_Views                     20_Object_Documentation
09_Stored_Procedures         21_HTML_Report
10_Functions                 99_Git_Handoff
11_Triggers
```

Cancelled or failed attempts retain only the folders/evidence truthfully reached plus
`00_Run_Metadata` control files. They are never padded with placeholder folders.

Live run configuration records both the immutable configured database allowlist and the
exact selected target for that run. Target validation occurs before connection or run
directory reservation. The allowlist is never expanded through CLI/Web selection and
is not obtained by enumerating SQL Server databases.

Git export is a separate explicit action and creates
`git_export/MSSQL/<database>/run_<run id>/`. Before creating the destination, the
service requires a manifested run inside the configured output root and rejects:

- `.env`, credential files, configured secret values, or unredacted secret assignments;
- raw/unmasked sensitive evidence;
- symlinks, caches, temp directories, internal logs, or unsupported/binary files;
- any source path outside the configured output root or an existing destination.

The Git handoff is a publication derivative, not a copy of every text-like artifact.
Only paths and fields in the positive publication representation contract can be staged.
Local object documentation, HTML, SQL definitions, free-text/default expressions,
errors, comparison exports, and regenerated reports are omitted unless explicitly
contracted. Unsupported binary types are rejected.

Sample evidence is controlled by `GIT_EXPORT_SAMPLE_POLICY`. The default `exclude`
policy omits sample CSVs entirely. `masked_only` transforms every retained nonempty cell
in staging. Credentials and binary cells are redacted; every other nonempty value,
including unknown, reviewed non-sensitive, numeric, date, Boolean, unexpected-column,
and already-masked input, is replaced with an export-scoped `[PUBMASK:…]` token. Empty
and null CSV cells remain empty. The HMAC key is randomly generated per export and never
persisted, so tokens deliberately provide no cross-export linkage guarantee. There is no
raw-sample policy, and pseudonymization is not anonymity.

Final sensitivity is authoritative across `COLUMN_PROFILE.csv`,
`LOW_CARDINALITY_VALUES.csv`, retained samples, and
`SENSITIVITY_CLASSIFICATION.csv`. The `0.3.3` pipeline reconciles a stronger
sample-derived classification into earlier profile evidence and masks affected values
before the final audit. A failed audit leaves that run as local diagnostic evidence
only and makes it ineligible for Git export.

`GIT_EXPORT_POLICY.json` records publication contract `3`, `typed-profile-v1`, native
provenance version, published and omitted source artifacts, transformation counters,
source-tree hashes and the human-review requirement. A typed value is retained only
when column identity, final classification, declared/base type, native semantics,
serializer, status, range/precision and authoritative provenance reconcile. Legacy,
missing, stale, malformed, ambiguous or conflicting proof is masked, withheld or
rejected.

Source admission requires a lifecycle-v1 complete run whose manifest exactly matches
the actual contained files and whose non-circular SHA-256 inventory exactly covers and
validates them. Publication-only summaries are regenerated from contracted structured
evidence. The isolated stage is independently reparsed; policy counters, derivatives,
manifest and checksums must reconcile before atomic finalization. Failure creates no
final target and does not alter canonical source bytes or an existing destination.
This does not claim absolute de-identification: schema/object names, aggregates and
pseudonyms can retain disclosure risk.

## Offline report regeneration

`Regenerate Reports` is not discovery. For one selected, manifested output run it
reads existing canonical artifacts without opening an MSSQL connection, hashes the
source before and after rendering, and writes a new unique folder beneath
`output/report_regenerations/`. It never overwrites the selected run or an earlier
regeneration. Its manifest records the source run, source inventory, offline status,
generated files, and checksums. Regenerated presentation is not canonical discovery
evidence and is not a Git export.

## Evidence interpretation

`COLUMN_PROFILE.csv` extrema use semantics version `native-sql-v1`. SQL Server performs
native ordering for supported numeric, temporal and text types; Python serializes only
the aggregate result without routing exact decimals or integers through float. Text
ordering therefore follows database collation; its post-aggregate representation is
bounded to 4000 UTF-16 units with source-length and truncation evidence. Unsupported or unprofiled types carry
blank extrema plus independent status/reason fields. Historical rows without this
semantics version are excluded from extrema-value comparison.

The manifest and `run_summary.json` record tool version, status, effective mode policy,
stage coverage, warnings, and errors. Metadata coverage includes feature-state
artifacts that distinguish `PRESENT`, `ABSENT`, `INACCESSIBLE`, and `UNSUPPORTED`.
Static programmable-object and SQL Agent lineage artifacts describe discovered text
and references only; discovered definitions and job commands are never executed.
Checksums show whether files changed after generation, but do not replace operator
review or make historical evidence safe.

`EVIDENCE_AVAILABILITY.json` uses `comparison-evidence-availability-v2` for new runs.
Each category records identity coverage, row state and per-field availability,
definition, unit, population, mode, threshold/count semantics, reason and provenance
independently of file existence. Zero and false remain observed values. Placeholder,
partial, failed, skipped, inaccessible, malformed, masked, bounded or unknown-legacy
evidence cannot silently prove absence or a comparable metric.

Comparison schema 7 carries availability evidence, `comparison-source-identity-v1`,
pair contexts and `sql-definition-exact-v1`. Durable sanitized source identity is
separate from principal/visibility and coverage capabilities. Matching source identity
plus increasing timestamps may support history; different sources support structural
comparison only. Directly observed compatible fields remain useful, but a one-side
observation does not prove absence without positive compatible coverage. No cross-source
chronology, migration causality or business equivalence is inferred. Definition digest
equality proves equality only of the exact captured UTF-8 representation under the same
scheme, not SQL semantics.

Legacy v3.1.2/missing/unknown contracts remain read-only inputs and are interpreted
conservatively. Historical runs, manifests, checksums, hashes and comparison derivatives
are never upgraded, backfilled or rewritten in place. Generate new v3.1.3 evidence when
current contracts are required.
## Run lifecycle v1

Every newly finalized discovery and direct inventory run records the additive `run-lifecycle-v1` contract in `00_Run_Metadata/RUN_LIFECYCLE.json`, `run_summary.json`, and `manifest.json`.

The contract separates three questions:

- `operation_status`: whether the requested operation succeeded (`SUCCESS`, `SUCCESS_WITH_WARNINGS`, `FAILED`, `CANCELLED`, `RUNNING`, or `UNKNOWN`).
- `discovery_completeness`: whether the complete expected plan is accounted (`COMPLETE`, `PARTIAL`, `NONE`, or `UNKNOWN`).
- `terminal_state`: the combined truthful lifecycle state.

| Terminal state | Meaning | Legacy `status` compatibility value |
|---|---|---|
| `INITIALIZING` | A run root is reserved and initial evidence is being written. | `INITIALIZING` |
| `RUNNING` | The requested operation is still executing. | `RUNNING` |
| `COMPLETE` | Every unique expected stage has its policy-consistent terminal status and no warnings were recorded. | `COMPLETED` |
| `COMPLETE_WITH_WARNINGS` | The complete plan is accounted, but limitations require review. | `COMPLETED_WITH_WARNINGS` |
| `INTENTIONAL_PARTIAL` | Every stage requested by a staged command succeeded, but the full discovery plan was intentionally not requested. | `PARTIAL` |
| `PARTIAL_FAILURE` | Some evidence was accounted before a stage, integrity, or finalization failure. | `FAILED` |
| `FAILED` | The operation failed before any expected stage was accounted. | `FAILED` |
| `CANCELLED` | Operator cancellation was honored; retained coverage may be partial or none. | `CANCELLED` |
| `UNKNOWN_LEGACY` | Historical evidence has no lifecycle-v1 plan proof. It is not upgraded from an old green label. | `UNKNOWN_LEGACY` |

Full discovery has an exact 20-stage expected plan. Direct inventory is a separate complete operation with an exact two-stage `connection` and `metadata` plan. A stage is accounted only once. Duplicate, missing, unexpected, failed, or policy-inconsistent `SKIPPED_BY_MODE` rows cannot satisfy completion. The evidence records expected, requested, observed-unique, accounted, missing, duplicate, unexpected, invalid, and failed stage IDs plus exact denominators, timestamps, stop reason, error count, and warning count.

CLI exit code zero means the requested operation succeeded; it does not imply full discovery coverage. Staged CLI output therefore reports successful operation status with `PARTIAL` discovery completeness. Web job status describes the controlling background job and is separate from each manifested run lifecycle.

Partial, failed, cancelled, and unknown-legacy runs remain visible for audit and category-level comparison. Their absent categories are not treated as proven empty. Sanitized Git export requires lifecycle-v1 `COMPLETE` or `COMPLETE_WITH_WARNINGS` source evidence and remains an explicit operator action with an independent policy audit.

## Connection cleanup failures

Connection acquisition itself has no cleanup when the driver returns no connection. Once acquired, the connection is protected before timeout assignment. Every exit attempts rollback followed by exactly one close attempt; rollback failure does not skip close, no commit is issued, and cleanup never opens a second connection.

An existing setup, query, cancellation, or interrupt exception remains primary. Sanitized cleanup diagnostics are attached without replacing it. If the body otherwise succeeds, rollback or close failure becomes an explicit operation failure. Full discovery records `CONNECTION_CLEANUP_FAILURE` and `PARTIAL_FAILURE` where evidence already exists; cancellation remains `CANCELLED` with its cleanup limitation recorded. Direct inventory repairs its control evidence as failed/partial where possible. Test Connection and Web jobs fail without creating a discovery output root.
