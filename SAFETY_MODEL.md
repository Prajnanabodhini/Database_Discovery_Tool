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

- The Flask server binds only to an explicit loopback host; non-loopback configuration is rejected.
- State-changing requests require a session CSRF token and same-origin browser context.
- The API exposes a fixed action allowlist. It has no arbitrary SQL, Python, process, or shell endpoint.
- Only one controlled job may run at a time. Cancellation is observed at stage boundaries so partial evidence can be finalized with a `CANCELLED` status.
- Output and Git-export paths are resolved beneath configured roots. Absolute paths, traversal, and symlink escapes are rejected.
- Logs and configuration responses are redacted. Generated samples use the v2 masking rules.
- Comparison is read-only. Files are created only for an explicit export request.
- Git handoff is never automatic. An explicit action builds temporary publication staging from positively contracted CSV fields, policy-transformed profiles/samples, and regenerated publication summaries. Arbitrary documents, SQL, errors, definitions, comparison output, and report regenerations are not trusted merely because of their extension.
- The independent publication verifier checks every staged path, schema, rendered publication document, manifest entry, checksum, omission count, and source-tree preservation hash before atomic finalization. Human approval is still required: structural names, aggregates, and pseudonyms retain residual disclosure risk, and the tool does not claim absolute de-identification.
- Under `masked_only`, local sensitivity labels never authorize raw publication. Every nonempty sample cell is independently redacted or given a per-export `[PUBMASK:…]` token; malformed CSVs, duplicate headers, and row-width mismatches fail closed. Existing local mask-like text is rewrapped rather than trusted as provenance.

### Sample persistence review

Driver-returned sample rows remain in memory until `sanitize_sample_rows` classifies and
masks them; only the returned sanitized rows are written to the local sample CSV and
object-document data model. Query failures and timeouts persist an empty sample with a
truthful status rather than partially returned raw rows. Final sensitivity reconciliation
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

The `0.3.3` implementation performs this reconciliation before writing the final
sensitivity catalogue and before the independent evidence audit. This is covered by
an offline regression that starts with an `Unknown` raw profile value and applies a
later sample-based PII classification. Historical failed evidence is not repaired in
place and remains ineligible for export.

## Known boundary

The application guard controls only SQL issued by this application. It cannot repair an over-privileged database login, prevent another program from using those credentials, or guarantee that a large read query has negligible production impact.

The publication verifier likewise proves only conformance to the recorded positive
contract and actual staged bytes. It cannot prove absolute anonymity. Publication
contract `3` and `typed-profile-v1` require coherent authoritative identity, final
classification, SQL/base type, native semantics, serializer, status and range/precision
evidence, plus a complete lifecycle, exact source manifest and checksum inventory.
Missing, stale, malformed, ambiguous, conflicting and unproved legacy values are masked,
withheld or rejected. Local canonical evidence and a Git-export derivative remain
separate trust domains, and human review is mandatory.

## Connection resource lifecycle

Every driver-returned connection enters cleanup protection before query-timeout setup or any cursor operation. Exit always attempts rollback and then attempts close exactly once, including normal completion, setup failure, query failure, cancellation, and interrupts. A rollback failure cannot prevent the close attempt. The tool never commits, retries discovery automatically, or opens a replacement connection as cleanup.

When an operation or setup error already exists, that primary exception is retained and sanitized rollback/close diagnostics are attached as secondary evidence. Cleanup-only failure makes the operation fail; it is never reported as a clean completion. CLI, inventory, full discovery, and Web job boundaries redact configured server, user, password, and connection-string password material before reporting diagnostics.
