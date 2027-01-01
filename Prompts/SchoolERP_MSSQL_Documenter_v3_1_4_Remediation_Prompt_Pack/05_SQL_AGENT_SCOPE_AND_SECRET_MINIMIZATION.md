# Prompt 05 — SQL Agent explicit scope and metadata minimization

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [04_GUARDED_FILE_AND_RUN_ARTIFACT_ACCESS.md](04_GUARDED_FILE_AND_RUN_ARTIFACT_ACCESS.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-04, DB-07  
**Primary inspection scope:** config.py, .env.example, programmable_queries.py, safety.py, connection.py, lineage/agent.py, lineage/stages.py, reporting, UI and tests.  
**Mandatory acceptance:** J01–J11 (11 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Retain useful job-lineage metadata only when explicitly authorized. Default to no Agent/system DB read and no persisted raw command or arguments, irrespective of apparent safety.

## Finding and evidence references

- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).

## Work instructions

- Separate application database allowlist from a narrowly defined, optional system metadata capability. Default discover_sql_agent_jobs false; require explicit owner authorization, scope, principal capability and run-local intent before any registered system catalog access. No arbitrary target construction or implicit msdb permission.
- Define and document exact registered SQL Agent query/metadata columns and server capability checks; enforce selected DB and permitted system scope at final execution boundary. If authorization missing, mode disabled, access refused or server unsupported, record distinct reason and make zero corresponding driver calls.
- Avoid fetching command text unless demonstrably necessary for approved static lineage. If needed, process transiently, never persist raw or sanitized command bodies/arguments, even if apparently benign. Keep command digest, safe subsystem classification, permitted parsed object references, provenance/confidence and limitations. Explicitly omit unknown structures.
- Sanitize job names, descriptions, steps, schedule labels, parsed references and errors conservatively; no credential detection based solely on a finite pattern list. Prevent raw text in errors, logs, report files, comparison evidence, regeneration, Web data and Git exports.
- No job execution, sp invocation, scheduling, writes, privileges, administrative SQL, cross-application-db access or broadening of catalog access. Do not enable Agent during live gates absent a separate decision.
- Version affected output contracts and compatibility loader. Preserve older files, label historical command representations private, do not re-publish them; derive safe new artifacts offline only under explicit authorization.
- Use benign synthetic job metadata and mock final cursor. Test disabled/default, explicit authorization, denied/unsupported, static structural positive, unknown/opaque inputs and no raw text anywhere. Test ordinary local SQL discovery unchanged.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| J01 | Agent disabled by secure default in Settings, environment example, UI and docs. | NOT_RUN |
| J02 | Separate exact system metadata authorization documented; no inherited application allowlist permission. | NOT_RUN |
| J03 | Final SQL/query scope validation refuses undeclared cross-database targets while allowing only explicitly authorized registered metadata. | NOT_RUN |
| J04 | No Agent driver call when disabled, denied, unsupported or unapproved; status truthful. | NOT_RUN |
| J05 | No complete command body/arguments persisted even for apparently static T-SQL. | NOT_RUN |
| J06 | Only approved safe references/digests and bounded structural metadata retained; unknown evidence opaque. | NOT_RUN |
| J07 | Synthetic metadata canaries absent from every persisted/error/report/Web/publication representation. | NOT_RUN |
| J08 | No stored programs executed, no administrative or write SQL introduced. | NOT_RUN |
| J09 | Old run handling and contract evolution preserve original bytes; no automatic legacy upgrading. | NOT_RUN |
| J10 | Registered query catalog/dry-run, fixed read-only operations and positive metadata regression pass. | NOT_RUN |
| J11 | DB-04 and DB-07 findings each have negative and positive regression evidence. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Report exact scope contract, safe projection and no-call evidence; no real SQL Agent access.

Do not begin [06_AUTHENTICATED_MSSQL_TRANSPORT.md](06_AUTHENTICATED_MSSQL_TRANSPORT.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
