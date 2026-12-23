# V3.1.3 remediation implementation report — template

Initial status: NOT RUN. Do not mark completed from this template. Create a new sanitized report separate from preserved v3.1.2 history. Fill with actual evidence only; avoid raw private database content, secrets, credentials, private logs or real identifiers in public repo. Include all individual acceptance IDs using matrix; never prefill PASS.

## Executive verdict
- Product/package version:
- Current prompt(s) authorized and completed:
- Reference audited SHA: f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b
- Accepted actual start / branch / HEAD / candidate / source fingerprint / tree / dirty state:
- PASS / FAIL / BLOCKED / NOT RUN totals (sum to mandatory matrix count):
- Unresolved P0/P1/P2, residual lower-priority limitations:
- Current decision: NOT READY TO FREEZE until final gate proves all mandatory criteria.
- Next exact prompt and required authorization:

## Baseline and corpus
| Item | Actual evidence / result / limitations |
|---|---|
| Tracked file list, hashes/size/lines/encoding | |
| Diff from audited SHA / changed-file inventory | |
| Environment, dependencies, version, offline root isolation | |
| Original historical checksums/reports preserved | |
| Baseline actual tests/command/exit | |
| SQL registry, driver call-site count, safety boundaries | |
| Git scope/authorization | |

## Finding closure (five current findings)
| Finding | Priority | Baseline repro (actual) | Source change and file/function | Permanent test/actual result | Acceptance IDs | Status |
|---|---|---|---|---|---|---|
| B-01 | P1 | | | | S01-S12 | NOT RUN |
| B-02 | P1 | | | | P01-P14 | NOT RUN |
| B-04 | P2 | | | | E01-E11 | NOT RUN |
| B-03 | P2 | | | | C01-C14 | NOT RUN |
| B-05 | P2 | | | | H01-H09 | NOT RUN |

For each include positive case, negative case, expected/actual red, green post-fix, actual reproducer, source lines, uncertainty/exclusions, evidence IDs and any explicit prior-audit criterion reconciliation (A-01 through A-08 protected/newly reopened), actual affected user workflow and rollback/verification plan. No raw synthetic canary in disallowed artifacts; never use actual personal data.

## Per-prompt handoff (repeat after each prompt)
- Prompt ID / prerequisite and authorization:
- Actual scope and files read/changed (path, purpose, line/function):
- Before/after source and fixture digests:
- Commands and actual exit codes, runner/platform/counts including skips:
- Test names, assertions, expected/actual failure and success:
- Acceptance ID-by-ID status and proof:
- Protected scope checks (no connection unless separately authorized, no unauthorized Git writes, no output leakage/mutation):
- Open new defects/blockers, invalidated dependent gates and exact retest:
- Proposed next scope/authorization:
- STOP.

## Commit and CI ledger
| Commit/branch | Authorized scope & change inventory | Finding/IDs | Test/CI exact SHA / run/job URL | Conclusion |
|---|---|---|---|---|
| | | | | |

Record actual candidate checkout in CI log, Windows/Python version, runner commands, test count, subtests/skips/errors, compile/import, clean roots before/after; if code/semantic contract changed revalidate downstream. No fabricated history or hidden source in docs.

## Contract compatibility and privacy
| Contract version | Source provenance | Legacy/unknown treatment | New evidence/limitations | Tests |
|---|---|---|---|---|
| Read safety/projection | | | | |
| Typed publication/source integrity | | | | |
| Source/visibility/availability/per-field | | | | |
| Definition fingerprint | | | | |

Record explicit exclusion reason, schema/metric scope, observed vs absence, no unsupported delta/timeline, positive contract, staged actual inventory/checksums, source unchanged, credential/token and path checks, residual disclosure/human review, no publication.

## Authorized real DB1 / DB2 live results (separate)
| Alias | Mode | Authorization/window / candidate | Status / stage coverage / warning reason | Integrity/digests / privacy evidence | Connection lifecycle / read-safety outcome |
|---|---|---|---|---|---|
| DB1 | metadata | | | | |
| DB1 | metadata+logic | | | | |
| DB1 | safe-profile | | | | |
| DB2 | metadata | | | | |
| DB2 | metadata+logic | | | | |
| DB2 | safe-profile | | | | |

No full-readonly live. Record scope/permission evidence and sanitized eligible/denied/partial counts; no actual sample values/definitions/credentials. Separate owner approval and accepted contained warnings. Real evidence private; missing verification BLOCKED.

## Real offline smoke results
- DB1 vs DB2 source aliases/digests and distinct-source evidence; observed field/structural changes, presence/unknown absence, compatible metrics/definitions, category/row/pair/field/filter counts; proof useful, no causal inference:
- Same-source compatible history A/B and A/B/C; legacy/partial limitation, no fabrication:
- Four real private exclude policy derivatives and synthetic four-policy matrix; actual file/checksum/omission counts, independent verification, durable readability:
- Report regeneration and comparison export evidence; source digests before/after, no connection / no implicit output, safe local-only artifacts:
- Any unavailable real evidence and required authorization:

## Mandatory acceptance ledger
Copy each row from ACCEPTANCE_MATRIX.md into ledger of actual IDs. Add evidence references, status, dates/candidate/version, authorizations, limitations and invalidation. Do not alter immutable original matrix.

## Final independent gate
- Final actual SHA and source/contract/workflow fingerprint linked to all evidence:
- New P0/P1/P2 dispositions, findings source and test references:
- Final corpus/changed-path audit and protected scope:
- Final fresh full offline suite and actual Windows exact-SHA CI:
- Both live gates and real smoke validated:
- Actual acceptance totals; blocked IDs:
- Residual owner acceptance only where permitted:
- Verdict from Prompt 17 and FINAL_FREEZE_CHECKLIST.md:
- Explicit no unauthorized database operation, Git write, merge, tag, release, deployment or publication. STOP.
