# Owner approval template — private record; never commit credentials or approval transcripts

Use one record per gate/operation. This template is not authorization. Obtain explicit owner confirmation before acting; do not auto-populate answers.

## Identity and scope
- Owner / authorized operator: [private reference, not actual credential]
- Date/time / timezone:
- Repository, branch, exact SHA and tree:
- Requested gate or operation:
- Purpose and expected private outcome:
- Permitted actions and limits:
- Explicitly excluded actions:
- Approval decision: APPROVED / DENIED / BLOCKED
- Approval reference (private), expiration/window, designated operator:
- Source/evidence retention / destination:
- Stop conditions and retest/revocation rule:

## Git and Daybreak (separate decisions)
- Permitted Git target/action (branch/create commit/push/PR/merge/tag/release individually):
- Exact candidate and permitted CI:
- Explicit Daybreak scan authorization (may consume allowance), exact revision and service:
- Authorized scan setting/model if requested; no scan status update unless separately approved:
- Individual finding status update (only if explicitly requested, ID and reason, readback):

## DB1 or DB2 (separate, one DB only)
- Private alias (DB1 or DB2), owner-confirmed school mapping:
- Allowed database and identity/reader confirmation:
- Verify dedicated least privilege and TLS with certificate validation; do not reuse historical exceptions:
- Bounded maintenance window, max operation runtime, query timeout, sample rows, profile/row thresholds, allowed mode/operation:
- Explicit separate authorization per operation: dry-run (offline), connection/capability, metadata, metadata+logic, bounded safe-profile.
- Agent system catalog scope: disabled unless explicitly separately authorized; record exact optional metadata capability if approved.
- No full-readonly live, arbitrary SQL, mutation, multi-DB operation or private export by default.
- Cancellation and safety reviewer:
- Evidence private roots and sanitized report scope:
- Approval and result references for each checkpoint:

## Private comparison / export / regeneration
- Specific verified source run aliases, exact manifest and checksums/fingerprint:
- Scope: distinct source offline / same-source history / 3-run comparison / regeneration / guarded private derivative (each separate)
- Resource/time bounds, destination and retention:
- Policy selections and separately reviewed exact-value publication allowlist (default none):
- Source immutability verification; no external disclosure:
- Owner accepts only after actual review:

## Freeze/release
- Exact final candidate and merged SHA/CI/Daybreak evidence, all acceptance rows and findings:
- Unresolved limitations, exceptions, risks:
- Decision: READY_FOR_OWNER_FREEZE_DECISION / HOLD / BLOCKED
- Separate owner freeze approval and separate Git merge/tag/release/deploy authorization:
