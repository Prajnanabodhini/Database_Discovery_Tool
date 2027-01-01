# Prompt 08 — Safe CSV cells and headers without semantic corruption

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [07_INDIRECT_COMPUTED_READ_PROOF.md](07_INDIRECT_COMPUTED_READ_PROOF.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-06  
**Primary inspection scope:** runtime.py, profiling/stages.py, sensitivity.py, git_export.py, evidence_safety.py, comparison/exporters.py, loaders/renderers and tests.  
**Mandatory acceptance:** X01–X10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Make all spreadsheet-facing representations safe while preserving canonical evidence and logical identity. Do not change source DB values or execute spreadsheet formulas.

## Finding and evidence references

- **DB-06:** Spreadsheet-safe serialization contract (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e).

## Work instructions

- Enumerate all CSV producers and consumers: canonical inventory, profiles, samples and dynamic headers, distributions, report and comparison export, Git publication, regenerations, Web preview/download. Distinguish machine evidence from spreadsheet-facing derivatives; choose one documented versioned representation contract.
- Centralize neutralization or strict rejection for formula-like values and untrusted headers at each spreadsheet-facing serialization boundary. Handle leading whitespace/control characters, prefixes, quote/newline/CSV escaping and Unicode consistently; use a harmless synthetic formula-shaped fixture only.
- Protect dynamic sample headers, including case/normalization/duplicate collisions before and after encoding. Preserve logical names/identity mapping for comparison, avoid double escaping, ambiguous decoding or silently changing evidence. If canonical files must change, version the schema and make the reader unambiguous; never rewrite historical files.
- Independently validate both headers and rows of staged publication, not just data cells. Reject malformed widths/headers, ambiguous mapping, unexpected paths and untrusted provenance. Cover all four existing publication policy combinations as updated by 09.
- Ensure ordinary negative numbers/dates, exact native numeric values and genuine identifiers retain semantic meaning in machine comparisons and safe output. Do not mask or normalize fields as a substitute for correct serialization.
- Test local CSV writer, dynamic sample, staged Git export, comparisons, file view/raw/download policy and regenerated report derivatives. Positive cases must retain valid structure; unsafe inputs safely encoded or rejected with reason and no publishable partial.
- Document downstream spreadsheet behavior, safe opening and private source vs derivative representation; no claim about every external spreadsheet product, no formula execution in tests.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| X01 | Producer/consumer inventory covers all CSV and dynamic header paths. | NOT_RUN |
| X02 | One versioned encoding/rejection contract preserves logical identity without ambiguity. | NOT_RUN |
| X03 | Formula-shaped synthetic cell/headers and control/whitespace variants safely handled. | NOT_RUN |
| X04 | Dynamic sample headers protected including duplicates/collisions and width mismatches. | NOT_RUN |
| X05 | Publication verifier independently checks headers and values. | NOT_RUN |
| X06 | All four policy combinations tested with safe header and cell behavior. | NOT_RUN |
| X07 | Machine readers preserve exact logical identities, signed numerics and dates; no double encoding. | NOT_RUN |
| X08 | Legacy files read conservatively without rewriting; no raw unsafe derivative offered as safe. | NOT_RUN |
| X09 | Comparison/report/export outputs reconcile with machine evidence. | NOT_RUN |
| X10 | Source preserved and no partial staged destination on failure; DB-06 traced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Submit encoding compatibility table and tests; stop before publication policy changes.

Do not begin [09_DEFAULT_DENY_TYPED_VALUE_PUBLICATION.md](09_DEFAULT_DENY_TYPED_VALUE_PUBLICATION.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
