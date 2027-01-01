# Evidence, status and retest protocol

## Definitions
- **NOT_RUN**: planned, not executed. **PASS**: actual required evidence exists, expected and actual match for the exact applicable candidate. **FAIL**: expected behavior not met. **BLOCKED**: missing authorization, capability, artifact or environment. **EXCEPTION**: owner explicitly accepts a documented deviation; not a PASS and does not establish security closure. **STALE**: material candidate change invalidates evidence.
- Scanner severity and current status belong to Daybreak. This pack proposes priority; do not auto-close findings. Scan static acceptance is source evidence, not a live exposure. A merge or absence from one rescan is not proof of remediation.
- Every finding requires owner source path/contract, negative safe test, positive control, actual run/inspection, independent reconciliation, and remaining caveats. Document cases that cannot be runtime checked; no unconditional release if mandatory proof absent.
- Preserve row-level evidence in new current ledger; sanitized report in Git only if explicitly approved. Private approvals, actual DB artifacts and private local fingerprints remain in governed storage.

## Required evidence record
For each ID: prompt/criterion, exact commit/tree or isolated candidate manifest hash, date/time UTC and IST, test/command/tool reference, platform/Python, environment and selection, expected/actual, counts/skips/xfails/failure, sanitized output/hash, no-live/private/source-preservation check, result, owner acceptance, retest dependency. No invented counts, approvals or artifact IDs.

## Candidate and re-test dependency matrix
| Change | Invalidate and repeat |
|---|---|
| Auth/session/route, file handle or path/run loader | Owning prompt 03/04; 13–18; affected 21/22; 23 |
| TLS/connection/config/query/Agent coverage or read proof | 05–07 owners; 13–18; affected separately authorized DB1/DB2 19/20; 21/22 as influenced; 23 |
| CSV/export/privacy policy/contracts | 08/09; 13–18; affected private 22 and comparison 21; 23 |
| Comparison evidence/coverage/worker limits | 10–12; 13–18; actual authorized 21/22 if influenced; 23 |
| Test/dependency/workflow/pack content | 14–17; exact rescan if candidate revision changes; 23 and any relevant private evidence |
| Docs-only change | Record exact diff and influence verdict; verify current main CI and exact scan requirement; no claim that previous SHA scan checked new SHA |
| Any new P0/P1/P2 | Open finding, owner decision, affected technical prompts and all later dependent gates; HOLD until resolved |
| Candidate or scope changed after owner approval | Review delta and reauthorize applicable gate; no inherited prior permissions |

## Authority sequence
01–16 offline only with approved edit scope. 17 explicit Git/CI; 18 separate scan permission; 19 DB1 approval per operation; 20 DB2 approval per operation; 21 and 22 separate private artifact approvals; 23 owner freeze and separate merge/release operations. Any unverified prerequisites cause BLOCKED.

Original current main reviewed `3e01bb90cd7194af8dc9d92f44371aa60ef86393`. A new candidate requires new actual CI output and Daybreak candidate evidence; previous 335 tests and 393 subtests and 9 findings remain historical baselines.
