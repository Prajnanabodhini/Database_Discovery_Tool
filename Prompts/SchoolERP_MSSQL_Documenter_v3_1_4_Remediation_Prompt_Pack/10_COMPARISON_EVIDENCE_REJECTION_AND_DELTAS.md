# Prompt 10 — Comparison evidence integrity and field gating

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [09_DEFAULT_DENY_TYPED_VALUE_PUBLICATION.md](09_DEFAULT_DENY_TYPED_VALUE_PUBLICATION.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** R-02  
**Primary inspection scope:** comparison/loaders.py, availability.py, engine.py, diff.py, normalizers.py, exporters.py, Web compare and tests.  
**Mandatory acceptance:** E01–E11 (11 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

A category or identity rejected by the evidence loader must not generate a definitive comparison, numeric delta, timeline change, definition claim or false absence. Keep trustworthy partial observations useful.

## Finding and evidence references

- **R-02:** Gate every comparison by positive evidence (P2); Independent audit.

## Work instructions

- Map production evidence producer→loader→identity index→pair decision→field semantics→delta→summary/filter/export/Web. Read all special branches (row counts and shapes, definition fingerprints, profile fields, omitted fields, ordinary columns).
- Reject duplicate or malformed identity before indexing; never keep last-wins record for a failed identity. Distinguish missing, invalid, failed, unavailable, skipped, partial, observed and complete evidence. If valid subsets are salvaged, prove precise row/field scope independently rather than assuming category-wide validity.
- Centralize positive observed-evidence admission across every special comparison path. Field compatibility must include required provenance/version, metric semantics and actual value; unknown/no observation cannot be a zero, equal, changed or delta. Preserve exact counts and native types without lossy arithmetic where precision matters.
- Validate persisted contract against actual artifacts/manifest/error evidence, not a claimed status. Definition fingerprint equality is exact only when versioned and reliable; missing unavailable, redacted, unsupported, or mismatched contract remains uncertain.
- Ensure pair status, field comparisons, numeric absolute/percent delta, timeline, issue flags, category/global counts, filters, pagination, JSON/CSV/HTML and isolated worker agree. No absence or change inference from a rejected artifact.
- Test duplicate and invalid source rows across every specialized and generic category; valid partially observed fields, exact-vs-estimated mismatch, zero/blank/null, large integers, definition status/version, legacy compatibility and positive pair examples. Use actual full engine and real exporter functions on temporary synthetic runs.
- Preserve distinct source logical mapping and no source mutations; combine next prompt with coverage proof rather than inferring same source or chronology from display labels.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| E01 | All special comparison branches share positive row/field observation gates. | NOT_RUN |
| E02 | Duplicate identities fail with no silent last-wins definitive values. | NOT_RUN |
| E03 | Rejected category yields NOT_COMPARABLE/explicit uncertainty and no false numeric delta. | NOT_RUN |
| E04 | Missing or invalid metric never converted to zero; precise numeric semantics retained. | NOT_RUN |
| E05 | Exact/estimated, incompatible mode/population and failed/profile fields do not yield deltas. | NOT_RUN |
| E06 | Definition fingerprints obey category rejection and reliable versioned contract. | NOT_RUN |
| E07 | Partial valid observations still compare only within supported fields. | NOT_RUN |
| E08 | 2/3-run pair and temporal statuses/timeline/events remain truthful. | NOT_RUN |
| E09 | Summary/filter/pagination and JSON/CSV/HTML reconcile to field decisions. | NOT_RUN |
| E10 | Direct and isolated comparator tests succeed with unchanged source bytes. | NOT_RUN |
| E11 | B-04/B-05 regressions plus R-02 negative and positive production tests traced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Show rejected category/delta proof and output reconciliation; stop.

Do not begin [11_CROSS_SCHOOL_COVERAGE_AND_ABSENCE_PROOF.md](11_CROSS_SCHOOL_COVERAGE_AND_ABSENCE_PROOF.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
