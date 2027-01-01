# Prompt 14 — Independent tests and finding-to-acceptance mapping

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [13_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md](13_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03  
**Primary inspection scope:** tests/, traceability ledger and existing test runner.  
**Mandatory acceptance:** T01–T10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Prove every remediation criterion with actual not-live test evidence and preserve original suite. Never downgrade a failing test, fake counts or replace meaningful negative coverage with a weaker assertion.

## Finding and evidence references

- **DB-01:** Guard file access across validation/use (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f).
- **DB-02:** Authenticate and authorize the local operator (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19).
- **DB-03:** Contain all run descendant reads (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886).
- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).
- **DB-06:** Spreadsheet-safe serialization contract (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).
- **DB-08:** Bound comparison resources and cached results (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd).
- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).
- **R-01:** Complete indirect read dependency proof (P1); Independent audit.
- **R-02:** Gate every comparison by positive evidence (P2); Independent audit.
- **R-03:** Separate permission identity from absence proof (P2); Independent audit.

## Work instructions

- Review all owning prompt test results and original v3.1.3 test traceability. Map each ID to actual test node(s), file, assertions, source control and output evidence; distinguish code review, mock verification, platform tests and live gates.
- Confirm every finding has safe red expectation on baseline or documented source-only reasoning and green on candidate; negative and valid positive case each. Use deterministic small-budget fixtures, no real credentials, private file reads, external endpoints, SQL execution or real load.
- Expand integration coverage to every entrypoint affected by shared guards, all Web routes and response formats, every publication policy, both and three-source pair intents, legacy denial, lifecycle and failure cleanup.
- Record exact test selection and counts, skips/xfails, subtests, platform limitations and no live marker selected. Reject new unconditional skip/xfail, assertion weakening, removed coverage or hidden failures without explicit review.
- Run focused tests with actual installed dependencies on authorized isolated environment; if unavailable, mark BLOCKED and document specific missing dependency. Do not install uncontrolled dependencies into school workstation.
- Add machine-verifiable traceability inventory ensuring every mandatory ID exists exactly once, references correct finding(s) and actual tests; preserve original 156 historical IDs and original checksum verification.
- Update report with per-finding closure recommendation (not scanner status), remaining scope and owner approvals. Do not close Daybreak finding or mark future gates PASS.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| T01 | All 12 findings have mapped red/green negative and positive tests or scoped documented static proof. | NOT_RUN |
| T02 | Every new implementation acceptance ID mapped to test or actual evidence artifact. | NOT_RUN |
| T03 | Original v3.1.3 tests and traceability preserved; no weakened assertions/hidden failures. | NOT_RUN |
| T04 | All affected entrypoints/outputs/permission/legacy/platform variants covered. | NOT_RUN |
| T05 | Actual targeted suite results include counts, skips, platform, command and exact source. | NOT_RUN |
| T06 | No live markers, database connections, private data, real workload or external calls. | NOT_RUN |
| T07 | Traceability integrity machine-checked; no duplicate/missing IDs. | NOT_RUN |
| T08 | Any skipped or blocked test has specific reason and planned independent validation. | NOT_RUN |
| T09 | Status ledger distinguishes planned, executed, pass/fail and scanner states. | NOT_RUN |
| T10 | No P0/P1/P2 open from targeted review. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Stop at targeted result; request acceptance before documentation.

Do not begin [15_VERSION_DOCUMENTATION_AND_CURRENT_STATUS.md](15_VERSION_DOCUMENTATION_AND_CURRENT_STATUS.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
