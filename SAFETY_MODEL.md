# Safety Model

## Invariants

1. Only explicitly registered, project-owned, read-only SQL is eligible for execution.
2. Every statement is validated immediately before execution, not only at registration time.
3. Accepted statements must be a single `SELECT` or `WITH ... SELECT` query.
4. DML, DDL, administrative commands, procedure/function/job execution, `SELECT INTO`, sequence advancement, transaction control, and external pass-through queries are rejected.
5. Database names come only from explicit configuration or `--database`; the application never scans all server databases.
6. Stored procedures, functions, triggers, and jobs are never executed for discovery. Later stages may inspect their catalog metadata and definitions only.
7. Credentials remain in process environment or a local ignored `.env`. Diagnostics use a redacted configuration view.
8. Timeouts and profiling thresholds are mandatory for live work. Read-only does not imply low resource usage.

## Fail-closed behavior

An unknown, empty, multi-statement, unparsable, or suspicious query is denied. Comments and string literals are removed before token checks so forbidden operations cannot be hidden in comments and harmless words inside string literals do not cause false permission. A rejected query raises `UnsafeSqlError` before any cursor receives it.

## Layered controls

- Use a dedicated SQL login or Windows identity with only the required reader permissions.
- Verify the exact configured server/database identity and the intended DB1/DB2 alias
  privately before connecting. `ApplicationIntent=ReadOnly` is defense in depth, not a
  SQL Server permission boundary or an authorization to run.
- Run `dry-run` and offline tests before `test-connection`.
- Start live discovery in metadata mode.
- Keep masking enabled before any sample-data stage.
- Stop immediately if generated SQL is unexpected or write-capable.

## Physical data-read proof

Metadata visibility and data-read eligibility are separate. Before any sampler,
profile/count or relationship query reaches the driver, the requested root object and
physical-column projection must be present in complete local catalogues and every
transitive computed/view/UDF dependency must resolve safely. Missing or mismatched
roots, ambiguous/unresolved minor IDs, incomplete catalogues, RLS, external or remote
leaves, unsafe CLR/opaque dependencies, cycles beyond the traversal budget and other
unproved paths fail closed. The denial is recorded; it is not converted into an empty
observation. A proved direct physical projection may remain eligible when an unrelated
computed expression is unsafe.

## Web control plane

- The dashboard binds to loopback and accepts requests for its unique per-launch localhost address only.
  Its host-only cookie belongs to that browser host. The launcher sends the code only to its interactive
  OS console and the sign-in form submits it in the request body. The code is scoped to one launch and
  expires after eight hours.
- This is a single-operator workstation model. It trusts the launching OS account, its browser and
  administrators. Other local accounts and processes without that console access have no dashboard
  authority. A compromised launch account or administrator is outside the dashboard trust boundary.
- Private routes require the active server-side operator session. Sign-in rotates the session and its
  CSRF token. Sign-out, replacement, 30 minutes of inactivity or eight hours after sign-in revoke
  browser access. The single launch operator can recover the current authorized job. Comparison results
  are accessible only through the session that created them.
- State-changing requests require a session CSRF token and same-origin browser context.
- The API exposes a fixed action allowlist. It has no arbitrary SQL, Python, process, or shell endpoint.
- Only one controlled job may run at a time. Cancellation is observed at stage boundaries so partial evidence can be finalized with a `CANCELLED` status.
- Dashboard evidence readers use verified ordinary file handles below the configured output or Git-export root.
  Readers reject ambiguous names, links, reparse points and multiply linked files. Preview, raw and download
  consume a private copy of the checked file bytes.
- CSV previews show logical data in HTML. CSV raw view and download serialize a
  versioned spreadsheet presentation from guarded bytes. Comparison exports and Git
  handoffs use the same presentation. Canonical files remain private machine evidence.
  The Git verifier checks encoded headers, row widths, and values independently before
  making a handoff available. Encoding preserves recoverable text and provides no
  confidentiality. The publication policy applies before serialization.
- Comparison, offline report regeneration and publication independently capture the run through the same guard.
  A declared inventory and checksums must match the captured files before work proceeds. Older runs without
  either proof are identified as legacy and unverified. Publication requires complete inventory evidence.
  These operations recheck the source before delivering results or making a derivative available.
- Logs and configuration responses are redacted. Generated samples use the v2 masking rules.
- Comparison is read-only. Files are created only for an explicit export request.
- Git handoff is never automatic. An explicit action builds temporary publication staging from positively contracted CSV fields, policy-transformed profiles/samples, and regenerated publication summaries. Arbitrary documents, SQL, errors, definitions, comparison output, and report regenerations are not trusted merely because of their extension.
- The independent publication verifier checks every staged path, schema, rendered publication document, manifest entry, checksum, omission count, and source-tree preservation hash before atomic finalization. Human approval is still required: structural names, aggregates, and pseudonyms retain residual disclosure risk, and the tool does not claim absolute de-identification.
- Under `masked_only`, local sensitivity labels never authorize raw publication. Every nonempty sample cell is independently redacted or given a per-export `[PUBMASK:…]` token; malformed CSVs, duplicate headers, and row-width mismatches fail closed. Existing local mask-like text is rewrapped rather than trusted as provenance.

### Sample persistence review

Driver-returned sample rows remain in memory until `sanitize_sample_rows` classifies and
masks them; only the returned sanitized rows are written to the local sample CSV and
object-document data model. Query failures and timeouts persist an empty sample with a
truthful status. Ambiguous projection headers and mismatched cursor headers or widths
record a reason and leave no sample payload. Final sensitivity reconciliation
can strengthen and rewrite earlier local profile evidence before the run audit. Cancelled,
partial, or otherwise unaudited local runs are diagnostic evidence only and are not
publication-safe. This review found no direct write of a value already classified as
sensitive before the masking boundary; unknown local content still receives no
publication authorization and is independently transformed or excluded during Git export.

## Classification reconciliation gate

Sampling can discover a stronger sensitivity signal than names, metadata, or earlier
profile extrema did. The final catalogue classification must therefore be reconciled
against every persisted profile and sample value. If any earlier value is not masked
for the final category, the evidence audit fails closed. Such a run remains local
diagnostic evidence: do not browse its raw sensitive fields unnecessarily, do not
share it, and do not Git-export it. Repair the pipeline and create a fresh run rather
than editing canonical evidence in place.

The v3.1.4 candidate (package `0.3.4`) performs this reconciliation before writing the final
sensitivity catalogue and before the independent evidence audit. This is covered by
an offline regression that starts with an `Unknown` raw profile value and applies a
later sample-based PII classification. Historical failed evidence is not repaired in
place and remains ineligible for export.

## Known boundary

The application guard controls only SQL issued by this application. It cannot repair an over-privileged database login, prevent another program from using those credentials, or guarantee that a large read query has negligible production impact.

Publication contract `5` and `typed-profile-v2` withhold all extrema and
distribution labels by default. A masking export can retain an exact value only when
non-sensitive classification, authoritative SQL type and native producer evidence,
and an independent review of the exact field all agree. The review is bound to the
verified source manifest and checksum inventory. Sensitive and credential rules
take precedence. The verifier reparses staged bytes and checks retained value fields
against the independently verified source. Human review is required before sharing.

### Comparison coverage scope

Comparison requires the verified source-local query and identity inventory before
reporting a structural absence. The permission observations, principal fingerprint,
source identity, category coverage, and capture times serve separate purposes.
The fixed connection query records a scalar effective-owner-context observation.
It never switches execution context. The application continues using its configured
read-only query flow for all operators. Microsoft describes the dbo database-user
visibility and the general rules for metadata visibility in its engine documentation.
[Database Engine principals](https://learn.microsoft.com/en-us/sql/relational-databases/security/authentication-access/principals-database-engine) ? [Metadata visibility](https://learn.microsoft.com/en-us/sql/relational-databases/security/metadata-visibility-configuration)

## Connection resource lifecycle

Every driver-returned connection enters cleanup protection before query-timeout setup or any cursor operation. Exit always attempts rollback and then attempts close exactly once, including normal completion, setup failure, query failure, cancellation, and interrupts. A rollback failure cannot prevent the close attempt. The tool never commits, retries discovery automatically, or opens a replacement connection as cleanup.

When an operation or setup error already exists, that primary exception is retained and sanitized rollback/close diagnostics are attached as secondary evidence. Cleanup-only failure makes the operation fail; it is never reported as a clean completion. CLI, inventory, full discovery, and Web job boundaries redact configured server, user, password, and connection-string password material before reporting diagnostics.

## SQL Agent execution boundary

Agent discovery requires an owner-enabled setting, one selected application database matching SQL_AGENT_APPROVED_DATABASE exactly, a matching approved principal SID fingerprint and explicit run-local intent. The cursor first confirms the current database, principal, engine edition and product major version on the existing connection. The supported scope is SQL Server 2016 or newer with engine editions 2 or 3, and Managed Instance with edition 8. Unknown capability information fails closed.

The optional permission probe uses HAS_DBACCESS and effective object SELECT permission checks for msdb.dbo.sysjobs and msdb.dbo.sysjobsteps. It runs after the scope and engine checks and before any Agent table read. The registered data SELECT joins only those two tables, binds the exact step database name as a parameter and uses a binary comparison. Its public inputs are job UUID, enabled bit, step number, subsystem and SHA-256 digest. The additional internal command column is returned only for approved static lineage, T-SQL and a 32 KiB bound. The query returns at most 1,001 rows and publishes no catalogue from a result above 1,000. Ordinary cursor execution rejects multipart cross-database targets. msdb is reserved for this capability and cannot be selected as an application target.

Agent catalogue checks provide no authority to execute jobs, stored programs, administrative statements or writes. A driver failure after a successful permission check can occur if permissions or server state change. Driver diagnostic text stays out of Agent evidence. The tool does not request additional grants.


## Authenticated MSSQL connections

All owned connection paths use the same configuration validation and ODBC
builder. The builder selects Microsoft ODBC Driver 17 or 18, a TCP endpoint,
Encrypt=yes and TrustServerCertificate=no. Host aliases, named instances,
network addresses and local instances must pass the same policy. Windows
integrated authentication and SQL authentication keep their existing
credential paths. The operator-facing configuration always redacts the SQL
endpoint and credentials, including when an old SANITIZE_SERVER_NAME setting
requests disclosure.

Insecure or unsupported configuration is rejected before live job submission,
run-directory reservation or driver acquisition. The application attempts
acquisition once and disables ODBC idle reconnection with ConnectRetryCount=0.
It reports stable reason codes for acquisition, cursor setup, Test Connection
and cleanup failures. It discards the native diagnostics from those boundaries.
A connection still has the configured timeout and autocommit disabled. Each
acquired connection goes through rollback and close once. The primary operation
failure takes precedence over cleanup diagnostics.

An offline transport policy result gives no evidence of installed-driver
availability, actual server identity, certificate validity, trust or negotiated
TLS. These facts remain part of separately authorized validation.

[Microsoft ODBC encryption options](https://learn.microsoft.com/en-us/sql/connect/odbc/dsn-connection-string-attribute#encrypt)
and [Microsoft ODBC connection resiliency](https://learn.microsoft.com/en-us/sql/connect/odbc/connection-resiliency).


## Run-local proof for generated data reads

A read requires an exact local root with a positive object ID and either an
explicit projection or an enabled physical COUNT_BIG(*) request. Proof uses
the actually executed catalogue queries and the selected database's observed
VIEW DEFINITION capability. Empty catalogues need a valid returned schema
and a completed query. Run-input rows and a stage success label alone cannot
authorize a read.

The traversal checks catalogue identities, column counts, exact minor IDs,
computed-column flags and definitions, and native dependency attribution.
A synonym is resolved within the selected database. Minor IDs do not carry
through a synonym. An indirect table with unknown projection must prove all
its reachable computed expressions. The same checks cover direct references
where the target minor ID is missing. Enabled or unknown RLS, external and
CLR objects, stale or contradictory identities, unresolved or other-database
targets, cycles, more than 64 levels, or exhausted traversal budgets deny the
read. Direct physical projections and configured physical counts can still
exclude computed expressions from evaluation.

The execution boundary rebuilds the expected SQL from each run-local proof
and the active mode limits. This covers bounded samples, column profiles,
low-cardinality distributions, exact row counts and both relationship join
operands. The cursor then applies the read-only and selected-database SQL
guards. The fixed linked-server metadata query only reads the local system
catalogue.

This is catalogue proof under the visibility available on the existing
connection. The tool does not acquire schema-change locks for the length
of the run. The owner should verify current permissions and avoid concurrent
schema changes during separately authorized live validation.

[SQL Server dependency catalogue and permissions](https://learn.microsoft.com/en-us/sql/relational-databases/system-catalog-views/sys-sql-expression-dependencies-transact-sql)
and [SQL Server metadata visibility](https://learn.microsoft.com/en-us/sql/relational-databases/security/metadata-visibility-configuration).

### Comparison resource isolation

The local comparison slot is shared by compare requests, direct comparison
entry points and exports. Windows uses a named mutex scoped to the OS account.
Linux uses a nonblocking, per-user file lock. Concurrent requests receive
immediate backpressure. The direct Python interface uses the same input and
expansion budgets in its own process. Dashboard comparisons run inside a
disposable Python process with an enforced operating-system memory limit.

The Windows worker waits for the parent to assign its Job. The Job permits one
process and terminates it if the Job closes. Linux workers use address-space,
CPU and file-size limits plus an isolated process group. A host that cannot
enforce the worker limits fails the operation. The launcher uses the trusted
interpreter and installed source, and discards stdout and stderr. Transfer files
live in a private temporary directory. The parent bounds and validates the
handoff before accepting it. A deadline or revocation terminates the active
worker and removes the temporary files.
