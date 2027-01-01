# Prompt 19 — Separately authorized DB1 bounded validation

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [18_DAYBREAK_EXACT_CANDIDATE_RESCAN.md](18_DAYBREAK_EXACT_CANDIDATE_RESCAN.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-01, DB-04, DB-05, DB-07, DB-09, R-03  
**Primary inspection scope:** Approved real DB1 only; config/connection/mode stages/report outputs.  
**Mandatory acceptance:** V01–V10 (10 criteria)  
**Authorization:** Separate DB1 owner authorization including each bounded operation; no other database.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Validate DB1 privately under explicit, separate, bounded owner authorization against the exact candidate. No actual database operation is authorized by this prompt pack itself.

## Finding and evidence references

- **R-01:** Complete indirect read dependency proof (P1); Independent audit.
- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).
- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).
- **R-03:** Separate permission identity from absence proof (P2); Independent audit.

## Work instructions

- Verify 17/18 approvals and exact candidate, owner-confirmed DB1 alias/school mapping (keep real identifiers private), test window, dedicated verified least-privilege reader, authenticated TLS and certificate chain, permitted operation list and finite row/sample/time thresholds. Prior v3.1.3 exceptions are not permission for v3.1.4; stop if unavailable.
- Use a private local .env/config with exactly DB1 allowlisted. Do not display/copy credentials, server name, SID, raw values or actual evidence. Confirm Agent discovery disabled; separate system metadata approval is required if specifically requested, and only after supported scope verified.
- Run offline dry-run first; owner accepts before bounded connection identity/capability check. Confirm selected DB, TLS, least privilege and supported catalogues; if permissions limited, record truthful availability and do not infer absence.
- Only with separately documented per-operation approvals, run metadata, review result; metadata+logic, review; bounded safe-profile, review. Use explicit thresholds, sampling policy and cancellation; no full-readonly, write, stored job/program execution or unauthorized system/other DB access.
- Inspect lifecycle, actual read-only query inventory and safety skips, manifest/checksum completeness, errors, profile evidence/typed provenance, no unproved computed dependency eligibility, source identity and coverage. If a step fails, stop and retain evidence privately, no silent fallback/downgrade or extra DB connection.
- Preserve original v3.1.3 data; write new evidence only under approved private run roots. Verify no Git/export/publication; capture only sanitized operation summary, artifact hashes, bounded timings, run IDs/aliases, exact source revision and acceptance evidence. Do not put raw school data or approval transcript in repository.
- Explicitly record DB1 owner review before DB2 authorization; repeat affected checks if candidate changes.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| V01 | Separate DB1 owner authorization, exact alias/mapping, candidate and each approved operation recorded privately. | NOT_RUN |
| V02 | Verified dedicated reader and TLS/certificate prerequisites; no reused historical exception. | NOT_RUN |
| V03 | Exactly DB1 scope and system Agent default disabled or separately authorized. | NOT_RUN |
| V04 | Dry-run/identity stage approval and actual safe capability evidence verified. | NOT_RUN |
| V05 | Metadata bounded run completed and reviewed; manifests/checksums verified. | NOT_RUN |
| V06 | Metadata+logic bounded run completed and reviewed, no unauthorized Agent/other DB read. | NOT_RUN |
| V07 | Safe-profile bounded run completed and reviewed with proof skips and truthful limitations. | NOT_RUN |
| V08 | Actual lifecycle/query/row/time bounds and cleanup documented; no full-readonly or mutation. | NOT_RUN |
| V09 | Private evidence preserved and no Git publication; sanitized summary and owner acceptance recorded. | NOT_RUN |
| V10 | No P0/P1/P2, no unapproved operation; DB2 not started. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Stop at DB1 owner acceptance. If approvals or prerequisites absent, BLOCKED, not PASS.

Do not begin [20_LIVE_DB2_READONLY_VALIDATION.md](20_LIVE_DB2_READONLY_VALIDATION.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
