# SchoolERP MSSQL Documenter v3

A generic, strictly read-only SQL Server discovery and documentation engine with a localhost Flask dashboard, dual-root evidence browser, controlled jobs, and two/three-run comparison.

The v3 interface preserves the v2 discovery engine and evidence contract. It adds presentation and orchestration; it does not add arbitrary SQL, shell execution, stored-program execution, or database mutation.

## Current v3.1.4 remediation candidate status

**1 January 2027 (IST) · v3.1.4 / Python package `0.3.4` · Release on HOLD**

The version identifies the source candidate. Prompts 00–14 have been accepted.
Prompt 15 covers version and documentation verification. The single record for
the exact candidate, evidence, and decisions is the local
`%LOCALAPPDATA%\SchoolERP\Remediation\v3.1.4\acceptance-ledger.json`, with
`V3_1_4_REMEDIATION_REPORT.md` in the same directory. The
[active prompt pack](Prompts/README.md) defines the ordered checkpoints.

Release requires independent offline review, Windows CI for the exact candidate,
a separately authorized Daybreak review, separately authorized DB1 and DB2 read-only
checks, authorized private comparison and export/regeneration, and an independent
final audit and owner decision. Full-readonly live execution is excluded from this
cycle. Git publication, merge, tag, release, deployment, and evidence sharing
each require explicit authorization.

The 30 December 2026 v3.1.3 freeze was owner-approved with reader and historical-label
exceptions. Its dispositions and evidence fingerprints are preserved in the
[v3.1.3 audit evidence](V3_1_3_AUDIT_EVIDENCE.md) and
[historical remediation report](V3_1_3_REMEDIATION_REPORT.md). The earlier
**MSSQL DOCUMENTATION TOOL v3.1.2 - READY TO FREEZE** verdict and 113 PASS
results remain in the [v3.1.2 report](V3_1_2_REMEDIATION_REPORT.md).
These historical decisions apply to their recorded candidates. Old run versions,
manifests, and policy schemes stay as recorded. Keep runtime evidence private.

## Install

Python 3.11 or newer is required. From this project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

Install the project in the intended virtual environment for the runtime dependencies
and the `mssql-documenter` and `python -m mssql_database_documenter` commands.
The `test` extra installs pytest. Reinstall after updating a candidate so the
installation metadata reports the current package version.

For a new installation, copy `.env.example` to `.env` and configure only explicitly
approved databases. Keep it local. For an existing installation, follow the
[configuration migration steps](OPERATOR_RUN_GUIDE.md#update-an-existing-operator-installation).
The dashboard can start without a database connection.

## Verify the local installation

Print the candidate version and command help without loading configuration or
opening a database connection.

```powershell
.\.venv\Scripts\python.exe main.py --version
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe -m mssql_database_documenter --version
.\.venv\Scripts\python.exe -m mssql_database_documenter --help
.\.venv\Scripts\mssql-documenter.exe --version
```

The commands report Python package version `0.3.4`. Web Help shows product
v3.1.4 and package `0.3.4`.

For the first live validation, configure exactly one database and follow the ordered
[Operator Run Guide](OPERATOR_RUN_GUIDE.md): Dry Run, Test Connection, Metadata and
review, Metadata + Logic and review, then Safe Profile and review. Obtain the
separate approval for each live gate and for any later export.

## Launch the local dashboard

```powershell
.\.venv\Scripts\python.exe main.py
```

Equivalent commands:

```powershell
.\run_dashboard.bat
.\.venv\Scripts\python.exe main.py web
.\.venv\Scripts\python.exe main.py web --no-browser
```

Start from an interactive console. The launcher opens a unique localhost address and displays its sign-in\ncode only in that console. With `--no-browser`, open the address shown there. Enter the code on the sign-in\npage and use **Sign out** when finished. The default bind is `127.0.0.1:8765`.
The dashboard accepts only loopback bind settings. Read the
[session and recovery guidance](OPERATOR_RUN_GUIDE.md#first-time-setup) before use.

## Safe console commands

Test Connection is a live probe. The discovery commands create new runs and
reports. Each live action requires approval for its configured target.

```powershell
.\.venv\Scripts\python.exe main.py test-connection
.\.venv\Scripts\python.exe main.py cli --mode metadata
.\.venv\Scripts\python.exe main.py cli --mode metadata+logic
.\.venv\Scripts\python.exe main.py cli --mode safe-profile
.\.venv\Scripts\python.exe main.py cli --mode full-readonly
```

To regenerate only the presentation for an existing manifested run, use the
separate offline command. It does not connect to MSSQL or modify the selected run:

```powershell
.\.venv\Scripts\python.exe main.py regenerate-reports --run "output:School/run_20260907_120000"
```

Use `--database "Configured Name"` after the mode to select one database from the configured allowlist. Selection uses the exact configured identity; case-changing an otherwise similar name is rejected rather than guessed. With no selector, configured databases are processed sequentially. The tool never enumerates server databases to resolve a target. An empty, malformed, duplicate, ambiguous, or unconfigured explicit target is rejected before a job, output directory, or connection is created. `run_metadata.bat` is the metadata-mode shortcut.

The allowlist is an authorization boundary, not permission to execute a live operation.
Operators must still explicitly start Test Connection or a discovery action. To add or
remove an allowed database, edit either `MSSQL_DATABASE` or `MSSQL_DATABASES` in the
local configuration outside the tool, then restart it; never set both. The application
does not modify `.env`, discover databases remotely, or expand the configured set.

The modes are cumulative but materially distinct:

- `metadata` reads structural catalogues only and performs no table/view data scans.
- `metadata+logic` adds stored definitions, static dependencies, and pipeline metadata;
  discovered code is never executed and table/view data is not scanned.
- `safe-profile` adds conservative bounded samples, profiles, sensitivity checks, and
  relationship validation under the safe thresholds.
- `full-readonly` adds separately configured larger sample/profile/distribution and
  relationship limits plus optional exact counts. Non-overridable hard ceilings still
  apply, and this mode requires an approved execution window.

For the v3.1.4 remediation validation sequence, `full-readonly` live execution is
excluded. After offline candidate and exact-SHA CI gates, each configured target is
authorized separately: DB1 metadata, metadata+logic, then a separately authorized
safe-profile; DB2 follows only after DB1 review. Approved snapshots are compared
offline. Export/regeneration remains explicit and private, followed by the independent final audit
and freeze gate. Product support for `full-readonly` does not authorize its use.

Every physical data read requires a complete, exact root and projection proof through
local dependency evidence. Missing roots, unresolved or ambiguous columns, incomplete
catalogues, RLS, external/remote leaves, unsafe computed chains, and traversal limits
deny before a driver data call. A safe direct physical projection may remain eligible
when an unrelated computed expression is unsafe. Metadata can still be useful when a
data read is denied, and the denial reason remains evidence rather than a fabricated
empty result.

Database selection requires the exact configured identity and a dedicated
least-privilege reader with the required metadata visibility. `ApplicationIntent=ReadOnly`
is defense in depth, not a permission boundary: the configured principal, SELECT-only
guard, allowlist, mode policy, timeouts, rollback/close lifecycle, and operator
authorization remain mandatory.

Every run persists its effective `resolved_mode_policy` in run configuration, summary,
and manifest evidence, so the label can be checked against the work actually allowed.

Profile extrema use the column's native SQL type before serialization. Exact integers,
decimal/numeric and money values are retained as exact text; dates and times use stable
ISO-8601 text, including offsets returned for `datetimeoffset`; `bit` is losslessly
widened to `tinyint`. Character extrema are ordered natively under the column's SQL
Server collation, then serialized to at most 4000 UTF-16 code units. Source length and
an explicit truncation flag prevent that safety bound from being silent. Unsupported binary/LOB/XML/spatial/CLR or other
specialized types retain explicit extrema status and reason rather than fabricated
values. Average and standard-deviation metrics remain floating-point analytical
metrics and are separate from exact extrema.

`COLUMN_PROFILE.csv` records `extrema_status`, semantics version, base type,
serialization and reason independently of overall profile status. Low-cardinality
queries group native values, bound post-group serialization with length/truncation
evidence, and include a configured `TOP` bound. Comparisons mark
pre-`native-sql-v1` extrema as not comparable instead of comparing historical lexical
values with corrected native extrema.

Metadata runs catalogue database files and filegroups (without physical paths),
partition functions/schemes/compression, user-defined types, statistics, full-text
catalogues/indexes, CDC, Change Tracking, database-scoped configurations, and XML
schema collections. `MSSQL_FEATURE_SUPPORT_OVERVIEW.csv` and its Markdown companion
distinguish `PRESENT`, `ABSENT`, `INACCESSIBLE`, and `UNSUPPORTED`; `ABSENT` means
zero matching rows were visible to the reader, while SQL Server metadata visibility
can still limit scope. A missing or
unreadable catalogue is never silently reported as absent.

Security metadata is opt-in with `DISCOVER_SECURITY_METADATA=true` and defaults to
false. When enabled, the limited principal catalogue stores SHA-256 identity
fingerprints only. It does not export raw principal names, permission grants, or
credentials.

The legacy staged module CLI remains supported:

```powershell
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env dry-run
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env test-connection
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env inventory
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env --mode full-readonly all
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env --mode full-readonly discover-and-report
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env regenerate-reports --run "output:School/run_20260907_120000"
```

`all` and `discover-and-report` both perform a new live read-only discovery.
`regenerate-reports` is the offline selected-run operation. The ambiguous legacy
`report` command is intentionally not accepted.

## Sensitive-evidence safety note

Runs created before the 2026-08-31 profile-masking repair may contain raw minimum or
maximum values for columns later classified as sensitive. Keep historical `output/`
and `git_export/` runs local. Generate a new run and confirm that
`99_Git_Handoff/MASKING_SAFETY_AUDIT.json` reports `PASS` before creating or sharing a
new Git export. This warning also applies to failed run `20260906_150848`; it predates
the final-classification reconciliation repair. The exporter repeats the audit and
rejects unsafe evidence.

## Output lifecycle

- Importing, installing, testing, or launching the dashboard does not create run evidence.
- A real discovery action creates `output/<database>/run_<timestamp>/` lazily.
- Completed and partial runs contain `00_Run_Metadata/manifest.json` and `run_summary.json`.
- **Regenerate Reports** selects one manifested output run and creates a separate
  versioned Markdown/HTML presentation under `output/report_regenerations/`. It
  reads canonical artifacts only, makes no MSSQL connection, verifies source hashes
  before and after, and never overwrites the source or an earlier regeneration.
- Comparison results stay in the current browser session's bounded memory cache unless
  **Compare and export** is selected. Sign-out or replacement clears that cache.
- A Git export is created only through the explicit Git-export action. It is built in isolated staging from positively contracted structural CSV fields, policy-transformed profile/sample evidence, and regenerated publication summaries; unsupported local derivatives are omitted with recorded reasons.
- Local output is canonical working evidence and can retain policy-approved profile extrema or distribution labels. It is not automatically safe to publish.
- Git export defaults to aggregate_only. It withholds extrema and distribution labels while keeping aggregate metrics. The existing mask_unknown_text setting now masks unapproved values of every type.
- Publication contract `5` and `typed-profile-v2` require both native evidence and a separate owner-reviewed authorization for each exact value field. Both source inventories and the staged bytes are verified. See the operator guide for the private review format.
- `GIT_EXPORT_SAMPLE_POLICY=exclude` omits sample payloads. `masked_only` transforms every nonempty cell under a publication-only contract: credentials and binary cells are redacted, all other cells receive an ephemeral export-scoped `[PUBMASK:…]` pseudonym, and blank/null cells remain blank. Local `Non-sensitive`, `Unknown`, missing, invalid, or already-masked classifications never authorize a raw published cell. The ephemeral secret is not persisted, and tokens do not promise anonymity or stable linkage across exports.
- Local Markdown/HTML/object documentation, SQL definitions, free-text metadata, errors, comparison output, and offline regenerated reports are not automatically Git safe and are not copied merely because of their extension. Unknown or legacy representations are omitted or rejected fail-closed.
- Git-export masking is a conservative publication boundary, not proof of absolute de-identification. Schema/object names, aggregates, and deterministic pseudonyms can still disclose information. Review the policy, omissions, verifier result, and checksums, and require human approval before public sharing.
- Existing historical `output/` and `git_export/` evidence is never treated as source scaffold or silently replaced.

## Dashboard capabilities

The dashboard shows sanitized connection settings and safety controls; starts only predefined discovery actions; regenerates presentation reports offline from a selected manifested output run; provides live, redacted progress and stage-boundary cancellation; browses output and sanitized Git-export roots; renders Markdown, CSV, JSON, text, SQL, Mermaid source, and trusted generated HTML; retains raw/download access; and compares two or three manifested runs.

Report regeneration is not database discovery and is not a Git handoff. It cannot
refresh metadata or fill evidence gaps. Its new folder contains a regeneration
manifest and checksums, while the selected canonical run remains byte-for-byte
unchanged. Use a new discovery run when current database evidence is required, and
use the separate audited Git-export action when a reviewed handoff is required.

Comparison supports same-database history, cross-database structure, mode warnings,
stable object identities, interval/timeline statuses, numeric and percentage deltas,
definition diffs, filters, pagination, and explicit HTML/CSV/JSON export. Status filters
use the complete A-to-B, B-to-C, and A-to-C event history, so added-then-changed,
reverted, and remove/re-add histories remain visible under every applicable filter.
Global totals cover every category row; category totals cover that category or its
current filtered rows. Primary-status totals add up to row counts, while interval/event
occurrences may exceed row counts because one object can have several events.

New runs persist `00_Run_Metadata/EVIDENCE_AVAILABILITY.json` under
`comparison-evidence-availability-v2`. Category, identity, row and per-field evidence
records state, reason, provenance, artifact/schema validity, mode, threshold, count and
metric semantics. A header-only placeholder, failed field, missing or malformed file,
inaccessible catalogue, skipped mode, partial/cancelled run or legacy contract cannot
prove absence or a comparable value.

Comparison JSON schema 7 also carries `comparison-source-identity-v1`, pair context,
availability evidence and `sql-definition-exact-v1`. Known matching source identities
with increasing timestamps may form history. Known different identities are compared
structurally; directly observed compatible fields can be useful, but chronology,
migration causality and business equivalence are not inferred. A one-side observation
is `PRESENT_ONLY...OBSERVED` unless the other side has positive compatible coverage;
only then can a source-relative `ONLY_IN` or supported historical absence be claimed.
Earlier runs and missing or unknown evidence contracts are read conservatively and are never
upgraded or rewritten in place.

JSON and CSV are the canonical machine-readable comparison outputs. Exported HTML is a
fully server-rendered human-readable report containing run metadata, warnings, scoped
summaries, category rows, A/B/C evidence, interval statuses, timeline events, numeric
deltas, and definition diffs. It contains no script dependency and remains useful after
the safe browser renderer removes styling.

Comparison never executes discovered definitions or infers causality. The
[operator guide](OPERATOR_RUN_GUIDE.md#comparison-workload-and-private-results)
records the limits and rejection behavior. For spreadsheets, use the guarded
CSV download or a current export and leave encoded cells intact. Private canonical
CSV preserves logical text. [CSV formats and recovery](RUNTIME_OUTPUT_CONTRACT.md#csv-evidence-and-spreadsheet-presentation).

Production dashboard comparisons run in a disposable offline subprocess. Private
run paths are supplied over stdin, the worker performs no discovery or database
connection, and the private transfer workspace must be removed before a result can be
returned or exported. Failed cleanup retains the applicable reason code.
Complete profile row/field evidence is retained once in category-level JSON evidence;
each comparison row carries only its compact availability projection and its own field
decisions. CSV records the category evidence count and SHA-256 instead of repeating the
full evidence collection in every row. JSON remains the canonical complete evidence
export. No persistent comparison output is created unless export is explicitly requested.

## Production precautions

Read [SAFETY_MODEL.md](SAFETY_MODEL.md) before connecting. Begin with dry-run and metadata mode. Full read-only profiling cannot modify the database but can consume meaningful CPU, I/O, locks, and network capacity. Use a dedicated least-privilege reader, thresholds, timeouts, masking, and a suitable maintenance window.

## Tests

Runtime discovery never launches pytest and does not require pytest or the `tests/`
source tree. Stage 21 checks only the current run, registered SQL, runtime source, and
artifact contracts. Developer tests are a separate, explicit offline command:

```powershell
.\.venv\Scripts\python.exe main.py self-test
```

The environment-independent spelling, and local equivalent of the GitHub CI quality
gate, is `python main.py self-test`.

`self-test` bypasses `.env` loading, makes no MSSQL connection, and does not create a
discovery run or Git export. It invokes only the fixed offline pytest command, excludes
tests marked `live`, disables pytest cache creation, and returns a sanitized summary.
Pytest is an optional development dependency; its absence cannot prevent discovery.
The Web UI intentionally exposes no self-test action, keeping developer validation out
of the runtime job surface.

The underlying developer command remains available when detailed pytest output is
needed:

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q -m "not live"
```

The suite exercises the v2 fail-closed SQL controls and the v3 launcher, lazy lifecycle, Web security, containment, renderers, registry, job lock/cancellation, Git export, and two/three-run comparison.

GitHub runs the same offline regression scope on Windows with Python 3.11. The CI gate
installs the test dependencies, compiles and imports the application, excludes tests
marked `live`, and fails if repository-level `output/` or `git_export/` evidence is
created. It receives no MSSQL credentials or production secrets.
### Operation success versus discovery completeness

New runs use the additive `run-lifecycle-v1` evidence contract. A staged command such as `profile`, `relationships`, or `lineage` can successfully complete exactly what was requested while remaining an intentionally partial discovery. CLI JSON therefore reports `operation_status` and `discovery_completeness` separately.

Full discovery is complete only when every unique stage in the resolved 20-stage mode plan is accounted. A policy-consistent mode skip counts; a missing, duplicate, failed, unexpected, or invalidly skipped stage does not. Metadata inventory has its own complete two-stage contract and is not misclassified as a failed full run.

Historical runs without lifecycle-v1 evidence display as `UNKNOWN_LEGACY` even if an older summary says `COMPLETED`. They remain readable and comparable conservatively, but they are not automatically promoted to complete or eligible for sanitized Git export.

### Connection cleanup guarantee

After the ODBC driver returns a connection, timeout setup and all subsequent work are protected by one cleanup boundary. Rollback and close are each attempted exactly once on normal completion, failure, cancellation, or interrupt; close is still attempted when rollback fails. The tool never commits or opens a replacement cleanup connection. A primary operation error remains primary with sanitized cleanup diagnostics attached, while a cleanup-only error fails the operation and is reflected in lifecycle evidence where a run root exists.
