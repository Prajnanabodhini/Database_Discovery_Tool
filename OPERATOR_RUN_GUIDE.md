# Operator Run Guide

## First-time setup

From the project directory in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
if (-not (Test-Path -LiteralPath '.env')) { Copy-Item .env.example .env }
```

For first validation, set `MSSQL_DATABASE` to one explicitly approved database and
leave `MSSQL_DATABASES` empty. Configure either Windows integrated authentication
or SQL authentication. Configure the [authenticated SQL Server transport](#authenticated-sql-server-transport)
before authorizing a live connection check.

Launch the dashboard:

```powershell
.\.venv\Scripts\python.exe main.py
```

Launch from an interactive console under the trusted workstation account. This local
trust boundary includes that OS account and its administrators. The launcher opens a unique
localhost address and shows a random code only in that console. With `--no-browser`, use the address
from the same console. Enter the code in the browser's sign-in form. Keep the code in the console
and sign-in form. Use a browser that resolves the launch's `.localhost` address locally.

The launch code expires eight hours after startup or when the process ends. The browser session
expires after 30 minutes without authenticated requests or eight hours after sign-in. **Sign out**
revokes it immediately. Signing in again with a valid launch code replaces the previous browser
session. You can recover the current job after signing in again. Cached comparison results belong
to the browser session that created them. Sign-out leaves authorized work already in progress to
finish. Use **Cancel** while signed in if work should stop at the next safe stage boundary. Restart
from the console to get a new address and code once the launch code expires.

The application rejects a non-loopback `WEB_HOST`. The default bind remains `127.0.0.1:8765`.
For this workstation workflow, do not expose it to a network interface.

## Current v3.1.4 remediation candidate status

The 1 January 2027 (IST) [candidate status](README.md#current-v314-remediation-candidate-status)
records v3.1.4, package `0.3.4`, with release on HOLD. See that section for the local
current-cycle acceptance ledger and outstanding approvals. The 30 December 2026
v3.1.3 owner-approved freeze, reader and historical-label exceptions, and evidence
fingerprints remain in the [historical audit record](V3_1_3_AUDIT_EVIDENCE.md).
The earlier **MSSQL DOCUMENTATION TOOL v3.1.2 - READY TO FREEZE** verdict also
remains historical. Full-readonly live execution is excluded from this cycle.

### Update an existing operator installation

1. Reinstall the candidate in the intended virtual environment. Verify the installed
   identity with the [offline version and help commands](README.md#verify-the-local-installation).
2. Compare `.env.example` with your protected local configuration and edit approved
   settings deliberately. The tool leaves existing configuration, database accounts,
   grants, certificates, and old runs in place. Keep `MSSQL_ENCRYPT=yes` and
   `MSSQL_TRUST_SERVER_CERTIFICATE=no` with an approved TCP identity and trusted
   certificate. Unsafe settings block live commands. Use your existing least-privilege
   reader and obtain authorization before a live check.
3. Keep the dashboard on loopback and use the launch console's address and sign-in
   code. Leave SQL Agent off unless the exact target, principal, and run are
   separately approved. Keep the default aggregate-only Git policy and omit the review
   file when no exact fields are approved. Old `mask_unknown_text` configurations now
   mask unapproved profile values of every type. The comparison ceilings are built-in
   defaults for this candidate.
4. Leave previous canonical runs and derivatives in their existing locations. For current
   evidence, authorize a new discovery. For refreshed presentation only, use the
   [guarded offline regeneration](#offline-report-regeneration) workflow. Keep original
   evidence and any review file on access-controlled local storage. Share a derivative
   only after its own review and publication authorization.

## Offline developer self-test

Developer verification is separate from database discovery:

```powershell
.\.venv\Scripts\python.exe main.py self-test
```

The environment-independent command `python main.py self-test` is the local equivalent
of the GitHub offline developer quality gate.

This explicit command uses fixed arguments to run the offline test suite with a ten-minute deadline. It does not
load `.env`, connect to MSSQL, create an `output/` run, or create `git_export/` evidence.
Its summary is sanitized, tests marked `live` are excluded, and pytest cache creation is
disabled. If pytest or the `tests/` tree is not installed, the command fails as a
developer diagnostic; normal discovery remains available because runtime stage 21 never
invokes pytest or reads test source. No Web self-test action is exposed.

## Recommended validation sequence

Complete and review each step before advancing:

1. Complete the independent offline gate and authorized Windows CI on the exact
   candidate without database credentials. Obtain separate approval for the candidate
   Daybreak review and reconcile its evidence before the live gates.
2. Authorize DB1 metadata for the named candidate, exact configured target, reader and window.
3. Run **Dry Run**, then **Test Connection**, then **Metadata**; review identity,
   permissions, visibility, warnings, manifest and checksums after each applicable step.
4. Separately authorize and run DB1 **Metadata + Logic**; review static definitions,
   dependencies, uncertainty and access limitations. Discovered SQL is never executed.
5. Separately authorize DB1 **Safe Profile** only after the candidate and earlier DB1
   evidence are accepted; review read-safety denials, thresholds, masking and quality evidence.
6. Repeat the same separately authorized sequence for DB2 only after DB1 review.
7. Obtain separate approval for private offline comparison of the two snapshots and
   any history sources. Never join the live databases or infer
   chronology, migration causality, absence, or business equivalence without proof.
8. If separately authorized, perform private offline regeneration and **Create Git export**
   as an explicit admission step. Review `GIT_EXPORT_POLICY.json`, `PUBLICATION_README.md`, checksums,
   omissions, typed-value decisions and the independent verifier. Pseudonyms are not anonymity.
9. Complete the independent fine-comb audit and obtain the owner's freeze decision.
   Release, merge, tag, deployment and publication remain separate owner decisions.

The product retains **Full Read-Only** for separately governed use, but it is excluded
from this v3.1.4 remediation validation. “Read-only” prevents intentional mutation; it
does not eliminate CPU, I/O, locking or network impact.

Before any live authorization, verify the exact configured server/database identity,
the intended DB1/DB2 alias mapping, the dedicated least-privilege principal, required
metadata visibility, encryption settings, query timeout, resolved mode bounds and
maintenance window. `ApplicationIntent=ReadOnly` is defense in depth, not a SQL Server
permission boundary. The application allowlist, SELECT-only cursor guard, database
permissions, rollback/close lifecycle and operator approval all remain required.

For table/view data, a mode label is also insufficient. Every requested physical column
must have a complete root and projection proof through the local dependency catalogue.
Missing or ambiguous roots, unresolved minor IDs, incomplete catalogues, RLS,
external/remote leaves, unsafe computed chains and traversal limits are denied before
the data cursor runs. Review the recorded denial rather than interpreting a missing
profile as an empty or safe object.

## What each mode actually permits

| Mode | Catalog/logic | Data reads | Effective depth |
|---|---|---|---|
| Metadata | Structural catalog only | None | Lowest-impact real run |
| Metadata + Logic | Catalog, stored text, static dependencies, pipeline metadata | None | No discovered procedure, trigger, function, job, or definition is executed |
| Safe Profile | Metadata + logic | Bounded samples, profiles, and relationship checks | Conservative configured thresholds; exact counts remain disabled |
| Full Read-Only | Everything in Safe Profile | Larger bounded limits and optional exact counts | Separate configuration, extended validation, and mandatory hard ceilings |

The label is not the only evidence. Open `00_Run_Metadata/RUN_CONFIGURATION.json`,
`run_summary.json`, or `manifest.json` and inspect `resolved_mode_policy` to see the
effective branches and limits used for that run.

The metadata stage also writes `02_Server_Database/MSSQL_FEATURE_SUPPORT_OVERVIEW.csv`
and `.md`. Review every row: `ABSENT` means the corresponding catalogue query
succeeded with zero matching rows visible to the reader (metadata visibility can
still limit scope); `INACCESSIBLE` means permissions prevented a
conclusion; `UNSUPPORTED` means the SQL Server version or edition lacks the catalog
surface. These states must not be treated as interchangeable.

Optional database-principal metadata is disabled by default. Enable it only through
`DISCOVER_SECURITY_METADATA=true` after approval. The output contains hashed identity
fingerprints and structural attributes, not raw principal names or grants. Keep it
disabled when the additional security inventory is unnecessary.

Full Read-Only configuration uses `FULL_READONLY_SAMPLE_ROW_LIMIT`,
`FULL_READONLY_PROFILE_THRESHOLD`, `FULL_READONLY_EXACT_COUNT_THRESHOLD`,
`FULL_READONLY_RELATIONSHIP_THRESHOLD`, `FULL_READONLY_LOW_CARDINALITY_LIMIT`, and
`FULL_READONLY_EXTENDED_VALIDATION`. Exact counts also require
`PROFILE_EXACT_ROW_COUNTS=true`; they are never enabled in the other three modes.

Non-overridable ceilings are 500 safe sample rows, 2,000 Full Read-Only sample rows,
1,000,000 safe-profile rows, 10,000,000 Full Read-Only profile/relationship rows,
1,000,000 rows for an exact count, 100 safe low-cardinality values, and 1,000 Full
Read-Only low-cardinality values. A policy exceeding a ceiling is rejected before a
run directory is created.

Profile minimum/maximum evidence is type-aware. Native numeric and temporal values are
ordered before stable serialization, strings retain SQL Server collation ordering and
use an explicit 4000-code-unit post-aggregate evidence bound, and `bit` uses a lossless `tinyint` aggregate. Review the additive
`extrema_status`, `extrema_semantics`, `extrema_base_type`, `extrema_serialization`, and
`extrema_reason` fields before interpreting a range. Unsupported and skipped types have
blank extrema with an explicit reason; they are not zero or empty-string observations.
Low-cardinality result materialization is capped by the resolved mode limit plus the
possible NULL group. Text bounds record source UTF-16 length and truncation flags.

## Multiple databases and comparison

Only after the one-database sequence succeeds, clear `MSSQL_DATABASE` and set the
comma-separated `MSSQL_DATABASES` allowlist. Discovery processes configured databases
strictly one at a time and stops if the current database fails.

Database selection is exact and fail-closed. CLI and Web selectors can choose only an
identity already present in the configured allowlist; they cannot introduce a new
database or change capitalization to approximate a match. Case-distinct configured
names remain distinct for case-sensitive SQL Server deployments. Empty, duplicate,
malformed, ambiguous, and unconfigured targets are rejected before job submission,
output reservation, or connection creation. Omitting the selector deliberately means
all configured databases in their configured order. Membership is necessary but does
not authorize a live run by itself—the operator must still start the action. Change the
allowlist only by editing local configuration outside this tool and restarting it; the
tool never enumerates server databases or edits `.env`.

On **Compare runs**, select Run A and Run B, plus optional Run C. Review mixed-mode,
cross-database, missing-evidence, and partial-run warnings. Browser comparison remains
in memory; HTML/CSV/JSON files are written only by **Compare and export**. Added,
Changed, and Removed filters inspect all interval statuses and timeline events, not just
one headline status. An item can therefore appear in multiple applicable filters; this
is expected for added-then-changed, reverted, and remove/re-add histories.

Global comparison totals count all rows across all displayed/exported categories.
Selected-category totals count all rows matching the current filters, not only the
current page. Primary-status counts always sum to the stated row count. Interval and
timeline-event counts are occurrences and may be higher because one row can carry
multiple events. JSON preserves the logical comparison data. Exported CSV uses the
documented spreadsheet presentation and static HTML shows the same comparison without
JavaScript. For private run CSVs, use the signed-in dashboard to see logical values
or select **Download safe CSV** to open a spreadsheet presentation. Import the
presentation as UTF-8 with comma separation and standard double-quote handling.
Import exact numbers, dates, and identifiers as text if your spreadsheet otherwise
changes their precision or display. Leave any CSV-TEXT-v1 tokens encoded when opening
a spreadsheet.

An **Unavailable** or **Invalid metric** field has no numeric delta. Partial rows
can still show changes to supported fields. Large exact counts may appear as quoted
decimal values in JSON or a CSV numeric-delta cell so the browser preserves every
digit. Percent change is blank when the earlier value is zero.

**Added** and **Removed** require verified coverage for the same category in
both capture windows, a known matching source, a compatible reader scope, and
strict temporal order. **Only in A** and **Only in B** describe an exact logical
difference between distinct sources when the missing side has a complete
source-local catalogue query. **Present only on A or B observed** means the other
side's absence is unknown. The row details and export give the reason.


#### Comparison workload and private results

The local dashboard admits one comparison at a time per Windows account or
Linux user. A busy request returns immediately. Retry after the current
comparison finishes. A run rejected by a size, row, time or memory limit produces
a reason code. Select smaller, independently generated runs when comparing a
smaller eligible scope. Avoid editing the original artifacts to fit a limit.

The tool retries a Windows sharing violation during worker workspace removal
up to five times, with at most half a second of scheduled retry delays. The
worker's deadline and other limits still apply. A persistent cleanup failure
blocks export and caching. Look for `WORKSPACE_CLEANUP_FAILED` as the main code
or as a cleanup code alongside the original failure. Keep any retained workspace
private and follow your workstation's local evidence handling procedure.

The dashboard checks the deadline and sign-in again before publishing an
export. A completed export stays local if the session ends after publication.
After signing in again, check Output → comparisons for the saved files before
repeating the export.

| Scope | Default |
|---|---|
| Input bytes | 32 MiB per file and 96 MiB across the selected runs, including manifests |
| CSV input | 4 MiB per decoded field, 256 fields per record, 50,000 data records per file and 150,000 CSV data records across all inputs |
| Result | 50,000 rows per category, 150,000 rows across categories and 32 MiB for the worker JSON transfer |
| Isolated worker | 1 GiB of Windows Job committed memory or Linux address space, with a 180-second comparison deadline |
| Export staging | 96 MiB total across JSON, CSV and HTML |
| Private browser cache | Four results or 96 MiB estimated retained memory per session, for up to 10 minutes after insertion |

Expired entries are cleared automatically. When the cache fills, its oldest
result is removed first. Signing out, signing in again or session expiration
clears the old session's results. Exported files follow the existing local
file handling workflow.

Coverage is category-specific. A reader fingerprint, database-level permission
result, successful stage, or header-only catalogue cannot establish a complete
query by itself. The current proof uses the existing database-owner context as
the positive visibility observation and checks the registered query, result
identities, run inventory, and recorded errors. Other reader contexts retain
their observed rows and compatible fields. Discovery continues with the configured
identity. Historical runs and Git derivatives remain available for supported
observations.

Profile availability is field-specific under `comparison-evidence-availability-v2`;
zero and false are values, while inaccessible, skipped, missing, bounded, masked and
failed fields retain distinct reasons. Exact definition fingerprints use
`sql-definition-exact-v1`: equality means the exact captured UTF-8 representation is
equal under that scheme, not semantic or business equivalence. Formatting-only changes
are textual changes. Earlier runs can be read under the evidence contracts they actually carry.
Missing or unsupported proof remains unavailable. Failed integrity or malformed
control records can cause rejection. Existing files are never rewritten or upgraded in place.

### Git export with reviewed exact fields

Publication contract `5` uses `typed-profile-v2` and defaults to `aggregate_only`.
Both sample policies remain available under either profile policy.

| Profile policy | Sample policy | Output |
|---|---|---|
| aggregate_only | exclude | Aggregate metrics and structural evidence. |
| aggregate_only | masked_only | Aggregate metrics, structural evidence and transformed samples. |
| mask_unknown_text | exclude | Profile value fields are masked unless the independent field review permits exact values. |
| mask_unknown_text | masked_only | The same profile rule plus transformed samples. |

Under `mask_unknown_text`, an approved reviewer can supply private JSON through the
launch configuration `GIT_EXPORT_VALUE_REVIEW_FILE`. Keep it outside both evidence
roots and restrict local write access to authorized reviewers. The example uses synthetic
identifiers. Replace the placeholders with the SHA-256 of the selected canonical run's
`00_Run_Metadata/manifest.json` and `00_Run_Metadata/checksums.sha256`. Create it only
after separately authorized review of that exact run. Leave the setting blank to mask
unapproved values without a review file.

```json
{
  "schema_version": "reviewed-publication-fields-v1",
  "source_manifest_sha256": "<64 lowercase hex characters>",
  "source_checksums_sha256": "<64 lowercase hex characters>",
  "columns": [
    {
      "schema_name": "dbo",
      "object_name": "SyntheticTable",
      "column_name": "SyntheticNumber",
      "fields": ["minimum_value", "value"]
    }
  ]
}
```

Use exact names and choose from `minimum_value`, `maximum_value` and `value`.
The `value` grant applies to the distribution labels in that exact frozen run and
column. The source still needs high-confidence non-sensitive classification with a
preserve decision and valid native SQL evidence. An approval for a date or numeric
field does not authorize other fields. If the review is stale, unreadable or ambiguous,
the export is refused. Historical artifacts remain private and are never upgraded or
automatically republished. The review file remains private and sharing the completed
derivative still requires human review.

### Open evidence and CSV exports safely

Use the authenticated dashboard to browse the configured output and Git-export roots.
Run operations require a guarded run reference or a contained manifested directory under
the intended root. Unexpected links or failed integrity checks can block access.
Use a dashboard CSV download or a current spreadsheet export for a spreadsheet.
Private canonical CSV retains logical text. Keep reversible `CSV-TEXT-v1:`
tokens encoded when opening presentation CSVs in a spreadsheet. The
[output contract](RUNTIME_OUTPUT_CONTRACT.md#csv-evidence-and-spreadsheet-presentation)
describes identification and machine recovery. Historical Agent command evidence
is withheld from mixed views and exports. Keep private artifacts local.

## Offline report regeneration

Use **Regenerate Reports** with an existing canonical output run. The tool
keeps a sanitized Git export in its derivative role even if it is copied under
the output directory.

1. On the dashboard, select one manifested canonical run in the Offline presentation
   refresh panel.
2. Select **Regenerate Reports** and wait for the controlled job to complete.
3. Open the returned versioned folder below `output/report_regenerations/`.
4. Review its Markdown/HTML report, regeneration manifest, and checksums.

This action does not load connection settings into a database session, open MSSQL,
execute SQL, refresh catalogues, or modify the selected run. It hashes every source
file before and after generation and creates a new destination for every request.
If the stored evidence is stale or incomplete, perform a new approved discovery
instead. A regenerated report is a presentation copy, not a sanitized Git export;
the separate Git-export safety review still applies to canonical runs.

The equivalent console action is:

```powershell
.\.venv\Scripts\python.exe main.py regenerate-reports --run "output:School/run_20260907_120000"
```

You may also supply the contained path of the manifested run. This command is
offline and presentation-only. By contrast, these commands connect to MSSQL and
create a new discovery run with its normal reports:

```powershell
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env --mode safe-profile all
.\.venv\Scripts\python.exe -m mssql_database_documenter --env-file .env --mode safe-profile discover-and-report
```

The former `report` command is no longer accepted because its name did not reveal
that it started a live database discovery.

## Stop and recovery

- **Cancel safely** requests cancellation at the next stage boundary; it does not kill an in-flight ODBC call.
- Failed or cancelled real attempts retain a truthful partial manifest for diagnosis.
- Never delete or overwrite prior run directories to retry; start a new uniquely named run.
- Keep `.env`, `output/`, and `git_export/` out of source control unless a reviewed sanitized export is deliberately handed off.

## Historical-run warning

Runs produced before the 2026-08-31 profile-masking repair may contain raw minimum or
maximum profile values for columns later classified as sensitive. Do not export or
share those historical runs. Create a fresh run with the repaired version and review
its masking safety audit. A generated checklist is evidence of executed checks, not a
substitute for operator review and organizational approval.
## Interpret operation and run status separately

The CLI and dashboard distinguish the requested operation from total discovery coverage:

- `SUCCESS` / `SUCCESS_WITH_WARNINGS` means the requested command completed.
- `COMPLETE` / `COMPLETE_WITH_WARNINGS` means the entire resolved expected plan is accounted.
- `INTENTIONAL_PARTIAL` means a staged command reached its requested stop successfully, but later discovery stages were not requested.
- `PARTIAL_FAILURE` means evidence was retained before a failure.
- `FAILED` means failure occurred before any expected stage was accounted.
- `CANCELLED` means cancellation was honored at a safe boundary.
- `UNKNOWN_LEGACY` means old evidence lacks the additive plan proof required for a current completion claim.

Review `RUN_LIFECYCLE.json`, `STAGE_STATUS.json`, `run_summary.json`, and `manifest.json` together. A zero CLI exit code for a staged operation is not a full-discovery certificate. Warnings never convert partial, failed, or cancelled coverage into completion.

Direct Metadata inventory is intentionally independent: its complete contract is connection plus metadata. Sanitized Git export accepts only lifecycle-v1 complete source runs and still requires an explicit operator action and human review. Comparison may inspect partial evidence, but unavailable categories remain non-comparable rather than becoming false additions or removals.

## If rollback or close fails

The connection boundary always attempts rollback and then close exactly once. A rollback error cannot skip close, and cleanup never commits, retries the discovery, or opens another connection. If discovery already failed or was cancelled, that primary outcome remains authoritative and sanitized cleanup details are attached. If discovery otherwise succeeded, a rollback or close failure changes the operation to failed rather than reporting clean completion.

For a manifested discovery or inventory run, inspect `DISCOVERY_ERRORS.csv`, `RUN_LIFECYCLE.json`, and `run_summary.json`. Test Connection failures have no output run and return a sanitized CLI/Web error. Never paste a raw ODBC error or connection string into a report; configured server, username, password, and `PWD` values are treated as secrets by the reporting boundary.

## Optional SQL Agent evidence

SQL Agent discovery is off by default. The owner can approve one exact application database and SQL Server principal through the protected local configuration. Set DISCOVER_SQL_AGENT_JOBS to true, set SQL_AGENT_APPROVED_DATABASE to the exact database name and set SQL_AGENT_APPROVED_PRINCIPAL_SHA256 to the approved fingerprint from connection identity evidence. Keep that approval local. No change to SQL Server roles or grants is part of this workflow.

For an authorized run, select that single database and check **Include owner-approved SQL Agent metadata for this run** in the dashboard. With the CLI, pass the global options --database <exact name> and --include-sql-agent before the command. The eligible dashboard modes are Metadata + Logic, Safe Profile and Full Read-Only. The checkbox starts clear and is cleared on submission. Leaving the option clear preserves ordinary discovery.

The separate SQL_AGENT_APPROVE_STATIC_LINEAGE option defaults to false. Enable it only for an owner-approved static lineage scope. Inspect the reason code under SQL Agent metadata in run details. Explicit approvals are required separately for any real SQL Agent validation. Clear DISCOVER_SQL_AGENT_JOBS in the protected configuration and restart the dashboard
to apply the change to future runs. Restarting keeps evidence already captured.


## Authenticated SQL Server transport

Use Microsoft ODBC Driver 18 for SQL Server or a supported Driver 17 build. Set
MSSQL_ENCRYPT=yes and MSSQL_TRUST_SERVER_CERTIFICATE=no. These are the defaults
when the settings are omitted. Replace older explicit insecure values in the
owner-managed local configuration. A malformed or insecure target configuration
blocks Test Connection and discovery before a job or run directory is created.

Set MSSQL_SERVER to the approved TCP hostname that matches the SQL Server
certificate. Use a hostname and configured port when the SQL Browser service
is unavailable or the owner requires an explicit port. A TCP named instance may
also be selected. For IP addresses, use a certificate identity that matches the
address as supported by the driver. Prefer the certificate's DNS name when
choosing an endpoint. The documented local compatibility choice is the same
verified TCP connection to a local SQL Server instance. LocalDB, shared-memory
endpoints and named pipes are outside this transport contract.

Before authorizing either school connection, the database owner should verify
the configured instance and reader, the SQL Server certificate's identity and
validity, and the trust chain on the machine and account that launch the tool.
After connecting, Test Connection and discovery confirm that the server
reports the exact configured database name before they collect other evidence.
If the tool reports `MSSQL_DATABASE_IDENTITY_MISMATCH`, verify the configured
database name and its casing with the server administrator.

The owner or administrator manages certificates and trust stores through normal
SQL Server and workstation procedures. Use the approved SQL Server name and
the correct client trust chain to resolve a certificate error. The tool never
installs certificates or changes SQL Server settings.

Dry Run checks the registered read-only SQL and shows the transport configuration
status without contacting SQL Server. READY_FOR_TEST means the transport
settings meet local syntax and policy checks. Test Connection is a live action
and requires its own authorization. MSSQL_TLS_CERTIFICATE_FAILED indicates a
recognized certificate failure. MSSQL_TLS_NEGOTIATION_FAILED indicates another
recognized TLS failure. MSSQL_CONNECTION_FAILED means the available diagnostic
did not identify a more specific cause. Driver availability, authentication
and timeout have separate codes. Review the owner-approved endpoint before any
later attempt.

[Microsoft ODBC connection configuration](https://learn.microsoft.com/en-us/sql/connect/odbc/configure-connections)
and [Microsoft SQL Server certificate trust guidance](https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/connect/error-message-when-you-connect).
