# Prompt 17 — Exact candidate Git and Windows offline CI

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [16_FULL_OFFLINE_INDEPENDENT_REAUDIT.md](16_FULL_OFFLINE_INDEPENDENT_REAUDIT.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03  
**Primary inspection scope:** Git branch/commit, workflows, CI, provenance.  
**Mandatory acceptance:** W01–W09 (9 criteria)  
**Authorization:** Obtain explicit Git/CI authorization. No live DB, Daybreak scan or release.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Prove the exact candidate on Windows, including Windows-specific reparse/security behavior. Do not conflate a branch green run, historical CI, or docs-only checkpoint with final merged HEAD.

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

- Obtain explicit authorization for Git commit/push/PR actions and target branch. Review worktree, diff and tracked inventory before any approved Git write. Never use force push, reset, amend unrelated work or push protected private artifacts.
- Pin exact candidate commit and tree SHA; verify against offline candidate influence manifest. If source or tests changed, reopen 16 for affected gates. Record commit ancestry and change categories.
- Run/inspect Windows Python 3.11 offline test workflow for exact SHA with editable installed metadata, compile/import and actual not-live runner; ensure no DB/evidence roots created. Retain actual run/job URL and logs, counts/skips/xfails and test platform.
- Confirm pack checksums on authoritative Git and intended checkout; Windows link/reparse, auth, file open and worker budgets tested by reliable platform fixtures. If capabilities unavailable, provide explicit compensating evidence and block unconditional release if a required safety behavior cannot be validated.
- Review CI settings and scope, no credential persistence or private upload; workflow must not seed real .env or auto-run live/test markers. Do not alter CI merely to pass. On failure, reopen affected prompt and retest actual fixed SHA.
- Capture exact owner acceptance of checkpoint before any live stage; scan checkpoint is separate in 18. No merge/tag/release/production changes without further authorization.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| W01 | Git action expressly authorized, target branch scoped and exact candidate commit/tree recorded. | NOT_RUN |
| W02 | Candidate influence manifest matches tested commit; ancestry/clean state documented. | NOT_RUN |
| W03 | Actual exact-SHA Windows CI job success with counts, subtests, skips and runner log URL. | NOT_RUN |
| W04 | Actual installed metadata and no-live runner/import checks pass; no evidence roots. | NOT_RUN |
| W05 | Windows containment/reparse, authentication and worker resource regressions corroborated. | NOT_RUN |
| W06 | Immutable pack checksums/line endings verified and historical files unchanged. | NOT_RUN |
| W07 | No private Git contents, workflow secrets or automatic live scan/action introduced. | NOT_RUN |
| W08 | Owner acceptance of exact offline checkpoint recorded; blocked if any required unsupported test. | NOT_RUN |
| W09 | All material changes after checkpoint trigger retest; merge/tag/release not implied. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Provide candidate/CI evidence; stop for explicit Daybreak scan authorization.

Do not begin [18_DAYBREAK_EXACT_CANDIDATE_RESCAN.md](18_DAYBREAK_EXACT_CANDIDATE_RESCAN.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
