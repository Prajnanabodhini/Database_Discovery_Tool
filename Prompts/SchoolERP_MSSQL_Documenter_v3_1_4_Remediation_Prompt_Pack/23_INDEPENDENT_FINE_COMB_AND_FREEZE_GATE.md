# Prompt 23 — Final fine-comb, post-merge and qualified freeze

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [22_GUARDED_EXPORT_REGENERATION_AND_PRIVATE_EVIDENCE.md](22_GUARDED_EXPORT_REGENERATION_AND_PRIVATE_EVIDENCE.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03, D-01  
**Primary inspection scope:** Entire candidate, Git history, scan/CI and acceptance ledger; owner release decision.  
**Mandatory acceptance:** G01–G11 (11 criteria)  
**Authorization:** Independent read-only audit and owner decision. Separate explicit authorization required for Git merge, tag, release or deploy.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Decide release readiness independently on the exact final candidate. Do not silently reinterpret the historically approved v3.1.3 freeze. A new unconditional freeze is earned only by current evidence.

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

- Read every current acceptance row and actual supporting evidence artifact; verify exact code/workflow/config/test/pack checksums against candidate. Review commit ancestry/diff and all new PRs/merges. Confirm no unrelated changes or private output, no prior evidence overwritten.
- Independently recheck closure of all nine original Daybreak IDs (source/severity separate), R-01/R-02/R-03 and D-01. Reject any remaining P0/P1/P2, unproven security claim, unresolved platform capability or missing mandatory evidence. Any newly discovered substantive issue reopens owning prompt and invalidates affected gates.
- Verify exact SHA Windows CI and completed Daybreak candidate scan; if authorized merge produces different SHA, recheck final merged code/tree, run exact-main CI and obtain exact final scan or authorized existing same-SHA result. A docs-only delta can be identified but never pretend an earlier scan tested a new SHA. No automatic paid scan.
- Check separately authorized DB1 and DB2 reader/TLS/scopes, each three bounded mode runs and no unapproved system scope. Review actual distinct-source comparison, same-source history and private derivatives/regeneration with source integrity. If candidate influence changed, retest affected private gates only with fresh approval.
- Reconcile all acceptance IDs; NOT_RUN/BLOCKED/FAIL/EXCEPTION remain explicit; no 100% PASS claim when exceptions exist. Owner may accept a documented risk disposition, but do not call unproven P1/P2 closure or unconditional freeze; historical exceptions do not transfer.
- Confirm version, status docs, legacy compatibility, no private evidence in Git, no uncontrolled route/SQL and all original regression checks. Prepare sanitized final report, finding closure table, exact CI/scan links/IDs, approvals (private), owner decision and rollback/support plan.
- Request explicit owner merge/tag/release/deploy authorization separately; do not act on a recommendation. If merge approved, verify final main exact SHA and CI before owner freeze acceptance; tag/release only on separate request.
- Output one verdict: READY_FOR_OWNER_FREEZE_DECISION (all mandatory gates pass, zero P0/P1/P2), or HOLD/BLOCKED (list conditions). No claim of security incident or perfection.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| G01 | All acceptance IDs have real evidence/status and no concealed exception. | NOT_RUN |
| G02 | Nine Daybreak findings and three independent findings individually reconciled on exact candidate. | NOT_RUN |
| G03 | No open P0/P1/P2 and no new unresolved substantive issue from independent final review. | NOT_RUN |
| G04 | Exact candidate/merged SHA and tree, actual Windows CI and Daybreak scan evidence aligned. | NOT_RUN |
| G05 | Separate verified DB1 and DB2 owner approvals, least privilege, TLS and bounded modes evidenced. | NOT_RUN |
| G06 | Actual distinct-source comparison, same-source history, export/regeneration evidence reviewed. | NOT_RUN |
| G07 | All source and historical pack/report hashes preserved; no private files committed. | NOT_RUN |
| G08 | Version/docs current status accurate, no legacy upgrade or unsafe behavior. | NOT_RUN |
| G09 | Owner decision explicitly recorded; risk exception cannot be unconditional PASS. | NOT_RUN |
| G10 | Git merge/tag/release/deploy separate authorization; final main verified after authorized merge. | NOT_RUN |
| G11 | HOLD/BLOCKED if any mandatory item lacks evidence; final verdict and retest plan truthful. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

STOP. Present final decision and evidence; do not merge, release or deploy without explicit authorization.

This is the final prompt. Do not start a release, deployment, tag or merge merely because a recommendation was generated. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
