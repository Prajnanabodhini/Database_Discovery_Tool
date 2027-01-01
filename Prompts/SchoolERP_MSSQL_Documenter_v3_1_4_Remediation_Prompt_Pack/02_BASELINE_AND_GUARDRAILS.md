# Prompt 02 — Exact baseline, inventories and safe red fixtures

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [01_MASTER_REMEDIATION_PROMPT.md](01_MASTER_REMEDIATION_PROMPT.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03, D-01  
**Primary inspection scope:** Git history, actual worktree, prompt inventory, offline tests, source contracts.  
**Mandatory acceptance:** B01–B10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Establish a real current baseline. Verify ancestry against the audited main, avoid destructive local operations, and create safe, deterministic negative fixtures that make the shortcomings measurable without invoking real private operations.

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
- **D-01:** Reconcile current status without rewriting history (DOC); Independent audit.

## Work instructions

- Record remote, current branch, exact HEAD/tree and dirty paths. Verify lineage from the audited SHA; if main moved, identify each new commit/merge and re-evaluate findings. Never reset/stash unrelated work. Enumerate AGENTS.md, tracked files, code/test/documentation, config and runtime boundaries.
- Verify original v3.1.3 pack checksums with authoritative Git bytes (not accidental Windows line endings); confirm no changes to prior historical records. Verify v3.1.4 pack checksum manifest before adding it.
- Inventory actual product entrypoints, registered queries and final validation, discovery stage call paths, SQL Agent scope, dashboard authorization and evidence roots, file and run artifact open paths, CSV/export boundaries, comparison result/worker/cache and lifecycle. Note path differences from audit; use real symbols, not blind search/replace.
- Run fresh compile/import/version/help/dry-run and the complete offline baseline if dependencies exist. Record actual counts/errors/skips and installed Python/platform. If dependencies missing, request an authorized isolated installation; do not call failed imports a product regression.
- Write isolated benign fixture tests and markers for all findings using temporary directories, mock connectors/driver, test-request context and controlled workers. For containment tests use nonprivate dummy files; no real data disclosure, external loads or destructive operations. For resource testing exercise small bounded budgets.
- Confirm red behavior with expected safe contract assertions where possible. For conditional path races and Windows-only capabilities use deterministic test doubles and explain what cannot be reproduced; don't claim this reproduces a real attack.
- Identify implication map: related earlier A/B issues, reused tests, producer/consumer scheme versions, current settings, docs vs execution checkpoints. Record environmental gates before modifying implementation.
- Create/update change inventory and acceptance ledger; keep credentials, runtime output, scan artifacts and private hashes outside Git. Use designated temporary roots; verify no unintended root created.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| B01 | Actual current branch, exact HEAD/tree, clean/dirty state and remote/ancestry recorded with no destructive action. | NOT_RUN |
| B02 | Entire tracked file inventory and change delta from audited baseline reconciled. | NOT_RUN |
| B03 | v3.1.3 prompt-pack 30 hash entries and unchanged historical records verified at appropriate byte boundary. | NOT_RUN |
| B04 | v3.1.4 pack inventory/checksums verified and all 12 + D-01 mapped to current component owners. | NOT_RUN |
| B05 | Baseline compile/import/dry-run and local test results recorded accurately with environment limits. | NOT_RUN |
| B06 | Safe deterministic negative tests defined for each of DB-01 through DB-09 and R-01 through R-03. | NOT_RUN |
| B07 | Historical positive regressions and required compatibility contracts enumerated. | NOT_RUN |
| B08 | All fixtures are synthetic and isolated; mocked database/worker boundaries are verified. | NOT_RUN |
| B09 | No DB connections, scanner launch, real evidence reads or Git mutation without explicit approval. | NOT_RUN |
| B10 | Implementation branch decision and private evidence retention location recorded. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Show baseline, red fixture catalog and limitations; stop. If baseline moved, owner must accept revised mapping.

Do not begin [03_OPERATOR_AUTHENTICATION_AND_AUTHORIZATION.md](03_OPERATOR_AUTHENTICATION_AND_AUTHORIZATION.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
