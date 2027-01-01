# Prompt 13 — Cross-domain integration and migration-free readers

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [12_COMPARISON_RESOURCE_AND_WORKER_BUDGETS.md](12_COMPARISON_RESOURCE_AND_WORKER_BUDGETS.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03  
**Primary inspection scope:** Real entrypoints, all modified domain modules, schemas, publication/loader/UI/worker and tests.  
**Mandatory acceptance:** I01–I11 (11 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Integrate the fixed boundaries without bypasses, broken expected workflows or historical evidence mutation. Ensure a safe default end-to-end experience for new runs and conservative read-only legacy handling.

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

- Model actual producer/consumer contracts and versions: local authentication, configured target/TLS/Agent scope, read proof, file admission, lifecycle, canonical CSV encoding, share-safe publication, source identity availability, definition fingerprint, comparison worker bounds and result export. Identify interdependencies or accidental alternate paths; consolidate, don't duplicate policy.
- Exercise CLI, launcher, direct API, Web production-like app, job manager, worker, offline regeneration and Git export with synthetic guarded settings. Operator authentication must precede authority access; final SQL proof must precede mocked driver; source validation precedes any read/export.
- Maintain existing four discovery modes within policy and separate flags; no new live mode, arbitrary query or remote service. Validate disabled Agent and secure TLS defaults do not produce misleading coverage metrics, and legacy reader cannot claim unsupported exact values/absence.
- Verify source immutability, path handles and secure temp cleanup, publication atomicity, private cache/result ownership, exported summaries/manifest/checksums, exact sanitized field semantics. Keep no untracked private data in repo.
- Create compatibility matrix for v3.1.2/v3.1.3/local current vs v3.1.4 new output, legacy sanitized export, partial/stopped run, unknown schema, wrong contract and malformed source. No in-place migration or automatic reproduction of old private artifacts.
- Confirm positive workflow including authenticated normal safe browse, metadata-only simulated successful run, partial data mode, safe local comparison, approved reviewed synthetic export and gated regeneration. Exercise negative path per finding across combined boundaries.
- Document unresolved design/OS choices, owner decisions, actual effect on operators, and precise retest scope; any unresolved P1/P2 blocks gate.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| I01 | All 12 findings have integrated cross-domain owner/consumer trace. | NOT_RUN |
| I02 | New and legacy schema compatibility matrix truthful with no in-place upgrade. | NOT_RUN |
| I03 | CLI/launcher/Web and direct paths pass auth/scope/proof/containment before work. | NOT_RUN |
| I04 | Secure defaults, Agent-disabled state and TLS failure propagate correctly. | NOT_RUN |
| I05 | Source artifact integrity and publication independent verifier match current encoding/contract. | NOT_RUN |
| I06 | Comparison admission/bounds and results honor operator authorization and availability. | NOT_RUN |
| I07 | Actual synthetic positive read/browse/compare/regenerate/export workflows pass. | NOT_RUN |
| I08 | Negative mixed-domain cases deny before mocked DB/file/work boundary and log no canary. | NOT_RUN |
| I09 | Prior historical prompt and run sources hashes unchanged. | NOT_RUN |
| I10 | No uncontrolled surface or runtime root created. | NOT_RUN |
| I11 | No unresolved P0/P1/P2 from integration; deviations explicitly reported. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Complete integration matrix and source/test inventory; stop.

Do not begin [14_TARGETED_REGRESSION_AND_TRACEABILITY.md](14_TARGETED_REGRESSION_AND_TRACEABILITY.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
