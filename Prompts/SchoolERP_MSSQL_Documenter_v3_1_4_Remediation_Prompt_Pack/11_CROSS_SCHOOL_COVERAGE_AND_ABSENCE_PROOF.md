# Prompt 11 — Cross-school permission-aware comparison

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [10_COMPARISON_EVIDENCE_REJECTION_AND_DELTAS.md](10_COMPARISON_EVIDENCE_REJECTION_AND_DELTAS.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-03  
**Primary inspection scope:** queries.py, source_identity.py, reporting/stages.py, availability.py, loaders.py, diff.py, comparison UI/export.  
**Mandatory acceptance:** C01–C11 (11 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Distinguish source identity, principal, capability observation, category completeness and positive missing-side proof. A known permission fingerprint or PASS stage is not completeness. Preserve observed Chikhali/Shirgaon structural differences.

## Finding and evidence references

- **R-03:** Separate permission identity from absence proof (P2); Independent audit.

## Work instructions

- Trace real producer identity and effective capability evidence; capture only sanitized durable instance/database and permission facts. Treat missing, denied, LIMITED and UNKNOWN as non-proof; a positive database capability alone also cannot prove every feature/category.
- Require positive source-local category query completion, supported coverage, valid schema/identity rows and relevant permissions for absence claims. A known fingerprint identifies scope, not coverage. For same-source history also require actual temporal order and compatible coverage; for distinct sources require exact logical mapping and source-local absence proof.
- Revalidate persisted availability contract with current version, actual source, errors, query outcomes and coverage state. Missing/failed/legacy/tampered/inconsistent evidence cannot be promoted; mark observed subsets with reason where valid.
- Keep direct observed comparable fields useful across distinct DB sources even when permissions differ. No false ONLY_IN/A/B, ADDED/REMOVED, unchanged, revert, migration or business equivalence claim. Use observed-only presence and unknown absence where missing-side proof unavailable.
- Handle 2/3-run mixed source vs history pairs, exact names/case/collation collisions, same database name on different instance, permissions change, SQL Agent disabled category, omitted fields on publication/legacy export and category summaries.
- Test real producer-to-comparator contract with granted, limited, unknown, denied and contradictory capability and category fixtures. Include positive complete header-only proof only when category evidence genuinely supports it, missing-side controls in both directions and both pair intents.
- Reconcile source identity warnings, uncertainty, field values, counts, filters, CLI/Web/exports and path safety from 04. Never assign DB1/DB2 school order without owner confirmation.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| C01 | Source identity and capability/coverage/completeness contracts distinct and reason-coded. | NOT_RUN |
| C02 | LIMITED/UNKNOWN/denied source cannot prove absence merely by known fingerprint. | NOT_RUN |
| C03 | PASS stage or header-only file alone insufficient; category proof positive and query-specific. | NOT_RUN |
| C04 | Real producer/loader/comparator tests for both missing-side directions under LIMITED/UNKNOWN. | NOT_RUN |
| C05 | Legitimate positively complete structural ONLY_IN result still available. | NOT_RUN |
| C06 | Both observed compatible fields compare across distinct sources regardless of reader fingerprint. | NOT_RUN |
| C07 | Same-source history requires source identity, time and coverage; mixed 3-run no false reversion. | NOT_RUN |
| C08 | Legacy/contradictory contract, case collisions and invalid/failed categories conservative. | NOT_RUN |
| C09 | Row/field/delta/summary/filter/export/Web statuses agree, with no unsupported absence. | NOT_RUN |
| C10 | No school mapping guessed, no DB migration inferred, source unchanged. | NOT_RUN |
| C11 | Prior B-03/A-04 positive and negative test matrix plus R-03 traced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Submit positive/negative coverage proof table; stop.

Do not begin [12_COMPARISON_RESOURCE_AND_WORKER_BUDGETS.md](12_COMPARISON_RESOURCE_AND_WORKER_BUDGETS.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
