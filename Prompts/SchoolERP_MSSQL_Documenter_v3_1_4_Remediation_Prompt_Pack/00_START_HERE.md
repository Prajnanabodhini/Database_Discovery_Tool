# Start here — SchoolERP MSSQL Documenter v3.1.4 remediation cycle

**Prepared:** 30 December 2026 (IST)  
**Repository:** Prajnanabodhini/Database_Discovery_Tool  
**Audited main:** `3e01bb90cd7194af8dc9d92f44371aa60ef86393`  
**Tree:** `3db066558d7acb106dd95b1a00b1c56ecf4eac98`  
**Proposed product / Python package version:** v3.1.4 / 0.3.4  
**Current pack status:** planning and remediation specification only. No criterion is marked implemented or passed by creation of this pack.

## Why this cycle exists

The v3.1.3 work is merged: 29 reachable commits, 5 actual merge commits, all 5 visible branch tips reachable from main, all 3 PRs merged; 292 tracked files and 40,050 lines were retrieved and matched to Git blob hashes. Since the v3.1.2 baseline: 10 commits, 3 merges, 93 changed paths (+9,047/−458). Current exact Windows CI (run 52616485474) passed 335 tests and 393 subtests. An 86-case focused independent offline suite passed, and 37 registered query dry-run checks passed with zero connection attempt. The full local suite was not independently green because dependencies were missing; the actual Windows CI log is the full-suite evidence.

The Daybreak scan completed on the **same exact SHA**. It returned 9 findings: five HIGH, four MEDIUM, all NEW at the read time, with accepted static evidence. The independent audit also found R-01 (P1), R-02 (P2), R-03 (P2) and D-01 (documentation). Proposed remediation priorities: **6 P1 and 6 P2** plus D-01. This is not proof of a school data exposure or an actual attack. The historic v3.1.3 freeze was owner-approved with exceptions; retain it unchanged and do not treat it as new authorization.

## How to execute

1. Extract the ZIP to a separate private directory. Open VERIFY_PACK.md and verify all listed checksums before use. Do not change line endings in the original pack.
2. Read the master and all supporting governance notes, especially the source audit/finding register, acceptance matrix, scope and evidence policy.
3. Start Prompt 01 by providing the original approved repository, exact current branch/SHA and scope confirmation. Run one numbered prompt at a time in order. Acknowledge actual gates; do not ask the implementation agent to blindly run all live prompts.
4. For each prompt, submit the exact prompt file and this pack's support references to the implementing agent. Use IMPLEMENTATION_REPORT_TEMPLATE.md. Require actual source/tests and sanitized evidence; owner accepts each checkpoint before proceeding.
5. All planned acceptance IDs begin NOT_RUN. Do not equate prompt completion, code merge, green CI, scanner absence or prior approval with closure. No unresolved P0/P1/P2 at unconditional freeze.

## Prompt sequence (24 numbered files, 243 mandatory criteria)

| # | Prompt | Finding(s) | Acceptance IDs | Criteria |
|---|---|---|---|---|
| 00 | [Orientation, pack verification and sequence](00_START_HERE.md) | Cross-cutting / all relevant | N01–N05 | 5 |
| 01 | [Master directive and release authority](01_MASTER_REMEDIATION_PROMPT.md) | Cross-cutting / all relevant | M01–M08 | 8 |
| 02 | [Exact baseline, inventories and safe red fixtures](02_BASELINE_AND_GUARDRAILS.md) | Cross-cutting / all relevant | B01–B10 | 10 |
| 03 | [Operator identity, dashboard authority and session security](03_OPERATOR_AUTHENTICATION_AND_AUTHORIZATION.md) | DB-02 | A01–A10 | 10 |
| 04 | [Unified file containment and guarded run admission](04_GUARDED_FILE_AND_RUN_ARTIFACT_ACCESS.md) | DB-01, DB-03 | F01–F12 | 12 |
| 05 | [SQL Agent explicit scope and metadata minimization](05_SQL_AGENT_SCOPE_AND_SECRET_MINIMIZATION.md) | DB-04, DB-07 | J01–J11 | 11 |
| 06 | [Authenticated encryption and safe connection configuration](06_AUTHENTICATED_MSSQL_TRANSPORT.md) | DB-05 | L01–L10 | 10 |
| 07 | [Indirect dependency safety and exact projections](07_INDIRECT_COMPUTED_READ_PROOF.md) | R-01 | S01–S10 | 10 |
| 08 | [Safe CSV cells and headers without semantic corruption](08_SPREADSHEET_SAFE_CSV_CONTRACT.md) | DB-06 | X01–X10 | 10 |
| 09 | [Privacy-first publication and reviewed typed values](09_DEFAULT_DENY_TYPED_VALUE_PUBLICATION.md) | DB-09 | P01–P12 | 12 |
| 10 | [Comparison evidence integrity and field gating](10_COMPARISON_EVIDENCE_REJECTION_AND_DELTAS.md) | R-02 | E01–E11 | 11 |
| 11 | [Cross-school permission-aware comparison](11_CROSS_SCHOOL_COVERAGE_AND_ABSENCE_PROOF.md) | R-03 | C01–C11 | 11 |
| 12 | [Bound comparison workload and private cache](12_COMPARISON_RESOURCE_AND_WORKER_BUDGETS.md) | DB-08 | Q01–Q11 | 11 |
| 13 | [Cross-domain integration and migration-free readers](13_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md) | Cross-cutting / all relevant | I01–I11 | 11 |
| 14 | [Independent tests and finding-to-acceptance mapping](14_TARGETED_REGRESSION_AND_TRACEABILITY.md) | Cross-cutting / all relevant | T01–T10 | 10 |
| 15 | [Version, operator/security contract and historical integrity](15_VERSION_DOCUMENTATION_AND_CURRENT_STATUS.md) | D-01, DB-02, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09 | D01–D09 | 9 |
| 16 | [Complete offline independent re-audit](16_FULL_OFFLINE_INDEPENDENT_REAUDIT.md) | Cross-cutting / all relevant | O01–O12 | 12 |
| 17 | [Exact candidate Git and Windows offline CI](17_WINDOWS_CI_AND_EXACT_CANDIDATE.md) | Cross-cutting / all relevant | W01–W09 | 9 |
| 18 | [Daybreak scan reconciliation and candidate closure](18_DAYBREAK_EXACT_CANDIDATE_RESCAN.md) | DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09 | Y01–Y09 | 9 |
| 19 | [Separately authorized DB1 bounded validation](19_LIVE_DB1_READONLY_VALIDATION.md) | R-01, DB-04, DB-05, DB-07, DB-09, R-03 | V01–V10 | 10 |
| 20 | [Separately authorized DB2 bounded validation](20_LIVE_DB2_READONLY_VALIDATION.md) | R-01, DB-04, DB-05, DB-07, DB-09, R-03 | Z01–Z10 | 10 |
| 21 | [Owner-approved real offline comparison and history](21_REAL_OFFLINE_CROSS_SCHOOL_AND_HISTORY_SMOKE.md) | R-02, R-03, DB-03, DB-08 | K01–K10 | 10 |
| 22 | [Guarded private export and regeneration smoke](22_GUARDED_EXPORT_REGENERATION_AND_PRIVATE_EVIDENCE.md) | DB-01, DB-03, DB-04, DB-06, DB-09 | U01–U11 | 11 |
| 23 | [Final fine-comb, post-merge and qualified freeze](23_INDEPENDENT_FINE_COMB_AND_FREEZE_GATE.md) | Cross-cutting / all relevant | G01–G11 | 11 |

## Critical approval boundary

01–16: authorized offline implementation and verification only; no database, real private artifacts or external scans. 17: explicit Git/CI authorization; 18: explicit Daybreak scan authorization (may consume allowance); 19 and 20: separate owner authorizations for DB1 and DB2, verified least-privilege reader and authenticated encryption, bounded read-only stages; 21: separately authorized private offline comparison and history; 22: separately authorized derivative/regeneration; 23: independent freeze recommendation and separate merge/release/deploy approvals. If any prerequisite is missing, record BLOCKED and stop.

## Supporting files

- SOURCE_AUDIT_REFERENCE.md — complete consolidated audit, all 29 history entries, exact CI, source delta, 12 findings and documentation action.
- SOURCE_FINDINGS_REFERENCE.md and DAYBREAK_FINDINGS_REGISTER.json — scope, canonical links, source anchors and closure owners.
- ACCEPTANCE_MATRIX.md / ACCEPTANCE_MATRIX.json / INITIAL_ACCEPTANCE_LEDGER.json — immutable criteria and starting status.
- DO_NOT_CHANGE_SCOPE.md, EVIDENCE_AND_RETEST_POLICY.md and OPERATOR_AUTHORIZATION_TEMPLATE.md — governance and evidence rules.
- SYNTHETIC_REGRESSION_CATALOG.md, IMPLEMENTATION_REPORT_TEMPLATE.md and FINAL_FREEZE_CHECKLIST.md — execution support.
- PACK_MANIFEST.json, PACK_CHECKSUMS.sha256 and VERIFY_PACK.md — integrity metadata.

## Preflight acceptance

| ID | Mandatory criterion | Initial status |
|---|---|---|
| N01 | All 39 files in the verified manifest inventory present, and every pack checksum verifies. | NOT_RUN |
| N02 | Read start, master, source audit, findings, scope and evidence policy; user confirms this is the Database_Discovery_Tool project. | NOT_RUN |
| N03 | Current repo access, candidate baseline and user authorization boundaries acknowledged; no assumption that historical freeze is current approval. | NOT_RUN |
| N04 | Prompt order, mandatory acceptance statuses and stop/decision rules understood. | NOT_RUN |
| N05 | No implementation, Git changes, paid scan, real DB connection, private evidence access or publication attempted. | NOT_RUN |

**STOP:** Confirm pack integrity, repo and scope with owner before Prompt 01.
