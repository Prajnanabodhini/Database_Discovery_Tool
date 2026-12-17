# V3_1_2_REMEDIATION_REPORT template

Copy this template to `V3_1_2_REMEDIATION_REPORT.md` in the repository only when authorized. Keep this template unchanged. Initial status is NOT RUN; fill with actual evidence, never hypothetical values or historical counts presented as current.

## Header and executive verdict

- Repository / branch / baseline SHA / actual start SHA / candidate SHA / final SHA:
- Product version / package version / OS / Python / environment isolation:
- Dirty state, existing user changes, tracked file inventory and unreadable files:
- Scope authorization (Git operations; separate DB1/DB2 authorization references, no credentials):
- Latest status: NOT READY TO FREEZE (until all gates pass).
- Open P0/P1/P2/P3, blockers and limitations:

## Finding-to-fix ledger

| ID | Priority | Actual source/reproduction | Fix files and lines | Tests/results | Acceptance IDs | Status |
|---|---|---|---|---|---|---|
| A-01 | P1 | | | | S01-S10 | NOT RUN |
| A-02 | P1 | | | | P01-P09 | NOT RUN |
| A-03 | P1 | | | | P10-P15 | NOT RUN |
| A-04 | P2 | | | | C01-C09 | NOT RUN |
| A-05 | P2 | | | | D01-D06 | NOT RUN |
| A-06 | P2 | | | | L01-L05 | NOT RUN |
| A-07 | P2 | | | | R01-R08 | NOT RUN |
| A-08 | P2 | | | | X01-X06 | NOT RUN |

## Prompt ledger (one row per prompt; add rows as executed)

| Prompt | Predecessor gate | Start/end SHA or diff | Changed paths | Tests and evidence | DB calls | Git authorization | Gate | Next action |
|---|---|---|---|---|---|---|---|---|
| 00 | N/A | | | | 0 | | NOT RUN | |
| 01 | | | | | 0 | | NOT RUN | |
| 02 | | | | | 0 | | NOT RUN | |
| 03 | | | | | 0 | | NOT RUN | |
| 04 | | | | | 0 | | NOT RUN | |
| 05 | | | | | 0 | | NOT RUN | |
| 06 | | | | | 0 | | NOT RUN | |
| 07 | | | | | 0 | | NOT RUN | |
| 08 | | | | | 0 | | NOT RUN | |
| 09 | | | | | 0 | | NOT RUN | |
| 10 | | | | | 0 | | NOT RUN | |
| 11 | | | | | 0 | | NOT RUN | |
| 12 | | | | | 0 | | NOT RUN | |
| 13 | | | | | 0 | | NOT RUN | |
| 14 | | | | | NOT RUN | | NOT RUN | |
| 15 | | | | | NOT RUN | | NOT RUN | |
| 16 | | | | | 0 | | NOT RUN | |
| 17 | | | | | 0 | | NOT RUN | |

## Per-prompt detailed handoff (repeat for each prompt)

- Objective, findings and acceptance IDs; actual predecessor and SHA.
- Source reviewed, pre-fix test/reproducer, exact failure (sanitized), implementation rationale and scope decisions.
- Changed file list, actual tests and command/exit status/counts/skips, evidence location (no secrets/PII).
- Protected boundaries: SQL/DB calls, mode policy, privacy, source integrity, filesystem, Web, CLI, documentation.
- Commit authorization/actual SHA or proposed message, diff review and CI if applicable.
- Residual risk, new findings, blocker, gate decision and next authorized action.

## Commit ledger

| SHA | Prompt / finding | Changed files | Tests | CI run/result | Authorization / notes |
|---|---|---|---|---|---|

## Offline and CI evidence

| Command / check | Candidate SHA | Environment | Exit/result | Passed / failed / skipped / subtests | Evidence link or limitation |
|---|---|---|---|---|---|

- Registered SQL count and safety result; execution-site inventory; Web/containment checks.
- Clean sentinel roots before/after; no DB connection; no secrets; no tracked runtime artifacts.
- CI workflow, job, ID, SHA, conclusion, required steps, log availability; previous red candidates and resolution.

## Authorized live validation (separate DB1 and DB2)

| Approved alias | Authorization reference / window | Mode | Run ID | Candidate SHA | Status / coverage / warnings | Integrity/privacy audit | Limitations |
|---|---|---|---|---|---|---|---|

Do not include server addresses, credentials, raw database values, identifiable students/staff or evidence files. Record no unsafe execution, no external traversal, no full-readonly, no DB modifications. Explicitly record cases not exercised live.

## Offline smoke and publication evidence

| Operation | Source aliases/runs | Policy | New artifact alias | Source hashes unchanged | Checksums / independent audit | Result / limitations |
|---|---|---|---|---|---|---|

Include real DB1/DB2 exports, synthetic policy matrix and tampering rejection, regeneration, real two/three-run comparison, no DB calls, no publication. Summaries and deltas only if sanitized/approved.

## Acceptance matrix results

Copy every ID from `ACCEPTANCE_MATRIX.md` with PASS/FAIL/BLOCKED/NOT RUN, source/test/CI/live evidence and notes. Do not collapse to a single blanket status. Reopened fixes invalidate affected prior gates.

## Final changed-file inventory and scope verification

- Baseline-to-candidate and candidate-to-final diff; production/test/doc counts; secret/artifact check.
- Historical packs/checksums and authority index; version consistency; no unapproved Git changes.
- Remaining limitations, operator approvals and any new findings.

## Final decision

`MSSQL DOCUMENTATION TOOL v3.1.2 - NOT READY TO FREEZE` until every mandatory gate passes. If all pass, replace with `MSSQL DOCUMENTATION TOOL v3.1.2 - READY TO FREEZE` and provide supporting evidence. This is a recommendation, not authorization to merge/tag/release/deploy or publish data.
