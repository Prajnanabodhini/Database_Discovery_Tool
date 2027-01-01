# Prompt 18 — Daybreak scan reconciliation and candidate closure

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [17_WINDOWS_CI_AND_EXACT_CANDIDATE.md](17_WINDOWS_CI_AND_EXACT_CANDIDATE.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09  
**Primary inspection scope:** Daybreak connected service; exact candidate repository/revision and independent evidence.  
**Mandatory acceptance:** Y01–Y09 (9 criteria)  
**Authorization:** Obtain separate Daybreak scan authorization. No real DB or automatic finding status updates.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Use the completed baseline scan and separately authorized candidate scan to reconcile each Daybreak finding. A scanner status, absence from one run or merged PR alone does not close an issue.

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

## Work instructions

- Read SOURCE_FINDINGS_REFERENCE and DAYBREAK_FINDINGS_REGISTER. Baseline scan is completed, exact v3.1.3 SHA, 9 findings. Preserve nine canonical IDs and original severity, confidence, static validation and NEW status as historical provenance.
- Verify current scan connection and target exact candidate commit approved in 17. Obtain explicit owner authorization to start a new paid/allowance-consuming scan; if no authorization or capability, mark BLOCKED. Do not trigger scan or status mutation automatically.
- Once approved, initiate supported scan with real repo/branch/commit and permitted model/settings, record run ID, output ID, target revision and status. Only completed is done; wait/continue via supported tools, don't substitute another repo or scan type.
- Read all result pages and details, output validation warnings and source evidence. Map individual canonical findings to current code, actual regression tests and scanner re-observation. Identify duplicates by root cause with explicit evidence, not automatic counts. Keep new findings separately prioritized.
- Re-adjudicate all nine originals: fixed by positive code/test evidence and no remaining candidate issue, still open, not observed but not proven fixed, or BLOCKED. No status change unless explicit owner request and tool readback; no close based solely on scan absence.
- Review any newly reported P0/P1/P2 with safe defensive triage, patch owning prompt, rerun 16/17 and re-scan authorized exact revised candidate. Record all known status/current vs historical. No real private data supplied to scan outside authorized repo.
- Provide sanitized report and exact candidate scan provenance; if scan target or candidate changes, reconcile and repeat as necessary. No actual private DB or operational configuration during this gate.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| Y01 | Baseline nine findings, canonical IDs, severity and exact revision retained unchanged. | NOT_RUN |
| Y02 | Owner authorizes candidate scan and target revision without automatic paid action. | NOT_RUN |
| Y03 | Candidate scan references repository and exact SHA accepted in 17. | NOT_RUN |
| Y04 | Scan actually completed, all pages/details read; run/output IDs and warnings recorded. | NOT_RUN |
| Y05 | Every original finding independently mapped to candidate fix, tests and current scan evidence. | NOT_RUN |
| Y06 | Any re-observed/new P0/P1/P2 remains open and blocks unconditional release. | NOT_RUN |
| Y07 | No finding status modified without explicit authorization and verified readback. | NOT_RUN |
| Y08 | Static scan versus independent execution evidence accurately distinguished. | NOT_RUN |
| Y09 | Exact candidate gate accepted by owner before DB1 re-entry; unavailable scan marked BLOCKED. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Produce sanitized reconciliation, stop. No DB connection, status updates or merge without separate approval.

Do not begin [19_LIVE_DB1_READONLY_VALIDATION.md](19_LIVE_DB1_READONLY_VALIDATION.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
