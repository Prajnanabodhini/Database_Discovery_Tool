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

### Comparison evidence and numeric deltas

Each applicable catalogue is parsed before identities are indexed. An invalid
identity, duplicate identity, unreadable CSV or conflict with the producing stage
or error evidence rejects the category for that run. A rejected record contributes
no value, fingerprint, delta or proof of absence. An independently supported field
in an admitted partial record can still be compared. Exact and estimated row counts
have distinct comparison semantics. Derived type totals require complete column
coverage.

Comparison carries exact values through decimal arithmetic. Numeric JSON and CSV
fields use the exact-decimal-and-json-safe-number-v1 representation. Small whole
numbers and round-trip decimals remain JSON numbers. Larger integers and decimals
that would lose digits in a Web client are decimal strings. Percentages are rounded
to 34 significant digits. A zero baseline has no percentage delta. Missing or
incompatible observations carry null deltas. Definitions require a supported exact
fingerprint and coherent capture status, and their comparison covers captured
text. The raw capture and sanitized rendering can have different visibility.

### Source-local catalogue absence

The manifest's `catalogue_query_evidence` uses `registered-catalogue-coverage-v1`.
It records the registered query digest, row count, and digest of its exact
source-local identity inventory. The availability document preserves its
existing row and field format and adds a reason-coded `absence_evidence` entry
per category. The reader reconciles completed lifecycle and stage records,
the verified manifest and checksums, sanitized connection capability observations,
the current query declaration, the persisted per-category proof, and actual
catalogue rows. A zero-row query can prove an empty source-local category when
all those conditions hold.

The positive catalogue proof covers schemas, tables, columns, declared primary and
foreign keys, views, procedures, functions, synonyms, and sequences. Type totals use
the column catalogue proof. Server-level, optional feature, inferred, SQL Agent,
and data-scan categories retain their available observations. The positive visibility
observation is the already connected database-owner context with observed database
permissions. Limited, unknown, contradictory, or legacy evidence cannot supply
proof of absence. The proof concerns the captured query population. Independently
recorded queries can reflect different points in an evolving schema.

Across distinct sources the proof applies only to the missing side and an exact
logical identity. History also requires compatible qualified coverage and
non-overlapping UTC capture windows. Three-run chronology cannot be inferred
across different sources or gaps in a category's coverage.


### Run reader compatibility

Readers use artifact provenance, lifecycle and category evidence when opening
a run. The tool or package version alone does not establish complete coverage.
Early source validation rejects ambiguous JSON keys, invalid control objects and
CSV representations outside the supported publication contract.

| Input | Supported use | Authority |
|---|---|---|
| v3.1.2 or v3.1.3 local run with legacy control evidence | Guarded browsing, compatible observed structure and offline regeneration from canonical output | Absence and exact values require their own supported proof |
| Current local run with current verified evidence | Guarded browsing, category-qualified comparison and offline regeneration | A verified, complete run may enter the independent publication gate |
| Historical sanitized export | Guarded reading and compatible observations with supported encoding | Retains its derivative provenance and stays outside canonical regeneration and republication |
| Intentional stage stop, partial or failed run | Guarded reading and presentation of retained evidence | Coverage follows the recorded stage boundaries, and publication requires a complete source |
| Unsupported availability contract | Conservative uncertainty for the affected categories | No promotion of older fields or unsupported absence |
| Wrong CSV contract, malformed control JSON or failed checksums | Reject the affected source or artifact | Rejection preserves the source bytes |

Readers leave existing files in place. The CLI and Web job lifecycle responses
carry the run kind and intended operation alongside completion. A completed
metadata inventory describes its own two-stage plan.

### Comparison resource rejection

Comparison admission counts each frozen source file once, including manifests
and auxiliary artifacts. It checks CSV width, decoded field size and record
counts before constructing catalogue rows. The JSON decoder has byte, structure
and nesting limits. Compared Markdown is subject to the input field limit. Result
rows and generated text differences also have independent expansion limits.

The isolated worker uses a versioned private JSON handoff. The dashboard
validates the byte size, schema, run labels, category row shapes and counts
before caching or exporting the result. Passing a resource check conveys no
additional evidence authority. A rejected operation returns an error code and
publishes no incomplete comparison. The existing comparison JSON schema and
spreadsheet-safe CSV representation still apply to completed exports.

Comparison releases the worker workspace before returning a result or starting
export. After the worker stops, workspace removal retries Windows sharing
violations with five waits of 100 ms at most. Other file errors fail without
retry. Exhausted cleanup reports `WORKSPACE_CLEANUP_FAILED`. An earlier error
retains its original reason code, with a separate `cleanup_code` in its Web error
response. Persistent cleanup failure prevents export publication and caching.
The temporary workspace can remain locally protected when removal fails.

The ordinary export stages JSON, CSV and HTML, copies them into a private
destination staging directory, and removes the first workspace before the
final directory rename. A cleanup failure at that point prevents publication.
The tool checks the deadline and operator authorization immediately before
the rename. Once the directory is committed, the dashboard returns its export
references while the session remains active, even if the deadline has since
passed. A revoked session receives no comparison result or paths. A committed
export stays local if the session ends after publication.

Legacy fixed-name exports prepare every replacement and its rollback backup
before checking the deadline and replacing files. The earlier files are
restored on a caught replacement error. After all replacements succeed, a
failure to remove the private backup workspace is logged separately and the
completed paths are returned. Use the ordinary directory layout for a single
atomic publication of all three files.

### CSV evidence and spreadsheet presentation

Run and inventory CSVs under the output root are private machine evidence. They retain
logical values and identifiers, including strings that resemble spreadsheet formulas.
The dashboard previews those values in HTML. CSV raw view and download, comparison CSV
exports, and new Git handoffs use spreadsheet-safe-csv-v1. Report regeneration reads
the machine evidence and produces HTML, Markdown, JSON, and checksums. It creates no CSV.

| Surface | Representation and how it is identified |
|---|---|
| Canonical discovery and inventory CSV | Logical UTF-8 CSV. The CSV carries no spreadsheet encoding declaration. |
| Dashboard raw and download | Versioned spreadsheet presentation. The response header X-Documenter-CSV-Representation supplies its version. |
| Comparison export | CSV header and per-row spreadsheet_csv_representation field supply the version. The JSON output retains logical comparison data. |
| Git publication | Verified manifest and publication policy declare csv_representation. Version 5 of the publication contract validates both headers and rows after applying the existing privacy policy. |
| Historical CSV | Literal logical input unless its verified derivative declares a supported representation. A leading apostrophe is preserved as data. Guarded dashboard delivery creates the current spreadsheet presentation without modifying the file. |

The spreadsheet presentation uses UTF-8 with BOM, standard comma and double-quote
CSV serialization, and a reversible CSV-TEXT-v1 token for formula-shaped text,
reserved token prefixes, and other ambiguous leading controls. The token consists of
the literal prefix CSV-TEXT-v1: followed by URL-safe base64 of the exact UTF-8 value.
It applies to headers and row values after any applicable privacy transformation.
A complete canonical negative ASCII number can remain plain text in the CSV.
The tool decodes a token only when reading a positively declared representation and
rejects malformed, noncanonical, or unescaped tokens and cells. Structural validation
rejects duplicate headers after case, whitespace, and Unicode normalization checks
and rejects records whose width differs from the header. Logical field names keep
their original spelling and characters.

Open private canonical files in a text or machine reader. Use the dashboard download
or a current export for a spreadsheet. Keep tokens encoded in the spreadsheet and
use a machine reader for exact recovery. Spreadsheet import settings can still
change numeric precision, dates, and leading zeros, so use text import for fields
where display must remain exact.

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
`SENSITIVITY_CLASSIFICATION.csv`. The current pipeline reconciles a stronger
sample-derived classification into earlier profile evidence and masks affected values
before the final audit. A failed audit leaves that run as local diagnostic evidence
only and makes it ineligible for Git export.

`GIT_EXPORT_POLICY.json` records publication contract `5`, `typed-profile-v2`,
`native-sql-v1` producer evidence, and `reviewed-publication-fields-v1` authorization.
It records totals for exact values retained, values masked and values omitted, plus
artifact omissions and the human-review requirement. Only the separately reviewed
column and field can retain an exact value, after non-sensitive classification and
SQL-native lexical, type, range, precision and truncation checks. The authorization
file, its path and its identifiers are private and never copied into the derivative.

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

## Guarded local artifact access

Browser listings identify runs from guarded manifest and summary reads. The
`artifact_integrity` field distinguishes `METADATA_ONLY` listings from
`VERIFIED` runs and `LEGACY_UNVERIFIED` runs. Run detail, comparison,
regeneration and publication admit checked files in a private temporary image.
Any declared file inventory must be exact and every applicable checksum must
match. Publication requires that proof. Recognized legacy comparison and
regeneration inputs retain their availability limitations and remain byte-preserved.

The guard accepts ordinary single-link files below a verified local directory.
On Windows it opens directories and files without following reparse points and
keeps the directory handles open during access. File reads exclude concurrent
writers. The POSIX reader uses directory-relative no-follow opens and verifies
identity before accepting file bytes. Guardrails cap one artifact at 256 MiB,
one captured tree at 2 GiB, and directory admission at 50,000 entries and
32 levels. Rejections leave the source and existing derivatives intact.

## Evidence interpretation

`COLUMN_PROFILE.csv` extrema use semantics version `native-sql-v1`. SQL Server performs
native ordering for supported numeric, temporal and text types; Python serializes only
the aggregate result without routing exact decimals or integers through float. Text
ordering therefore follows database collation; its post-aggregate representation is
bounded to 4000 UTF-16 units with source-length and truncation evidence. Unsupported or unprofiled types carry
blank extrema plus independent status/reason fields. Historical rows without this
semantics version are excluded from extrema-value comparison.

The manifest and `run_summary.json` for new runs record the installed tool version,
`0.3.4` for the v3.1.4 candidate, alongside status, effective mode policy,
stage coverage, warnings, and errors. The package version is separate from each
artifact scheme. A current reader preserves the tool version displayed for an older run. Metadata coverage includes feature-state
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
separate from principal/visibility and coverage capabilities. Matching source identity,
compatible verified catalogue coverage, and ordered capture windows support history.
Different sources support structural comparison. Directly observed compatible fields remain useful, but a one-side
observation does not prove absence without positive compatible coverage. No cross-source
chronology, migration causality or business equivalence is inferred. Definition digest
equality proves equality only of the exact captured UTF-8 representation under the same
scheme, not SQL semantics.

Earlier runs remain read-only inputs. Missing or unknown contracts are interpreted
conservatively, and invalid source or artifact integrity can block admission.
Historical runs, manifests, checksums, hashes and comparison derivatives are never
upgraded, backfilled or rewritten in place. Generate new v3.1.4 evidence under a
separately authorized discovery when current contracts are required.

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

## SQL Agent metadata v2

The sql-agent-metadata-v2 contract appears in the run summary and manifest. Agent rows carry the same schema marker, including when copied into the lineage and pipeline catalogues. The job catalogue contains an opaque label derived from the job UUID, a bounded step identity and enabled flag, a recognized subsystem classification, the selected application database and a validated SHA-256 command digest when available. Free-form job, step and schedule labels, descriptions, command bodies and arguments are omitted.

Optional inferred references require a supported simple static statement and an exact two-part name found in the selected catalogues. The bounded grammar covers simple SELECT, INSERT from SELECT and explicit local procedure names without arguments. It leaves other forms opaque. Evidence is inferential, supplies confidence and never proves that a job ran. No schedule is inferred. A step database setting describes scope and does not establish an external subsystem's runtime behavior.

Reason codes distinguish MODE_DISABLED, DISABLED, NOT_REQUESTED, SCOPE_UNAPPROVED, IDENTITY_MISMATCH, ACCESS_DENIED, SERVER_UNSUPPORTED, CAPABILITY_UNKNOWN, READ_FAILED, METADATA_UNRECOGNIZED, ROW_LIMIT_EXCEEDED, NOT_REACHED and COLLECTED. COLLECTED is observed evidence only. It cannot prove the absence of a job or dependency.

Historical Agent catalogues may carry command representations and free-form metadata. They remain private and source bytes are preserved. The compatibility reader withholds historical Agent rows from comparison and mixed public views. Raw view and downloads apply the same policy. Historical free-form manifest warnings and ambiguous discovery-limitation details are withheld from derivatives. Git handoff excludes Agent catalogues and derived private evidence through its publication allowlist. Historical evidence is never automatically upgraded.


## SQL transport evidence

Sanitized run configuration includes transport_status and the configured
encryption and certificate-validation flags. READY_FOR_TEST describes the
locally checked transport configuration. NOT_CONFIGURED or an MSSQL reason
code identifies missing or rejected transport settings. CLI and dashboard Dry
Run return transport_verification as NOT_TESTED with connection_attempted false.
A successful Test Connection records ODBC_CONNECTION_ESTABLISHED. Acquisition
and probe failures use stable reason codes. Historical run configuration and
output are preserved.


## User-data read proof evidence

A sample that could not be evaluated leaves returned_rows blank and records
its reason in SAMPLE_INDEX.csv. An evaluated empty result can still record
zero. A denied exact count retains its independently observed catalogue
estimate where available. Profile and relationship denials leave unobserved
metrics blank. The run summary records data_read_safety.state as PARTIAL
when proof denials occurred, with counts by read surface. Stage progression
and metric availability are separate. Reasons contain catalogue identities
and finite codes with sensitive values suppressed. They are diagnostic
evidence and do not authorize a subsequent read.
