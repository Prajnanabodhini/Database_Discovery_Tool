# Prompt 20 — Separately authorized DB2 bounded validation

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [19_LIVE_DB1_READONLY_VALIDATION.md](19_LIVE_DB1_READONLY_VALIDATION.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-01, DB-04, DB-05, DB-07, DB-09, R-03  
**Primary inspection scope:** Approved real DB2 only; config/connection/mode stages/report outputs.  
**Mandatory acceptance:** Z01–Z10 (10 criteria)  
**Authorization:** Separate DB2 owner authorization including each bounded operation; no other database.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Repeat bounded validation on DB2 independently; do not infer DB2 approval from DB1. Produce a separate verified source for real cross-school comparison.

## Finding and evidence references

- **R-01:** Complete indirect read dependency proof (P1); Independent audit.
- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).
- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).
- **R-03:** Separate permission identity from absence proof (P2); Independent audit.

## Work instructions

- Confirm DB1 gate accepted, candidate unchanged, explicit DB2 owner authorization/mapping, window, verified least-privilege reader and authenticated TLS. Use private allowlist exactly DB2, never both DBs in one connection or SQL statement.
- Require separate scope for each planned DB2 operation, thresholds and timeouts, Agent default off; no reuse of previous exceptions or DB1 credentials assumptions. If authorization, reader or TLS incomplete, stop as BLOCKED.
- Run dry-run, approved identity/capability check then metadata with review, metadata+logic with review, bounded safe-profile with review. Stop after any unsafe/failed/unsupported condition; distinguish unknown/limited evidence from absence.
- Inspect actual discovery stages and configured mode, safety proof, row/profile, permission states, lifecycle, manifest/checksums, source integrity and no unauthorized reads. Do not request arbitrary external references or full-readonly to increase completeness.
- Keep new and old DB evidence private and immutable; no raw values or credentials in chat/Git, no auto export. Record sanitized run IDs, code revision, source identity fingerprints, actual metrics/limitations and owner acceptance.
- Validate distinct DB1/DB2 source identity before later comparison; don't guess school mapping. Any source conflict or incomplete gate stops Prompt 21.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| Z01 | Actual separate DB2 authorization, alias/mapping, operations and candidate recorded privately. | NOT_RUN |
| Z02 | Verified least-privilege reader and authenticated TLS; no historical exception inherited. | NOT_RUN |
| Z03 | Only DB2 allowlisted, Agent off absent separate approval; no combined DB access. | NOT_RUN |
| Z04 | Dry-run and authorized identity/capability checks verified. | NOT_RUN |
| Z05 | Metadata gate actual run and review with manifest/checksums. | NOT_RUN |
| Z06 | Metadata+logic gate actual run and review with bounded metadata scope. | NOT_RUN |
| Z07 | Safe-profile bounded actual run and review with read proof and field availability. | NOT_RUN |
| Z08 | Lifecycle, errors, scope/limits and cleanup recorded; no mutation/full-readonly. | NOT_RUN |
| Z09 | Verified DB2 evidence immutable/private and distinct source from DB1; no publication. | NOT_RUN |
| Z10 | Owner accepts DB2 gate and limitations; no comparison or export automatically started. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Stop at DB2 acceptance; blocked if missing prereqs.

Do not begin [21_REAL_OFFLINE_CROSS_SCHOOL_AND_HISTORY_SMOKE.md](21_REAL_OFFLINE_CROSS_SCHOOL_AND_HISTORY_SMOKE.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
