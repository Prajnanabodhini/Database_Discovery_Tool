# Prompt 16 - Independent export, report and comparison smoke

**Prerequisite:** 14 and 15 PASS; exact code candidate unchanged. **Acceptance:** V11-V17. **Suggested checkpoint:** `docs: record v3.1.2 publication and comparison smoke evidence` (sanitized report only, if authorized).

## Objective

Exercise real approved local manifested evidence without making any MSSQL connection. Confirm publication privacy, offline regeneration, comparison availability and source integrity end-to-end. Use synthetic fixtures for adversarial/canary checks; do not add artificial PII to actual database evidence.

## A. Explicit local Git export

Select approved completed manifested evidence from DB1 and DB2, with permission to process locally. Do not upload or commit exports. Record pre-operation source hashes (including manifests/checksums) and source inventory; use isolated/versioned destinations or documented collision behavior. Exercise default `exclude` + `mask_unknown_text` and `aggregate_only`; exercise `masked_only` only on synthetic evidence or explicitly approved local evidence. Test all four policy combinations offline with synthetic canaries. Verify no raw disallowed sample/profile value in any copied/generated representation, exact policy markers and audit output, omitted/regenerated sections, expected file set, checksums and independent verifier rejection of a tampered synthetic derivative. Do not publish even if audit passes without human review. Source bytes must be unchanged.

## B. Offline report regeneration

Use documented CLI and/or UI selected-run action for approved manifested run. Patch/monitor connection boundary to prove zero live SQL. Verify versioned new destination, no overwrite of source or previous regenerated report, required output/readability, source hash equality and own manifest/checksums. Regeneration is local evidence, not a Git-safe export. Verify report states partial/availability limitations accurately; it cannot fill missing evidence or refresh database state.

## C. Two-run comparison

Select two compatible approved manifested runs (same DB history or deliberate cross-DB structural comparison). Check run identity/mode/version/visibility, category availability, row totals, primary statuses, numeric deltas and definition diffs. Test incompatible mode/partial evidence using synthetic or approved metadata vs metadata+logic evidence; no fabricated added/removed events. Use explicit export only after confirming in-memory path creates no output. Check static HTML, CSV and JSON parity, filters, pagination, warnings and parseability. Do not infer business equivalence or cause.

## D. Three-run comparison

Select three chronologically meaningful compatible approved runs if available; otherwise use explicitly labeled synthetic fixture for interval edge cases and mark real three-run smoke BLOCKED until approved evidence exists. Verify A-B/B-C/A-C pair evidence and all status filters, added/removed/changed/reverted events, unavailable intervals, category/global/filtered totals and deltas. Test local output vs privacy-sanitized export differences conservatively. Verify static HTML contains evidence without scripts; CSV/JSON machine-readable. No source mutation or DB connection.

## E. Evidence acceptance

- Actual pre/post source hashes equal for all selections; no overwritten runtime artifacts.
- Every generated manifest/checksum set validates, policy counters reconcile and publication verifier is independent. Record sanitized counts/statuses, not data contents.
- No MSSQL connection during export/regeneration/comparison; no external query, no raw data copied to repository, no secrets in UI/logs/export diagnostics.
- If old run artifacts cannot prove privacy or comparable availability, omit/fail closed or show NOT_COMPARABLE; do not repair historical evidence in place. Record limitations and whether fresh authorized evidence is needed.

## Gate

All approved real smoke operations and mandatory synthetic adversarial cases pass. If real two/three-run evidence or export authorization unavailable, report blocked gate rather than using synthetic results as proof of real validation. STOP.
