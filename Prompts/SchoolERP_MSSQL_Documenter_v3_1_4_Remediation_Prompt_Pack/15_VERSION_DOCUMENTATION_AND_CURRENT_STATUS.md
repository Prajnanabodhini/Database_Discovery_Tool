# Prompt 15 — Version, operator/security contract and historical integrity

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [14_TARGETED_REGRESSION_AND_TRACEABILITY.md](14_TARGETED_REGRESSION_AND_TRACEABILITY.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** D-01, DB-02, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09  
**Primary inspection scope:** pyproject.toml, __init__, launcher, CLI/Web labels, .env.example, README, OPERATOR_RUN_GUIDE, SAFETY_MODEL, RUNTIME_OUTPUT_CONTRACT, Prompts/README, .gitattributes.  
**Mandatory acceptance:** D01–D09 (9 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Make the new v3.1.4 candidate and security behavior understandable; reconcile old freeze status without editing historic evidence. Version only after implementation is complete enough for testing.

## Finding and evidence references

- **D-01:** Reconcile current status without rewriting history (DOC); Independent audit.
- **DB-02:** Authenticate and authorize the local operator (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19).
- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).
- **DB-06:** Spreadsheet-safe serialization contract (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).
- **DB-08:** Bound comparison resources and cached results (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd).
- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).

## Work instructions

- Set only agreed public product version v3.1.4 and package 0.3.4 consistently in actual version holders, project metadata, installed package/CLI/Web display and launcher. Do not mislabel v3.1.3 runs or change their scheme/version.
- Update current operator docs: secure local dashboard auth and session, TLS prerequisites, explicit Agent opt-in, secure evidence access, publication default-deny/allowlist, spreadsheet-safe encoding, comparison availability and resource limits, legacy/unavailable behavior and safe setup.
- Add a clearly dated current status section and pointer to a new candidate ledger; preserve v3.1.3 historical report body, formal owner exception/approval and evidence fingerprints. Do not replace historical freeze verdict with a claim it never existed.
- Add new prompt pack separately, preserve byte-level line ending checksum policy (review .gitattributes so Windows does not change immutable pack); old packs untouched. Machine-check all pack hash entries.
- Document exact configuration migration/compatibility impacts and owner decisions; fail closed on unsafe existing settings, no hidden changes to real .env, database privileges, certificates, server policy or private evidence.
- Document approval gates, freeze criteria, scanner run and no automatic publication, private retention. Avoid claiming implementation frozen, deployment or scan closure before gates.
- Verify paths/links/help/doc statements against actual commands and code. No decorative status claims; ensure source/test/doc changed-path inventory complete.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| D01 | Version project/package/CLI/launcher/Web set consistently to approved target. | NOT_RUN |
| D02 | Current README/status pointer clearly differentiates candidate from historical freeze. | NOT_RUN |
| D03 | Historical v3.1.3 reports/ledger/pack hashes preserved. | NOT_RUN |
| D04 | Security and operator docs match actual auth/TLS/Agent/CSV/publication/budget behavior. | NOT_RUN |
| D05 | Compatibility/config migration instructions conservative, no real config changed. | NOT_RUN |
| D06 | New packet byte hashes and line-ending contract verified on both authoritative and intended checkout. | NOT_RUN |
| D07 | Output scheme and legacy behavior documented accurately; no hidden migration. | NOT_RUN |
| D08 | Help/version and docs commands verified without DB connection. | NOT_RUN |
| D09 | D-01 reconciled in new current ledger and no false release approval claimed. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Submit documentation diff and version sanity, stop.

Do not begin [16_FULL_OFFLINE_INDEPENDENT_REAUDIT.md](16_FULL_OFFLINE_INDEPENDENT_REAUDIT.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
