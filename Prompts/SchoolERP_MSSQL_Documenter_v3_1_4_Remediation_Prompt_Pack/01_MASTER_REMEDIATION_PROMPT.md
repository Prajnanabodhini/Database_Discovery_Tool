# Prompt 01 — Master directive and release authority

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [00_START_HERE.md](00_START_HERE.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03, D-01  
**Primary inspection scope:** Whole repository; version, scope and acceptance ledger.  
**Mandatory acceptance:** M01–M08 (8 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Deliver an incremental v3.1.4 product / Python package 0.3.4 remediation; do not create a replacement product. The repo is the school database documentation tool used to compare Chikhali and Shirgaon structure for later ERP unification, not either school's ERP itself. The v3.1.3 owner freeze was qualified; preserve its historical evidence. Security and truthfulness are release conditions rather than optional polish.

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

- Read 00, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX before making changes. Respect AGENTS.md and repository instructions; if they conflict with protected safety limits stop and seek owner decision.
- Treat 00–23 as ordered gates. Each technical prompt owns its findings; proceed only after the preceding result is explicitly accepted. A combined implementation run is not permission to bypass runtime authorization or declare acceptance.
- Map all nine scanner IDs and three independently reproduced defects to tests, design, code paths and evidence. Keep severity (Daybreak HIGH/MEDIUM) separate from proposed P1/P2 priority; D-01 is documentation.
- Use safe synthetic fixtures exclusively during prompts 01–17. No real DB data, credentials, private outputs or unbounded loads; never reproduce by targeting a real machine, database, dashboard or spreadsheet. Preserve the previous 156-criterion ledger and 31-file prompt pack.
- Before writing, obtain authority to use a dedicated branch/change set. Do not push, merge, tag, release, deploy, close scanner findings, change database/server settings or start a scan without the relevant explicit approval.
- Maintain a single current acceptance ledger, report exact commands, actual results, scope, source hashes and limitations. Mark unexecuted checks NOT_RUN or BLOCKED. A green historic result is not current evidence.
- Owner direction is required for design choices that change operational trust, compatibility, secure local transport exceptions, privacy allowlists and numeric resource ceilings. Default conservatively; do not fill in real settings.
- A final release needs an exact candidate, independent review, full offline suite, Windows CI, candidate Daybreak recheck and separately approved bounded live checks on DB1/DB2, offline real comparison and derivative checks. No unconditional freeze with unresolved P0/P1/P2.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| M01 | Pinned source, release target, previous freeze and authority boundaries acknowledged. | NOT_RUN |
| M02 | All 12 substantive IDs and D-01 mapped to owning prompts and requirements. | NOT_RUN |
| M03 | Sequence, dependency and stop rules acknowledged without skipping approvals. | NOT_RUN |
| M04 | Safety, read-only, privacy and legacy compatibility preserved in plan. | NOT_RUN |
| M05 | One acceptance ledger initialized with all criteria NOT_RUN and evidence placeholders. | NOT_RUN |
| M06 | Owner approval and branch/change scope captured before any product edits. | NOT_RUN |
| M07 | No scan, live database, Git publication, private evidence or operational configuration access attempted in this gate. | NOT_RUN |
| M08 | Open risks, assumptions and design decisions explicitly surfaced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Produce the plan and initial ledger only. Stop for owner acceptance; proceed to 02.

Do not begin [02_BASELINE_AND_GUARDRAILS.md](02_BASELINE_AND_GUARDRAILS.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
