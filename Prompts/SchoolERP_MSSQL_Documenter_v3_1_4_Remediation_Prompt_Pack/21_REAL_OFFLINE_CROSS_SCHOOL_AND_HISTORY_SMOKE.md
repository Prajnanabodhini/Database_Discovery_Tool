# Prompt 21 — Owner-approved real offline comparison and history

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [20_LIVE_DB2_READONLY_VALIDATION.md](20_LIVE_DB2_READONLY_VALIDATION.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-02, R-03, DB-03, DB-08  
**Primary inspection scope:** Verified private DB1 and DB2 runs; comparison/worker/UI and optional history evidence.  
**Mandatory acceptance:** K01–K10 (10 criteria)  
**Authorization:** Separate owner-approved private offline artifact access; no live database.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Prove usefulness for eventual Chikhali/Shirgaon ERP unification through actual distinct-source structural comparison, not simulated same-DB history. Keep all outputs private and source runs immutable.

## Finding and evidence references

- **R-02:** Gate every comparison by positive evidence (P2); Independent audit.
- **R-03:** Separate permission identity from absence proof (P2); Independent audit.
- **DB-03:** Contain all run descendant reads (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886).
- **DB-08:** Bound comparison resources and cached results (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd).

## Work instructions

- Obtain explicit authorization to open verified specific private DB1/DB2 artefacts offline and optionally same-source history runs; record source manifests/checksums and candidate SHA, source mapping confirmed privately. No DB connection. If actual distinct sources unavailable, BLOCKED; synthetic result not a substitute.
- Use guarded admission and operator authorization, verify identical source hashes before/after, source identity and capability/coverage state, source-local visibility limitations, producer and scheme versions. Private path labels only in local report.
- Run actual 2-source cross-school comparison under approved resource budgets (size/time/memory/worker/cache); record measured limits, reason if resource gate blocked, no unbounded retry. Review structure (tables, columns, keys, relationships, logic fingerprints), only compatible metrics; no actual row values/chat output.
- Confirm observed common/different structural fields, truthful unknown absence if LIMITED/UNKNOWN, malformed/duplicate rejected, no claims of migration/equivalence. Validate both sides and category summaries/reason/field statuses/deltas, filters/pagination and JSON/CSV/HTML private results; compare counts independently.
- Separately authorized same-source history and optional mixed three-run smoke validate temporal semantics, pair-specific status, no false changes/revert when uncertainty. If sources unavailable, mark history gate BLOCKED; do not substitute cross-school chronology.
- Verify source hashes unchanged, no unintended output/Git/private sharing, bounded cleanup and no stale unauthorized cache. Report sanitized evidence summary and actual counts only if share-safe. Any new issue reopen affected prompt and retest exact revision.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| K01 | Owner authorizes specific distinct DB1 and DB2 verified sources and private comparison. | NOT_RUN |
| K02 | Actual source identities distinct, school mapping confirmed privately, manifests/checksums verified. | NOT_RUN |
| K03 | Real offline comparison completed within approved resource limits with actual measured envelope. | NOT_RUN |
| K04 | Positive observed structural differences and supported equality reviewed; unknown absence conservative. | NOT_RUN |
| K05 | Rejected/partial/missing/incompatible data has no false delta or absence proof. | NOT_RUN |
| K06 | Definition/metric/source pair semantics and category/row/field totals independently reconciled. | NOT_RUN |
| K07 | Filter/pagination/JSON/CSV/HTML outputs agree with results; private no-publication scope. | NOT_RUN |
| K08 | Separately authorized real same-source history/mixed 3-run gate exercised or BLOCKED explicitly. | NOT_RUN |
| K09 | Source bytes unchanged, temp cleanup and auth/cache ownership verified. | NOT_RUN |
| K10 | No DB connection; owner accepts actual cross-school and history evidence. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Stop; obtain separate derivative authorization for 22.

Do not begin [22_GUARDED_EXPORT_REGENERATION_AND_PRIVATE_EVIDENCE.md](22_GUARDED_EXPORT_REGENERATION_AND_PRIVATE_EVIDENCE.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
