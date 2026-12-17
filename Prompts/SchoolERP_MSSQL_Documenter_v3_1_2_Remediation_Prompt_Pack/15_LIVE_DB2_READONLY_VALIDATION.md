# Prompt 15 - Separately authorized DB2 read-only validation

**Prerequisite:** 14 PASS and 13 still valid for the same code candidate. **Acceptance:** V07-V10. **Suggested checkpoint:** `docs: record authorized DB2 v3.1.2 validation` (sanitized report only, if authorized).

## Authorization gate

Obtain explicit DB2 authorization independent of DB1. Confirm exact locally configured DB2, approved least-privilege reader, permitted modes, safe window, thresholds and evidence handling. Do not infer authorization from DB1 or configuration. If not available, report BLOCKED. Never ask for password in chat or expose credentials. No DB1 connection or concurrent discovery under this prompt.

## Required execution

Perform the same ordered steps, safety checks, stopping conditions and evidence requirements as Prompt 14, but for DB2 only: dry-run -> test-connection -> metadata and review -> metadata+logic and review -> authorized safe-profile and review -> independent local evidence audit and optional explicitly approved local Git-export audit. Do not exceed authorized thresholds or run full-readonly. Do not alter DB2 or create fixtures. Do not trigger actual remote dependencies.

## Additional DB2 checks

- Verify selected database identity and allowlist before connection; separate DB2 root, run IDs, configuration and manifests. No reuse of DB1 connection, stale in-memory metadata, sample classification, cache or evidence paths. Confirm DB1 canonical evidence remains unchanged.
- Check schema/version/visibility differences are truthfully recorded. Do not normalize different school schemas into false equivalence. Confirm same dependency and export safety policies apply even if object names/types differ.
- Compare coverage/warnings at summary level only; comparison of actual approved run evidence happens offline in Prompt 16. No cross-database SQL join or external traversal. Keep runtime evidence local and ignored.
- Capture actual run status, warnings, mode, effective policy, privacy checks, checksums, candidate SHA and explicit limitations. Absent unsafe objects are NOT EXERCISED LIVE, not PASS for that live branch.

## Gate

DB2 authorized ordered sequence and evidence audit pass with explained/accepted limitations; DB1 untouched; no failed mandatory stage, unsafe query, external connection, sensitive leak or runtime evidence commit. Any failure blocks further progression until repaired and revalidated. STOP.
