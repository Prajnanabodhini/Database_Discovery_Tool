# Prompt 07 — Indirect dependency safety and exact projections

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [06_AUTHENTICATED_MSSQL_TRANSPORT.md](06_AUTHENTICATED_MSSQL_TRANSPORT.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-01  
**Primary inspection scope:** profiling/read_safety.py, stages.py, sampler.py, relationships/stages.py, queries, fullrun/profiling tests.  
**Mandatory acceptance:** S01–S10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Make unknown dependency proof fail closed at every read surface, particularly synonym-to-table and table-computed paths. Preserve genuine eligible physical projections and bounded reads.

## Finding and evidence references

- **R-01:** Complete indirect read dependency proof (P1); Independent audit.

## Work instructions

- Reconcile actual metadata query identities, available object/column/catalogue evidence, root-kind and root-ID checks, target resolution, synonym and computed/UDF paths. Inventory all dynamic user-data read callsites and proof contexts (sample, profile, exact counts, relationships).
- Distinguish explicit proven physical count-only from unknown/empty projection, missing minor IDs, indirect targets and unrestricted context. When indirect resolution reaches a table, apply the same computed-expression completeness/attribution contract as direct resolution. Never assume local synonym name alone establishes locality.
- Require exact object/projection consistency and trustworthy column catalogue, complete applicable dependencies and proven reachable computed expressions. Missing source or computed attribution, opaque/ambiguous targets, cycle/depth/budget, external tables, RLS, CLR or other-db dependency deny with sanitized reason.
- Preserve positive cases for genuinely proven local dependency chains, known physical projection excluding computed fields, appropriate physical count-only and safe relationship validation. Do not expand full-readonly or computed-column sampling policy.
- Track proof context identity through every generated SQL path; actual execution must use only proved catalogue identifiers, revalidate final SQL and never call driver when not allowed. Missing/failed metadata cannot be promoted from empty arrays or stage success.
- Use complete/incomplete synthetic catalog controls, mocked final driver and real stage functions. Ensure safe denial on indirect target, missing columns, unknown computed metadata, unknown projection and inconsistent root; zero unsafe calls. Keep original v3.1.3 direct-chain and root tests.
- Record reason-coded skipped evidence, no fabricated profile count, truthful lifecycle partial availability. Ensure all diagnostic outputs are sanitized and not repurposed as permission proof.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| S01 | Every actual data-read callsite mapped to proof context and final SQL validation. | NOT_RUN |
| S02 | Unproved indirect synonym/computed path denied with zero mocked driver calls. | NOT_RUN |
| S03 | Unknown projection distinct from explicit physical count-only. | NOT_RUN |
| S04 | Missing/inconsistent root/column/projection and incomplete catalogue fail closed. | NOT_RUN |
| S05 | Complete local indirect chain with valid attribution remains eligible where mode allows. | NOT_RUN |
| S06 | Physical-only safe projection and count controls remain correct. | NOT_RUN |
| S07 | Cycle/budget/opaque/RLS/CLR/external/other-db negative cases pass. | NOT_RUN |
| S08 | Sampling, profiling, exact count and relationship paths verified using actual owning stage functions. | NOT_RUN |
| S09 | Denied reads record sanitized skip/unknown evidence, not fake row counts or success. | NOT_RUN |
| S10 | Original B-01/A-01 regression suite remains green; R-01 traced independently. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Show negative/positive callsite matrix and no-call proof; stop.

Do not begin [08_SPREADSHEET_SAFE_CSV_CONTRACT.md](08_SPREADSHEET_SAFE_CSV_CONTRACT.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
