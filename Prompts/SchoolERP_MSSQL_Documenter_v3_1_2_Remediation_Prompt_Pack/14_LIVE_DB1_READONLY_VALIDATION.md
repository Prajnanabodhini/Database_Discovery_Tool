# Prompt 14 - Separately authorized DB1 read-only validation

**Prerequisite:** 13 PASS on exact code candidate, no open safety findings. **Acceptance:** V01-V06. **Suggested checkpoint:** `docs: record authorized DB1 v3.1.2 validation` (sanitized report only, if authorized).

## Authorization gate (mandatory)

Do not open any live connection unless the owner explicitly authorizes DB1, confirms its exact configured target locally, approved reader permissions, safe execution window, permitted modes, thresholds/timeouts and evidence handling. Existing credentials/configuration, prior runs, previous prompt approval or Git permission are not authorization. Never request credentials in chat. DB2 is not authorized by this prompt. If unavailable, mark BLOCKED and stop. Do not change production schema, data, users, permissions, settings or jobs. Do not create fixture tables or external data sources.

## Sequence (DB1 only)

1. Verify exact candidate SHA, green CI, local configuration allowlist and effective mode policy with sensitive values suppressed. Confirm isolated output/export roots and available disk space. Confirm least-privilege reader and operational window with operator; `ApplicationIntent=ReadOnly` alone does not enforce permissions. Do not use elevated account or alter permissions to make metadata available.
2. Dry-run (offline) and review all registered SQL/policy; confirm no connection. Then authorized test-connection; verify selected identity and sanitized capability evidence. Stop on mismatch or abnormal behavior.
3. Run `metadata` only; inspect manifest, checksums, support/visibility statuses, expected stages and no table/view scans. Review structural coverage and inaccessible catalogues. Obtain operator acceptance before continuing if a warning changes the risk/coverage.
4. Run `metadata+logic`; inspect static programmable definitions, dependency closure, external/opaque flags, SQL Agent metadata and no invocation. No external system traversal. No user-data scans. Review evidence before advancing.
5. Run `safe-profile` only if explicitly included in authorization and safety checks passed. Check bounded query and resource policies; sample/relationship/profile coverage, native extrema status, indirect-read eligibility and correct skip reasons; no unsafe read or external traversal. Do not synthesize a live external dependency to exercise a deny path. If a relevant unsafe object is absent, record NOT PRESENT/NOT EXERCISED LIVE and rely on offline synthetic regression; do not claim live branch tested. Stop for excessive load, timeout escalation, unexpected access or data leakage. Cancellation may only take effect at defined boundaries.
6. Independently audit local evidence (private) and verify manifest/checksums, run status and coverage. Inspect privacy and derivative report handling with safe local checks; do not print data values. If separately authorized to create a local Git export, run both approved policies using only permitted evidence and verify entire staged result; no publication or commit. Otherwise defer export to Prompt 16.
7. Record counts, mode, sanitized DB alias, run IDs (if approved), warnings, candidate SHA, effective thresholds, audit outcome and read-only/zero-external evidence. Do not include server/login/password, identifiable students/staff or raw queries containing sensitive data. Report actual limitations and whether native extrema were meaningfully exercised.

## Forbidden

No DB2, no full-readonly (unless a distinct future owner authorization and separate review; not required by this pack), no external-system query, no SQL Agent execution, no stored program invocation, no DML/DDL/admin/fixture creation, no data publishing, no runtime evidence committed. Never increase thresholds to force a PASS.

## Gate

DB1 authorized sequence passed with only explained/accepted contained limitations; no failed mandatory stage, unsafe query, source mutation or privacy violation. If blocked/failed, stop and report; no DB2. STOP.
