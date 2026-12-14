# Prompt 11 - Targeted regression suite and traceability

**Prerequisite:** 03-10 accepted. **Acceptance:** T01-T05. **Suggested commit:** `test: consolidate v3.1.2 remediation regression coverage`.

## Objective

Consolidate permanent regression evidence for all eight findings. Do not simply rerun historical tests and call the defects fixed. Verify each red-to-green reproducer, test quality and coverage across public entry points. Read actual changes and test fixtures; do not rely on implementation report claims.

## Mandatory test families

| Finding | Minimum regression families |
|---|---|
| A-01 | Direct/local, nested remote DB/server, nested UDF/synonym, unresolved/cyclic/opaque/partial graph, external table/computed/RLS exposure, no driver execution on deny, both profile modes, metadata no scans |
| A-02 | Real reporting-generated canary in CSV/Markdown/HTML/JSON, both sample and profile policies, source hashes unchanged, independent verifier rejects tampered derivative/unknown schema, failed publish, paths/junctions |
| A-03 | Unknown/non-sensitive/absent/invalid category; numeric/date/false/zero/binary/credential/null/Unicode; every nonempty sample masked; malformed CSV and independent audit fail closed |
| A-04 | Real placeholder vs queried empty vs missing/inaccessible/unsupported/partial/legacy; per-pair availability; correct three-run timelines and counts; mode and export policy comparability |
| A-05 | Native aggregation SQL by type; numeric/date precision, null/all-null, bit, unsupported types, historical semantics, threshold/privacy preservation |
| A-06 | Configured single/multi selection; unknown rejected CLI/Web/connection boundary before connection/output; offline actions unaffected |
| A-07 | Full vs staged vs direct inventory; valid mode skips; duplicate/missing stages, warnings, cancel/fail; registry/CLI/manifest/export/comparison semantics |
| A-08 | Driver acquisition/setup, body error, cancellation, rollback/close failures, primary error precedence, no commit, exact cleanup attempt |

## Test quality rules

- Tests use synthetic names, credentials and values, fake drivers or approved fixtures; never production data or `.env`. Mark live tests as live and exclude them from offline/CI. No actual SQL Server connection in this prompt.
- Assert negative behavior (forbidden fetch never called, export not published, source unchanged, no output roots, no credential leakage), not only positive statuses. Verify generated SQL and executed code paths; avoid mocking away the function being tested. Exercise actual report generation and actual staged export, not only isolated helper CSVs.
- Use temporary directories with clean sentinel roots; platform-specific symlink privilege skips require exact reason and equivalent real Windows junction coverage where available. Do not weaken/remove previous assertions, xfail known failures, lower test thresholds or edit CI to hide failure.
- Retain all existing regressions for read-only validator, Web security, path safety, runtime laziness, mode policy, metadata completeness, SQL Agent no execution, comparison/export, offline regeneration, connection lifecycle and self-test decoupling. Add integration-style offline combinations crossing domains (e.g. partial run -> compare -> no false removed; generated report -> export -> audit rejection after tampering).
- Trace each acceptance ID to test file and test method/parameter case, plus any static inspection or historical evidence required. Identify tests that need a real approved SQL fixture; do not claim SQL Server behavior was exercised by a mock. Capture exact commands, environment, pass/fail/skip counts, and sanitized excerpts.

## Gate

All mandatory targeted cases and relevant previous tests pass; no test weakening or hidden skip; acceptance-to-test map complete for implementation gates. Record any unresolved defect, return to its owning prompt, invalidate subsequent affected checkpoints. STOP.
