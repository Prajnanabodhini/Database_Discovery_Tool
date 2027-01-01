# Prompt 12 — Bound comparison workload and private cache

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [11_CROSS_SCHOOL_COVERAGE_AND_ABSENCE_PROOF.md](11_CROSS_SCHOOL_COVERAGE_AND_ABSENCE_PROOF.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-08  
**Primary inspection scope:** comparison/normalizers.py, loaders.py, engine.py, isolated.py, worker.py, exporters.py, web/compare_api.py, config, tests.  
**Mandatory acceptance:** Q01–Q11 (11 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Retain useful large private school comparisons with predictable memory/time/concurrency bounds. Do not mistake process isolation or timeout alone for resource limits.

## Finding and evidence references

- **DB-08:** Bound comparison resources and cached results (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd).

## Work instructions

- Inventory input sizes, CSV field/row limits, JSON/Markdown decoding, result expansion, repeated row evidence, subprocess stdout/stderr/result files, parent reloading, export sizes, cache residency and worker concurrency. Record measurable budgets and safe defaults with owner review; do not invent target dataset scale or change DB thresholds.
- Enforce preflight and streaming/bounded read budgets for file bytes, field lengths, row/category counts and aggregate input including manifest. Reject invalid or oversized artifacts with explicit reason before work where possible; do not silently truncate good evidence into a complete claim.
- Implement bounded admission and queue/backpressure for all comparison entrypoints; integrate with operator job ownership, authenticated requests and shared workstation policy. Limit workers and cumulative memory/CPU or equivalent enforceable resource envelope; ensure platform-specific limits and failure behavior are explicit.
- Bound worker deadlines, cancellation, output and captured streams, temporary result transfer, parent result size and export staging; terminate and clean safely on failure, including child processes. No worker path injection, arbitrary invocation or untrusted PYTHONPATH behavior.
- Bound cache by serialized/estimated bytes plus count and TTL, scope to operator, use deterministic eviction, prevent stale/unowned result use. Validate result envelope and sizes before parent load. Preserve pagination and no private data logging.
- Synthetic small-budget tests: normal comparison, oversized input/field/row/result, malformed result, worker timeout/cancel, concurrent admission, cache expiry/eviction and faulty worker. No stress against real system, no unbounded large file or process storm.
- Compare normal direct vs isolated JSON-normalized output, source checksums and export behavior. Record benchmark dataset size, peak resource/time measurements within approved bounds, no production assumptions. Real private smoke only later.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| Q01 | Input and result resource model with owner-approved finite limits and documented platform behavior. | NOT_RUN |
| Q02 | Oversize input/field/row/category/aggregate rejects before unsafe materialization. | NOT_RUN |
| Q03 | Bounded concurrency/admission and operator ownership across public compare requests. | NOT_RUN |
| Q04 | Worker time, memory/CPU or equivalent enforceable budget, stdout/result/temp size protected. | NOT_RUN |
| Q05 | Timeout/cancel/failure terminate and clean private resources without new final exports. | NOT_RUN |
| Q06 | Parent result admission validates envelope and bounded file before parse. | NOT_RUN |
| Q07 | Cache enforces bytes/count/TTL and session ownership; deterministic eviction tested. | NOT_RUN |
| Q08 | No silent truncation or fabricated completeness; failures clearly reason-coded. | NOT_RUN |
| Q09 | Synthetic benchmark and small-budget race/admission controls pass without load on actual workstation. | NOT_RUN |
| Q10 | Valid 2/3-run direct/isolated comparison and exports reconcile, sources unchanged. | NOT_RUN |
| Q11 | Daybreak DB-08 separately traced; prior memory isolation regression preserved. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Report chosen budgets, measurements and limits; stop.

Do not begin [13_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md](13_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
