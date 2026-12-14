# v3.1.2 final freeze checklist

Mark only independently verified items. All mandatory items must be satisfied; any blocked or unrun gate prevents freeze. Link actual evidence in the implementation report. Do not edit this pack's checksummed source when recording results; copy checklist into the report.

## Repository and governance

- [ ] Actual HEAD, branch, baseline ancestry and final diff verified; complete tracked corpus reviewed with limitations disclosed.
- [ ] All four historical prompt packs and reports preserved; current pack checksum verification passes.
- [ ] Each prompt and commit mapped to actual changes, tests, authorization and SHA; no invented checkpoint.
- [ ] Package and user-facing release identities consistent; documentation and authority index truthful.
- [ ] No secrets, PII, `.env`, ignored runtime outputs, logs or forbidden artifacts tracked or staged.

## Eight findings

- [ ] A-01: transitive local-only proof, opaque/remote dependencies and other indirect read paths fail closed before execution.
- [ ] A-02: every publication representation meets selected privacy policy; derivative docs audited; no partial publish; source unchanged.
- [ ] A-03: every nonempty masked-only sample cell transformed, including unknown/non-sensitive; independent rejection tests pass.
- [ ] A-04: unavailable/partial/legacy evidence never misreported as genuine additions/removals; 2/3-run intervals correct.
- [ ] A-05: native extrema accurate by type; unsupported cases and historical comparability explicit; masking preserved.
- [ ] A-06: central configured allowlist enforced across CLI/Web/connection before I/O.
- [ ] A-07: full/staged/inventory run status and coverage truthful; failure/cancel/partial semantics correct.
- [ ] A-08: exception-safe rollback/close and primary failure preservation verified.

## Protected boundaries and offline gate

- [ ] SQL registry and every execution path validated; no mutation, external-system queries, stored-program/Agent execution or arbitrary shell/SQL.
- [ ] Four distinct modes and hard ceilings/timeouts preserved; metadata modes do not scan user data.
- [ ] Loopback/CSRF/same-origin/job controls, safe renderers and path/junction containment preserved.
- [ ] Import/help/app creation/self-test/dry-run lazy; explicit export and comparison/regeneration remain offline and source-preserving.
- [ ] All mandatory targeted regressions, complete offline suite, clean self-test and dry-run pass with actual counts/skips.
- [ ] Exact final code candidate Windows/Python 3.11 CI green; required steps verified; stale/red runs not accepted.

## Live and smoke gates

- [ ] Explicit DB1 authorization and ordered validation passed; actual limitations disclosed.
- [ ] Separate DB2 authorization and ordered validation passed; no DB1 contamination.
- [ ] No full-readonly live run, external queries, mutation or production fixture creation under this pack.
- [ ] Approved real local Git-export checks for both DBs and synthetic four-policy privacy matrix passed.
- [ ] Real offline report regeneration and two/three-run comparison smoke passed; all source hashes unchanged; no DB connections.
- [ ] No runtime evidence published or committed; historical unsafe evidence remains private.

## Final decision

- [ ] Every acceptance matrix ID reconciled to actual evidence; no mandatory gate blocked/unrun.
- [ ] No unresolved P0/P1/P2; residual limitations disclosed and accepted.
- [ ] Independent fine-comb audit complete; final code/CI/live evidence refer to same candidate or verified doc-only delta.
- [ ] Freeze recommendation explicitly recorded; merge/tag/release/deploy/data publication not authorized by this checklist.
