#SchoolERPMSSQLDocumenterv3.1.3—consolidatedpost-mergerepositoryandDaybreak audit

**Audit date:** 30 December 2026 (IST)  
**Repository:** [Prajnanabodhini/Database_Discovery_Tool](https://github.com/Prajnanabodhini/Database_Discovery_Tool)  
**Default branch:** `main`  
**Pinned HEAD:** [`3e01bb90cd7194af8dc9d92f44371aa60ef86393`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/3e01bb90cd7194af8dc9d92f44371aa60ef86393)  
**Root tree:** `3db066558d7acb106dd95b1a00b1c56ecf4eac98`  
**Previous independently audited baseline:** [`f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b)

## 1. Executive result

**INDEPENDENT RECOMMENDATION: HOLD UNCONDITIONAL FREEZE — targeted remediation required.**

The v3.1.3 cycle is merged, its latest Windows offline CI is green, and the repository now records a formal owner-approved freeze with specific exceptions. The code is materially improved over v3.1.2. Nevertheless, the completed Daybreak scan on the exact current SHA reports nine findings (five HIGH, four MEDIUM), and three independently reproduced synthetic checks expose one P1 read-boundary gap and two P2 comparison-evidence gaps. Together these yield twelve substantive remediation findings plus one documentation item. These are not assertions of actual cross-database access, PII exposure, or an incorrect historical school comparison. No production SQL or actual school data was accessed.

| Measure | Verified result |
|---|---|
| Current repository history | 29 reachable commits, 5 actual multi-parent merges |
| New since v3.1.2 baseline | 10 commits, 3 merges, 93 paths (44 added, 49 modified; +9,047 / −458 lines); no deletes |
| Current tracked files | 292 regular file blobs, 40,050 text lines; every Git SHA-1 blob verified, zero mismatches |
| Remote branches | 5; all five tips are ancestors of current main (including main itself) |
| Pull requests | #1, #2, #3 all closed and merged; none open in returned complete PR listing |
| Current release | Product v3.1.3 / Python package 0.3.3. No GitHub Releases returned; tag endpoints unavailable (404), so tags not independently confirmed. |
| Latest Windows CI | [Run 52616485474](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/52616485474/job/162819732907), 335 passed + 393 subtests; all steps green, no live selection |
| Local verification | 86 focused unittest tests passed; source compileall passed; 37/37 registered SQL strings passed dry-run, connection_attempted=false |
| Prompt pack | All 30 checksum entries verified; all 31 files identical to the original local v3.1.3 pack |
| New findings | Daybreak: 5 HIGH and 4 MEDIUM; independent: R-01 P1, R-02/R-03 P2; combined proposed remediation priorities 6 P1 and 6 P2; D-01 status/docs |
| Repository changes made by auditor | None; no writes to Git, DB connections, authorization changes, or access to private runtime evidence |

## 2. Scope, evidence and boundaries

This review enumerated the entire reachable main history and visible branch tips, read all 10 newly merged commit records and changed-file inventories, checked the PR list and exact-CI logs, fetched the complete pinned current tree, and independently matched every blob hash. The prior v3.1.2 audit is the baseline for this delta review; the 19 older commits were inventoried and their merge ancestry reconciled rather than individually re-running every historic revision. The complete current snapshot was available for static inspection; priority was given to changed production paths, existing read-only boundaries, previous findings, regression tests, platform CI and freeze evidence. This is a bounded security/quality audit, not proof that all possible bugs are absent.

The local execution environment lacked pytest, Flask and editable installation metadata. A broad unittest discovery attempted 266 test entries, yielding 11 environment-related errors (missing imports/package metadata); it cannot be called a full-suite pass. The separate focused 86-case test invocation succeeded without those dependencies. The complete Windows suite result was obtained from actual GitHub Actions logs, not inferred from the repository's report. Synthetic reconstructions used temporary directories and mocked driver calls only; no live MSSQL service was contacted.

## 3. Git history, branch and merge reconciliation

### 3.1 The 10 commits since v3.1.2

GitHub compare reports current head 10 commits ahead and 0 behind baseline; merge base equals baseline. [Exact compare](https://github.com/Prajnanabodhini/Database_Discovery_Tool/compare/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b...3e01bb90cd7194af8dc9d92f44371aa60ef86393).

| Commit | Files | Subject |
|---|---:|---|
| [`3e01bb90cd`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/3e01bb90cd7194af8dc9d92f44371aa60ef86393) | 1 | 0 | 0 | Merge sanitized v3.1.3 audit evidence |
| [`1a05b26e6e`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/1a05b26e6e7afc346461140b6e1c1103153069c0) | 1 | 0 | 0 | docs: publish sanitized v3.1.3 audit evidence |
| [`21e2db828e`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/21e2db828ef0b9b4fdf7fd3ff0b28c152d44155c) | 1 | 0 | 0 | Merge v3.1.3 pre-DB1 sign-off verification |
| [`e8a25b94af`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/e8a25b94af8964a160a238a5ed21536227a1b008) | 1 | 0 | 0 | docs: verify the original v3.1.3 pre-DB1 sign-off |
| [`2b7a415813`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/2b7a415813d588c008596f338d84a9b7657f6c10) | 2 | 0 | 0 | fix(publication): support repeated distribution values |
| [`473dd299b4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/473dd299b4e599e25b0345a7664c8883814e7a13) | 92 | 0 | 0 | merge: complete v3.1.3 remediation and Prompt 15 validation |
| [`6817c3eaed`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/6817c3eaed5607f72dd0889b374c3ec0c3d977c4) | 12 | 0 | 0 | fix: bound offline comparison memory and isolate exports |
| [`6f5d08fd46`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/6f5d08fd46cd6ee88ee32ab87f084df4506ffec7) | 1 | 0 | 0 | ci: preserve remediation pack line endings |
| [`b9fc37b0a8`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/b9fc37b0a85cacf1e524f107a17e1d984fddfd8a) | 47 | 0 | 0 | fix: complete v3.1.3 offline remediation candidate |
| [`87d5d6fde4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/87d5d6fde48675f29b1935d97a970a273f459d79) | 42 | 0 | 0 | fix: fail closed for indirect computed expressions and missing read roots |

File counts are the connector’s returned commit inventory; per-commit added/deleted counts were not supplied. The baseline-to-head aggregate in section 1 and appendix A is independently verified; merge rows overlap with the individual commits (do not sum them).

### 3.2 Merge topology and PRs

| Merge | Parent 1 | Parent 2 | Meaning |
|---|---|---|---|
| [`7259de1ebf`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/7259de1ebf) | e218823780 | 3afe99bd8c | v3.1.1 hardening, PR [#1](https://github.com/Prajnanabodhini/Database_Discovery_Tool/pull/1) |
| [`f5cb2f43fc`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/f5cb2f43fc) | 7259de1ebf | fba0f8d522 | v3.1.2 freeze merge |
| [`473dd299b4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/473dd299b4) | f5cb2f43fc | 6817c3eaed | v3.1.3 remediation and Prompt 15 merge, not a distinct PR in the returned list |
| [`21e2db828e`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/21e2db828e) | 2b7a415813 | e8a25b94af | pre-DB1 sign-off verification, PR [#2](https://github.com/Prajnanabodhini/Database_Discovery_Tool/pull/2) |
| [`3e01bb90cd`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/3e01bb90cd) | 21e2db828e | 1a05b26e6e | sanitized audit evidence, PR [#3](https://github.com/Prajnanabodhini/Database_Discovery_Tool/pull/3) |

The product-code freeze checkpoint is `2b7a415813d588c008596f338d84a9b7657f6c10` (23 December). [Compare checkpoint to current main](https://github.com/Prajnanabodhini/Database_Discovery_Tool/compare/2b7a415813d588c008596f338d84a9b7657f6c10...3e01bb90cd7194af8dc9d92f44371aa60ef86393) shows exactly two documentation paths changed, +72 lines, no deletions: V3_1_3_AUDIT_EVIDENCE.md and V3_1_3_REMEDIATION_REPORT.md. Therefore current source/tests/workflow are identical to that checkpoint, but the full repository SHA/tree is different. Latest main's own CI is green.

| Branch | Tip | Reachable from main |
|---|---|---|
| `docs/v3.1.3-audit-evidence` | `1a05b26e6e7afc346461140b6e1c1103153069c0` | Yes |
| `docs/v3.1.3-original-w06-signoff` | `e8a25b94af8964a160a238a5ed21536227a1b008` | Yes |
| `main` | `3e01bb90cd7194af8dc9d92f44371aa60ef86393` | Yes |
| `v3.1.1-hardening` | `fba0f8d52234b1f8bc0d953074786a560f2bf609` | Yes |
| `v3.1.3-remediation` | `6817c3eaed5607f72dd0889b374c3ec0c3d977c4` | Yes |

### 3.3 Commit chronology (all 29 reachable commits)

| # | Commit | Commit time (UTC) | Parent(s) | Subject |
|---:|---|---|---|---|
| 1 | [`3e01bb90cd`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/3e01bb90cd7194af8dc9d92f44371aa60ef86393) | 2026-12-29 21:21:36 UTC | 21e2db828e, 1a05b26e6e | Merge sanitized v3.1.3 audit evidence |
| 2 | [`1a05b26e6e`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/1a05b26e6e7afc346461140b6e1c1103153069c0) | 2026-12-29 21:20:09 UTC | 21e2db828e | docs: publish sanitized v3.1.3 audit evidence |
| 3 | [`21e2db828e`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/21e2db828ef0b9b4fdf7fd3ff0b28c152d44155c) | 2026-12-29 21:04:56 UTC | 2b7a415813, e8a25b94af | Merge v3.1.3 pre-DB1 sign-off verification |
| 4 | [`e8a25b94af`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/e8a25b94af8964a160a238a5ed21536227a1b008) | 2026-12-29 21:02:58 UTC | 2b7a415813 | docs: verify the original v3.1.3 pre-DB1 sign-off |
| 5 | [`2b7a415813`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/2b7a415813d588c008596f338d84a9b7657f6c10) | 2026-12-23 19:08:12 UTC | 473dd299b4 | fix(publication): support repeated distribution values |
| 6 | [`473dd299b4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/473dd299b4e599e25b0345a7664c8883814e7a13) | 2026-12-23 17:03:25 UTC | f5cb2f43fc, 6817c3eaed | merge: complete v3.1.3 remediation and Prompt 15 validation |
| 7 | [`6817c3eaed`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/6817c3eaed5607f72dd0889b374c3ec0c3d977c4) | 2026-12-23 17:02:47 UTC | 6f5d08fd46 | fix: bound offline comparison memory and isolate exports |
| 8 | [`6f5d08fd46`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/6f5d08fd46cd6ee88ee32ab87f084df4506ffec7) | 2026-12-22 21:18:50 UTC | b9fc37b0a8 | ci: preserve remediation pack line endings |
| 9 | [`b9fc37b0a8`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/b9fc37b0a85cacf1e524f107a17e1d984fddfd8a) | 2026-12-22 16:41:04 UTC | 87d5d6fde4 | fix: complete v3.1.3 offline remediation candidate |
| 10 | [`87d5d6fde4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/87d5d6fde48675f29b1935d97a970a273f459d79) | 2026-12-17 15:18:29 UTC | f5cb2f43fc | fix: fail closed for indirect computed expressions and missing read roots |
| 11 | [`f5cb2f43fc`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b) | 2026-12-17 04:39:34 UTC | 7259de1ebf, fba0f8d522 | merge: freeze MSSQL documenter v3.1.2 |
| 12 | [`fba0f8d522`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/fba0f8d52234b1f8bc0d953074786a560f2bf609) | 2026-12-17 04:27:19 UTC | 2ae82f39a8 | docs: record green v3.1.2 freeze gate |
| 13 | [`2ae82f39a8`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/2ae82f39a8dff434fcef15f70dd6af3a41a98afb) | 2026-12-17 04:13:23 UTC | 6d0e6179a2 | docs: record v3.1.2 final audit and freeze recommendation |
| 14 | [`6d0e6179a2`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/6d0e6179a2ef5d740a13b02c1515cb045fccb5e0) | 2026-12-16 22:35:23 UTC | c710aedd27 | docs: record final Prompt 00-15 remediation evidence |
| 15 | [`c710aedd27`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/c710aedd27fe56b768876de71da2a96061520dcb) | 2026-12-15 23:33:40 UTC | 7e9c7c402a | fix: harden v3.1.2 export publication boundary |
| 16 | [`7e9c7c402a`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/7e9c7c402a532f2558eee65a890d0ba7a42e1b5c) | 2026-12-14 22:06:34 UTC | 0d146b0459 | docs: record corrected exact-sha Windows CI gate |
| 17 | [`0d146b0459`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/0d146b04594262d22abd57ff4e50d802cd1233cf) | 2026-12-14 22:04:13 UTC | a4e780dfc2 | fix: correct SQL Server RLS catalogue contract |
| 18 | [`a4e780dfc2`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/a4e780dfc24d35a987d51102fc68441d5da73fcd) | 2026-12-14 12:42:39 UTC | 4b4245fe5c | docs: record exact-sha Windows CI gate |
| 19 | [`4b4245fe5c`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b) | 2026-12-14 12:38:40 UTC | 3afe99bd8c | fix: complete v3.1.2 remediation candidate |
| 20 | [`7259de1ebf`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/7259de1ebfc32aee6b24105685de40fc7edcb760) | 2026-09-07 16:55:28 UTC | e218823780, 3afe99bd8c | Merge pull request #1 from Prajnanabodhini/v3.1.1-hardening |
| 21 | [`3afe99bd8c`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/3afe99bd8cc00b21b0b625c3ee735ba77f37f31c) | 2026-09-07 16:38:48 UTC | 1dc8825c24 | docs: freeze v3.1.1 hardening evidence |
| 22 | [`1dc8825c24`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/1dc8825c2445342e44ee59ca609770284ffd8d3b) | 2026-09-07 16:10:03 UTC | d47dd7b2cd | fix: contain initial discovery run roots |
| 23 | [`d47dd7b2cd`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/d47dd7b2cd53a25db6fccbb119b2fe219e2e8c1d) | 2026-09-07 11:56:58 UTC | 37cf80a0d2 | docs: record green v3.1.1 offline gate |
| 24 | [`37cf80a0d2`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/37cf80a0d28f4fef32101fd74693607469e06103) | 2026-09-07 11:53:01 UTC | e3041accb9 | feat: complete v3.1.1 hardening fixes |
| 25 | [`e3041accb9`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/e3041accb980e8db9af39ad968cdac5422328daa) | 2026-09-07 06:01:00 UTC | cfddd59156 | docs: record green Windows CI gate |
| 26 | [`cfddd59156`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/cfddd59156ff495e3ba84c580c2d076305212c8d) | 2026-09-07 05:58:26 UTC | e218823780 | fix: canonicalize Windows CI path assertions |
| 27 | [`e218823780`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/e2188237809efdcc324a79930640628a3975c8d6) | 2026-09-07 02:47:39 UTC | 54477bbea4 | docs: record v3.1 validation and freeze readiness |
| 28 | [`54477bbea4`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/54477bbea476c4786c7285a9c8fd8075d04f13be) | 2026-09-07 01:48:34 UTC | 1c608d12d7 | Version 3.1 Implementation Completed |
| 29 | [`1c608d12d7`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/1c608d12d7c0f107931144dbbdc4e536865ab546) | 2026-09-05 16:11:29 UTC | — | First Commit |

## 4. CI verification

Actual job logs for each new remediation or main candidate were inspected. The line-ending checksum failure on the first combined candidate was real and was corrected by `.gitattributes` in the following commit. The final standalone publication fix increased the suite by one test. No failed CI remains on current main.

| Run | SHA | Branch | Conclusion | Actual result |
|---|---|---|---|---|
| [52616485474](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/52616485474) | `3e01bb90cd` | main | SUCCESS | 335 passed, 393 subtests (12.72 s) |
| [52613566997](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/52613566997) | `21e2db828e` | main | SUCCESS | 335 passed, 393 subtests passed in 12.50s |
| [51415031970](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51415031970) | `2b7a415813` | main | SUCCESS | 335 passed, 393 subtests passed in 10.58s |
| [51389559178](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51389559178) | `473dd299b4` | main | SUCCESS | 334 passed, 393 subtests passed in 11.42s |
| [51389265848](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51389265848) | `6817c3eaed` | v3.1.3-remediation | SUCCESS | 334 passed, 393 subtests passed in 11.58s |
| [51172553772](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51172553772) | `6f5d08fd46` | v3.1.3-remediation | SUCCESS | 332 passed, 393 subtests passed in 12.85s |
| [51112719660](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/51112719660) | `b9fc37b0a8` | v3.1.3-remediation | FAILURE | 1 failed, 331 passed, 393 subtests passed in 12.57s |
| [50086665244](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/50086665244) | `87d5d6fde4` | v3.1.3-remediation | SUCCESS | 285 passed, 362 subtests passed in 6.69s |
| [49977466701](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/49977466701) | `f5cb2f43fc` | main | SUCCESS | 279 passed, 359 subtests (previous audit) |

The workflow uses Windows/Python 3.11, installs project test extras, compiles/imports the program, executes `pytest -q -p no:cacheprovider -m "not live" tests`, and checks that `output/` and `git_export/` were absent before and after. The latest exact-head job passed all ten listed steps. CI is necessary but did not exercise the new adversarial reproductions below.

## 5. Prior v3.1.2 audit findings: closure review

| Prior finding | Code/regression evidence | Independent disposition |
|---|---|---|
| B-01 P1: fabricated root; indirect computed expression chain | Explicit root match, resolved projection, dependency traversal, RLS denial; targeted tests for root mismatch, direct computed→UDF→remote path, driver-zero denial all passed | **Partially closed**; original reproducer fixed, R-01 remains at synonym-to-table with missing proof |
| B-02 P1: unreviewed arbitrary text in native typed profile publication | Typed native lexical/range/provenance admission; source manifest/checksum validation; independent stage audit; policy precedence; repeated distributions corrected in 2b7a415813 | **Original reproducer and targeted suite passed**; the original arbitrary-text defect was not reproduced; Daybreak DB-09 separately identifies the remaining exact Unknown typed-value publication policy risk |
| B-03 P2: cross-school visibility mismatch suppresses aligned fields | Source/principal/permission separation, exact logical identity, pair-specific chronology, observed comparison tests passed | **Partial closure**; R-03 demonstrates falsely proven absence with LIMITED coverage |
| B-04 P2: failed/partial profile classified as complete | Canonical error stage/identity and explicit row/field evidence; producer-loader verification; semantic comparison tests passed | **Original profile reproducer fixed**; R-02 finds adjacent comparison branches bypassing category rejection |
| B-05 P2: whitespace/case-insensitive definition digest hides text changes | Versioned exact captured definition fingerprint; legacy, malformed, empty and redacted distinctions; all four producers; synthetic regressions passed | **Original reproducer fixed**; category rejection must also govern definition diff branch (R-02) |

The protected scope remains recognizably the same: allowlisted database roots and registered SQL; final cursor validation and callsite proof; four mode ceilings; rollback/close lifecycle; masking and four publication policies; derivative/source separation; local Web UI; offline two/three-run comparison. The tracked tree contains no real .env, output or git_export trees, ZIP/archive, DB backup/data, or log file by filename/suffix scan, and no symlinks/submodules (all blobs regular 100644). This does not prove arbitrary secret strings are absent.

## 6. New confirmed findings

### R-01 — P1: missing dependency proof behind a local synonym can reach sample driver

**Affected:** [profiling/read_safety.py lines 335–339](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/read_safety.py#L335-L339), [lines 385–392](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/read_safety.py#L385-L392), [lines 415–445](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/read_safety.py#L415-L445); production sample path [profiling/stages.py](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py).

**Reproduction (synthetic, no driver/DB):** Construct a complete-looking catalog with a view projecting DerivedValue from a local synonym; synonym points to local BaseTable, whose column catalogue identifies DerivedValue as computed. Supply the view→synonym dependency and omit the computed expression dependency (incomplete dependency visibility). Invoke the real `SequentialRun.prompt08_samples()` with full-readonly mode, sample_views=true, sample_tables=false, and mock fetch_dynamic returning an empty list.

**Actual:** BaseTable skipped, but ComputedView status EMPTY and no safety reason; mocked driver called once. Direct table references with unknown minor attribution resolve all computed IDs; synonym resolution instead forwards relevant_columns=None. That skips the proof requiring dependency rows for selected computed columns.

**Expected:** Dependency graph must deny unproven computed expressions, including synonym chains, with no sample driver call. A local synonym does not itself prove that evaluating a target computed expression stays within the database. The present reproduction proves a fail-open eligibility decision, not remote SQL execution or actual disclosure. If complete catalog rows prove local computed dependencies or only confirmed physical columns are read, appropriate positive cases must keep working.

**Remediation:** Represent explicit physical count-only vs unknown projection distinctly; normalize synonym-to-table targets through the same full computed-column proof as direct table references, requiring complete column evidence and anchored attribution; reject unknown graph/columns/opaque programmatic leaves; exercise actual production sample/profile/count/relationship paths and local positive controls. Never enable live full-readonly solely to test this.

### R-02 — P2: invalid or duplicate source rows still generate comparison deltas

**Affected:** [comparison/engine.py lines 212–224](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/engine.py#L212-L224), [comparison/diff.py lines 269–325](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L269-L325), [lines 421–435](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L421-L435).

**Reproduction:** Create two synthetic source runs with valid metadata/contract and row-count CSVs. A has duplicate exact table identity, row_count 10 and then 11; B contains one row for the same identity, count 20. All diagnostic row_count_type values are EXACT. Call the real compare_run_paths for the two sources.

**Actual:** Engine correctly sets A's row_counts evidence FAILED due to a duplicate comparison identity. Yet the comparison row is CHANGED and reports B_MINUS_A=9.0, B_MINUS_A_PERCENT=81.81818181818181, because the identity dictionary silently retains 11 and the compatibility-companion branch never consults the rejected category observation. Other special branches (definition fingerprints and omitted-field logic) also bypass the shared category observation check; this specific reproduced case is the numeric row-count branch.

**Expected:** FAILED/ambiguous evidence must not support CHANGED/UNCHANGED or numeric delta; record NOT_COMPARABLE with reason, preserve uncertainty, never use last-wins duplicate values. Partial but valid observations should remain comparable where positive field evidence permits.

**Remediation:** Centralize a positive aligned-row observation check before every special comparison branch, ensure duplicate identities fail without silently promoting a row, propagate category/field rejection to pair status/deltas/definition notes/summary, and regression-test direct, isolated, Web, JSON/CSV/HTML and both/history pair modes.

### R-03 — P2: LIMITED permission coverage incorrectly proves cross-source absence

**Affected:** [comparison/source_identity.py lines 51–66](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/source_identity.py#L51-L66); [reporting/stages.py lines 78–85](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/reporting/stages.py#L78-L85); [comparison/availability.py lines 583–586](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/availability.py#L583-L586); [comparison/diff.py lines 49–64](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L49-L64).

**Reproduction:** Create two distinct source identities via the actual build_source_identity producer. A has both capabilities granted and contains a synthetic column; B has both VIEW DEFINITION and database SELECT denied and a queried header-only column catalogue. For each source use the reporting stage's visibility_scope construction (coverage fingerprint or UNKNOWN), then the actual build_availability_document and compare_run_paths.

**Actual:** Source B identity reports LIMITED. Because its non-empty coverage fingerprint is treated as known visibility scope, category columns becomes AVAILABLE_COMPLETE and absence_supported=true. The cross-source row returns ONLY_IN_A, absence_status=PROVEN: "The absent side has complete source-local coverage and exact logical mapping."

**Expected:** B's limited visibility does not prove absence. Use PRESENT_ONLY_ON_A_OBSERVED / absence UNKNOWN (or appropriate non-comparable reason), while still comparing reliable fields directly observed in both sources. A principal hash or known-permission-state hash is not positive completeness. This is directly important for drawing Chikhali/Shirgaon schema differences.

**Remediation:** Separate coverage identity from scope/completeness eligibility; evaluate actual capabilities and category/query/identity errors before absence can be proved, revalidate persisted contracts conservatively, and require a positive missing-side proof in cross-source and unordered/history pair branches. Test both denied/unknown/partial controls and genuine positively complete structural presence differences.

### D-01 — Documentation status reconciliation (lower priority)

README's "Current v3.1.3 remediation candidate status" still says Prompts 11–17 own outstanding gates. The implementation report opens with an uncommitted Prompt 11 candidate and a not-ready verdict and concludes its historical section "Prompt 12 has not started," then appends the newer freeze follow-up. V3_1_3_AUDIT_EVIDENCE.md explicitly records the later qualified freeze. Preserve historical evidence; add one clearly dated authoritative current-status top section or pointer for operators, with exceptions and exact source/HEAD. Do not rewrite immutable prompt packs or historical records. This is not a new P1/P2 defect.

## 7. Acceptance and actual run evidence

The immutable pack contains 156 mandatory IDs. The repository's [sanitized evidence ledger](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/V3_1_3_AUDIT_EVIDENCE.md) records **152 PASS, 3 owner-approved reader exceptions, 1 exception-qualified reconciliation**. The three exceptions are V01, V09 and F05 (same underlying verified least-privilege reader requirement across the respective gates); F09 is exception-qualified. W06 original pre-DB1 sign-off was recovered and documented in PR #2; current Git record links to the original checkpoint `6f5d08fd46cd6ee88ee32ab87f084df4506ffec7` and its successful 332/393 Windows job. The original approval exchange is private and was not independently read.

| Gate | What independently verified | What remains a reported/private claim |
|---|---|---|
| Prompts 00–12 | Pack byte-identical, all 30 hashes pass; current source, focused suite and exact CI job logs reviewed | Detailed individual historical red/green evidence beyond repository records |
| 13 and 14 | Ledger records separately authorized DB1/DB2 metadata, metadata+logic and bounded safe-profile gates | Original private reader exceptions, run artifacts, connection proof, live query scope and owner authorization; no live re-run by this audit |
| 15 | Code implements cross-source comparator and isolated worker; locally verified a synthetic direct/isolated JSON-normalized result equality and unchanged source files | Actual DB1-vs-DB2 smoke and its large-corpus resource envelope/private data results |
| 16 | Publication synthetic tests, repeated distributions, and isolated export smoke (JSON/CSV/HTML) passed | Four original guarded derivatives and independent private audits are retained locally; actual DB-specific evidence not available |
| 17 | 2b7a415813 code checkpoint and current exact CI green; documentation merge and ledger verified | Seven local record fingerprints identify private records but no originals available for byte verification; formal owner approval is reported, not independently reproduced |

No original acceptance criterion should be silently upgraded from exception to unconditional PASS. In light of R-01–R-03, relevant S/C/E/I/O/Q/F criteria need independent re-adjudication; the previously signed approval record should be preserved, not overwritten. The owner-approved exception to least privilege is not authorization for this auditor to access DBs or a justification to relax fail-closed code.

## 8. Recommended next cycle

1. Protect the current main history and freeze record; no revert or force-push is recommended based solely on this audit.
2. Start a narrowly scoped v3.1.4 remediation branch (if owner approves), first adding an exact red regression for each of R-01, R-02 and R-03. Preserve protected scope, original prompt pack and all historical evidence.
3. Fix R-01 first and independently demonstrate zero mocked dynamic-driver calls when computed dependencies are unproved through synonyms or other indirect targets; retain legitimate known-local reads. Fix R-02 and R-03 with explicit observation and positive absence proofs.
4. Re-run old and new targeted tests and full offline suite; verify identical candidate SHA and green Windows CI; inspect the actual logs and artifacts rather than merely report test counts.
5. With separately recorded owner authorization only, rerun affected bounded local validation for DB1 then DB2 (as necessary), compare verified outputs offline and revalidate guarded derivatives; do not infer school mapping or execute full-readonly by default. Preserve all original source runs.
6. Reconcile acceptance ledger, prior exceptions, current status documentation and exact-head freeze decision. No unconditional freeze while reproducible P1/P2 defects remain.

The broader School ERP unification project should use observed structural differences and explicit uncertainty, not treat a blank catalogue as proof of non-existence. The tool remains a documentation/discovery utility, not a schema migration or ERP code-merge engine.

## 9. Daybreak Defense Factory scan reconciliation

The owner asked to include the completed scan. The connected service was read, not relaunched. Repo: Prajnanabodhini/Database_Discovery_Tool; target exactly `3e01bb90cd7194af8dc9d92f44371aa60ef86393` (same as independently pinned main). Run `wfr_10fea0cbd46280ff3cfff1fdec5b0534e5b33cf214d96f21c7a08a52ad027b97`; output `wfo_c9dfe244ea70353cbd93c6ea0860a3ae329111fd0e58b159431c36b46f5cdd7f`; completed 2026-12-29T23:44:33.195122Z (UTC); result status completed; no output-validation warning returned. All pages of findings were retrieved (9, next cursor null). Each finding detail was read and matched to its source locations and canonical ID. The scanner recorded 5 HIGH and 4 MEDIUM; all nine were NEW at read time. All nine underlying repository-evidence validation dispositions were accepted **on static source review**; DB-01 has medium confidence and the others high. The top-level separate validation record was null; accepted static evidence is not proof of runtime exploitation. No scan or status action was taken.

Severity is the scanner's severity. P1/P2 is the remediation-pack priority proposed by this audit, not a Daybreak status update. The independent R-01–R-03 findings concern different missing dependency and comparison-integrity logic; no duplicate finding count is intended. DB-01 and DB-03 share a containment domain and DB-04/DB-07 an Agent domain, but are distinct controls with separate acceptance criteria. DB-09 extends B-02's typed-admission fix by requiring proof of non-sensitivity, not merely lexical type validity.

| ID | Scanner finding | Severity | Confidence | Priority |
|---|---|---|---|---|
| DB-01 | [Guard file access across validation/use](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f) | HIGH | medium | P1 |
| DB-02 | [Authenticate and authorize the local operator](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19) | HIGH | high | P1 |
| DB-03 | [Contain all run descendant reads](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886) | HIGH | high | P1 |
| DB-04 | [Minimize SQL Agent metadata persistence](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a) | HIGH | high | P1 |
| DB-05 | [Secure authenticated SQL transport](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269) | HIGH | high | P1 |
| DB-06 | [Spreadsheet-safe serialization contract](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e) | MEDIUM | high | P2 |
| DB-07 | [Make SQL Agent scope separate and explicit](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6) | MEDIUM | high | P2 |
| DB-08 | [Bound comparison resources and cached results](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd) | MEDIUM | high | P2 |
| DB-09 | [Default deny exact values without reviewed publication authorization](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580) | MEDIUM | high | P2 |

### DB-01 — Guard file access across validation/use

- **Original scanner title:** Symlink-swap races can make file routes disclose arbitrary app-readable files
- **Finding:** [acf_95f2bbae1aca8870e8b51ed71a5f292f](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f); HIGH, medium confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/web/file_browser.py:38-56`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/file_browser.py#L38-L56), [`src/mssql_database_documenter/web/routes.py:37-55`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/routes.py#L37-L55), [`src/mssql_database_documenter/web/renderers.py:98-129`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/renderers.py#L98-L129).
- **Defensive remediation:** Resolve and read an immutable, verified handle; reject link/reparse and nonregular targets at every boundary, enforce root ownership and secure Windows semantics, fail closed when verification unsupported. Test with temporary harmless files and deterministic mocked boundary changes.
- **Qualification:** Conditional on lower-trust root write access or supported link mechanisms; no timing-dependent race reproduced in this audit.

### DB-02 — Authenticate and authorize the local operator

- **Original scanner title:** Any local process can reuse the dashboard’s database and evidence authority
- **Finding:** [acf_182d2a9a24d71daf8feb0f5782470e19](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19); HIGH, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/web/security.py:34-46`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/security.py#L34-L46), [`src/mssql_database_documenter/web/templates/base.html:6-6`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/templates/base.html#L6-L6), [`src/mssql_database_documenter/web/api.py:97-142`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/api.py#L97-L142), [`src/mssql_database_documenter/web/routes.py:46-55`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/routes.py#L46-L55).
- **Defensive remediation:** Keep loopback, origin, CSRF and action allowlist; require independent operator authentication before private reads or jobs, use short-lived scoped sessions and enforce authorization uniformly in production routes and worker admission. Verify unauthenticated requests are denied.
- **Qualification:** Loopback is not identity authentication. Risk depends on local trust boundary and filesystem/OS isolation; do not assume shared workstation safe.

### DB-03 — Contain all run descendant reads

- **Original scanner title:** Comparison follows run-internal symlinks and returns arbitrary app-readable files
- **Finding:** [acf_982799ee09e6ae5bfecc1293e83e0886](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886); HIGH, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/web/file_browser.py:102-105`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/file_browser.py#L102-L105), [`src/mssql_database_documenter/comparison/loaders.py:38-62`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/loaders.py#L38-L62), [`src/mssql_database_documenter/comparison/engine.py:112-115`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/engine.py#L112-L115), [`src/mssql_database_documenter/comparison/diff.py:437-440`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L437-L440), [`src/mssql_database_documenter/web/compare_api.py:51-70`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L51-L70).
- **Defensive remediation:** Apply shared guarded artifact admission to loader, comparison, report regeneration and browser; verify manifest, checksums, regular files and containment before worker and at actual read. Recheck source identity at completion and prevent outside-file content in results.
- **Qualification:** Source-backed descendant read issue; platform-specific link/reparse functionality and lower-trust write access matter.

### DB-04 — Minimize SQL Agent metadata persistence

- **Original scanner title:** Unrecognized SQL Agent credentials can be persisted and exposed through the local UI
- **Finding:** [acf_30e2e0e63d5421b1e3d509761803e35a](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a); HIGH, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/programmable_queries.py:131-143`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/programmable_queries.py#L131-L143), [`src/mssql_database_documenter/lineage/agent.py:34-43`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L34-L43), [`src/mssql_database_documenter/lineage/agent.py:118-127`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L118-L127), [`src/mssql_database_documenter/lineage/agent.py:320-360`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L320-L360), [`src/mssql_database_documenter/lineage/stages.py:251-264`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/stages.py#L251-L264).
- **Defensive remediation:** Persist only approved metadata, safe structural references and command hashes, not raw command text or arguments; treat unknown command forms conservatively, redact metadata and error/log paths, verify no canary leaks.
- **Qualification:** No real job commands or credentials inspected. Potential impact depends on job visibility and content.

### DB-05 — Secure authenticated SQL transport

- **Original scanner title:** Default MSSQL settings expose credentials and raw discovery data to network interception
- **Finding:** [acf_9aa1a3a1ee145556e308a4853ea16269](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269); HIGH, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`.env.example:12-13`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/.env.example#L12-L13), [`src/mssql_database_documenter/config.py:173-183`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L173-L183), [`src/mssql_database_documenter/connection.py:25-40`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/connection.py#L25-L40), [`src/mssql_database_documenter/profiling/stages.py:213-238`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py#L213-L238).
- **Defensive remediation:** Secure defaults: encrypted connection with verified server certificate; reject insecure remote configurations automatically, preserve explicit documented local policy only after owner approval; validate configuration before connection.
- **Qualification:** Actual SQL Server configuration and network unverified. Do not alter credentials, server certificates or server settings without authorization.

### DB-06 — Spreadsheet-safe serialization contract

- **Original scanner title:** Database-controlled CSV values and headers can execute formulas in downstream spreadsheets
- **Finding:** [acf_e5de699824b81f41c0a26b24d59ee57e](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e); MEDIUM, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/profiling/sensitivity.py:126-146`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/sensitivity.py#L126-L146), [`src/mssql_database_documenter/runtime.py:30-36`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/runtime.py#L30-L36), [`src/mssql_database_documenter/profiling/stages.py:182-248`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py#L182-L248), [`src/mssql_database_documenter/git_export.py:438-467`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/git_export.py#L438-L467), [`src/mssql_database_documenter/evidence_safety.py:244-258`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/evidence_safety.py#L244-L258).
- **Defensive remediation:** Neutralize or reject formula-like headers and cells at spreadsheet-facing output boundaries, including dynamically generated sample headers; independent validator checks both. Preserve canonical logical identities and exact comparison semantics with versioned encoding.
- **Qualification:** Depends on opening output in a formula-capable downstream client. Do not execute formulas; use harmless synthetic strings.

### DB-07 — Make SQL Agent scope separate and explicit

- **Original scanner title:** Default SQL Agent discovery reads outside the configured database allowlist
- **Finding:** [acf_a64903b06aa2671a718322306c62cbe6](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6); MEDIUM, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/config.py:116-116`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L116-L116), [`src/mssql_database_documenter/programmable_queries.py:131-143`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/programmable_queries.py#L131-L143), [`src/mssql_database_documenter/safety.py:112-149`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/safety.py#L112-L149), [`src/mssql_database_documenter/lineage/stages.py:251-264`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/stages.py#L251-L264).
- **Defensive remediation:** Default SQL Agent discovery off; require explicit, bounded, separately authorized system-catalog scope; final SQL policy enforces current database or exact approved registered metadata capability. Record disabled/denied/unsupported states distinctly.
- **Qualification:** Read-only query is project-owned, but system database metadata is outside ordinary configured application DB scope.

### DB-08 — Bound comparison resources and cached results

- **Original scanner title:** Unbounded comparison work lets a local client exhaust workstation resources
- **Finding:** [acf_3f6f422acfb688ea1466acd6ecb2fadd](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd); MEDIUM, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/comparison/normalizers.py:12-27`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/normalizers.py#L12-L27), [`src/mssql_database_documenter/comparison/isolated.py:55-81`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/isolated.py#L55-L81), [`src/mssql_database_documenter/web/compare_api.py:23-42`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L23-L42), [`src/mssql_database_documenter/web/compare_api.py:51-70`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L51-L70).
- **Defensive remediation:** Enforce file/field/row/result budgets, bounded worker admission/concurrency, cancellation and deadline, memory/resource limits and serialized-byte/TTL cache; no silent truncation; preserve truthful unavailable states.
- **Qualification:** No load test against production; limits should be calibrated with synthetic benchmarks and authorized private smoke.

### DB-09 — Default deny exact values without reviewed publication authorization

- **Original scanner title:** The default Git export can publish exact sensitive numeric and temporal profile values
- **Finding:** [acf_0d77c62a6426494208a0ea2311e1d580](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580); MEDIUM, high confidence; NEW; accepted static-source evidence.
- **Affected source:** [`src/mssql_database_documenter/config.py:126-128`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L126-L128), [`src/mssql_database_documenter/profiling/sensitivity.py:126-146`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/sensitivity.py#L126-L146), [`src/mssql_database_documenter/publication_contract.py:87-107`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/publication_contract.py#L87-L107), [`src/mssql_database_documenter/git_export.py:375-425`](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/git_export.py#L375-L425).
- **Defensive remediation:** Require explicit reviewed non-sensitive publication permission and typed provenance; mask/omit all Unknown native values and labels; keep aggregate-only default or equally conservative policy and independent staged verification.
- **Qualification:** Current typed preservation is intentional under existing policy and has human-review caveats, but does not establish non-sensitivity. No actual sensitive value exposure asserted.

### Integrated release recommendation

The combined audit requires 12 substantive findings to be addressed: 5 Daybreak high + 1 independent P1 = 6 P1; 4 Daybreak medium + 2 independent P2 = 6 P2. D-01 is a separate documentation reconciliation item. No P0 was identified by these reviews; this does not guarantee no further findings. Treat this as a prospective v3.1.4 remediation cycle, not a retroactive revocation of the historical owner sign-off, an assertion of a security incident, or an approval to deploy or connect to private DBs.

Prioritize defense-in-depth in operator authentication, guarded file/artifact reads, SQL Agent minimization and explicit system metadata scope, verified TLS, dependency proof, spreadsheet-safe output and publication policy; then restore comparison truthfulness and resource budgets. Rerun full offline tests, exact Windows CI, and a separately authorized Daybreak scan of the exact candidate. Only after owner acceptance and separate DB1/DB2 authorizations may bounded live checks proceed. Never treat a green scan, approved historical exception, or merged PR alone as closure; reconcile each finding and acceptance ID with evidence and preserve original records.

## Appendix A — complete baseline-to-HEAD changed-file inventory

| Status | Path | Added | Deleted |
|---|---|---:|---:|
| added | `.gitattributes` | 1 | 0 |
| added | `.vscode/settings.json` | 3 | 0 |
| modified | `OPERATOR_RUN_GUIDE.md` | 71 | 43 |
| modified | `Prompts/README.md` | 8 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/00_START_HERE.md` | 54 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/01_MASTER_REMEDIATION_PROMPT.md` | 36 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/02_BASELINE_AND_RED_REPRODUCTION.md` | 17 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/03_INDIRECT_COMPUTED_DEPENDENCY_AND_ROOT_SAFETY.md` | 29 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/04_TYPED_PROFILE_PUBLICATION_AND_SOURCE_INTEGRITY.md` | 29 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/05_PARTIAL_PROFILE_AND_FIELD_EVIDENCE.md` | 30 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/06_CROSS_SCHOOL_COMPARISON_VISIBILITY_AND_IDENTITY.md` | 36 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/07_SQL_DEFINITION_FINGERPRINT_AND_DIFF.md` | 28 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/08_CROSS_DOMAIN_INTEGRATION_AND_LEGACY_COMPATIBILITY.md` | 17 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/09_TARGETED_REGRESSION_AND_TRACEABILITY.md` | 15 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/10_VERSION_DOCUMENTATION_AND_COMPATIBILITY.md` | 14 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/11_FULL_OFFLINE_SECURITY_REAUDIT.md` | 19 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/12_WINDOWS_CI_AND_EXACT_CANDIDATE.md` | 11 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/13_LIVE_DB1_READONLY_VALIDATION.md` | 18 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/14_LIVE_DB2_READONLY_VALIDATION.md` | 13 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/15_REAL_OFFLINE_CROSS_SCHOOL_COMPARISON_SMOKE.md` | 18 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/16_EXPORT_REGENERATION_AND_HISTORY_SMOKE.md` | 14 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/17_INDEPENDENT_FINE_COMB_AND_FREEZE_GATE.md` | 22 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/ACCEPTANCE_MATRIX.json` | 938 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/ACCEPTANCE_MATRIX.md` | 162 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/DO_NOT_CHANGE_SCOPE.md` | 21 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/EVIDENCE_AND_RETEST_POLICY.md` | 40 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/FINAL_FREEZE_CHECKLIST.md` | 26 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/IMPLEMENTATION_REPORT_TEMPLATE.md` | 97 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/OPERATOR_AUTHORIZATION_TEMPLATE.md` | 55 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/PACK_CHECKSUMS.sha256` | 30 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/PACK_MANIFEST.json` | 435 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/SOURCE_AUDIT_REFERENCE.md` | 153 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/SOURCE_FINDINGS_REFERENCE.md` | 37 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/SYNTHETIC_REGRESSION_CATALOG.md` | 65 | 0 |
| added | `Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/VERIFY_PACK.md` | 43 | 0 |
| modified | `README.md` | 67 | 31 |
| modified | `RUNTIME_OUTPUT_CONTRACT.md` | 38 | 16 |
| modified | `SAFETY_MODEL.md` | 25 | 1 |
| added | `V3_1_3_AUDIT_EVIDENCE.md` | 54 | 0 |
| added | `V3_1_3_REMEDIATION_REPORT.md` | 530 | 0 |
| added | `V3_1_3_TEST_TRACEABILITY.md` | 199 | 0 |
| modified | `main.py` | 3 | 0 |
| modified | `pyproject.toml` | 1 | 1 |
| modified | `src/mssql_database_documenter/__init__.py` | 1 | 1 |
| modified | `src/mssql_database_documenter/cli.py` | 2 | 0 |
| modified | `src/mssql_database_documenter/comparison/__init__.py` | 3 | 1 |
| modified | `src/mssql_database_documenter/comparison/availability.py` | 474 | 16 |
| modified | `src/mssql_database_documenter/comparison/diff.py` | 328 | 18 |
| modified | `src/mssql_database_documenter/comparison/engine.py` | 109 | 23 |
| modified | `src/mssql_database_documenter/comparison/exporters.py` | 105 | 7 |
| added | `src/mssql_database_documenter/comparison/isolated.py` | 87 | 0 |
| modified | `src/mssql_database_documenter/comparison/loaders.py` | 121 | 5 |
| modified | `src/mssql_database_documenter/comparison/normalizers.py` | 5 | 0 |
| added | `src/mssql_database_documenter/comparison/source_identity.py` | 219 | 0 |
| added | `src/mssql_database_documenter/comparison/worker.py` | 58 | 0 |
| modified | `src/mssql_database_documenter/evidence_safety.py` | 330 | 34 |
| modified | `src/mssql_database_documenter/git_export.py` | 386 | 50 |
| modified | `src/mssql_database_documenter/lineage/stages.py` | 8 | 0 |
| modified | `src/mssql_database_documenter/lineage/static_sql.py` | 88 | 3 |
| modified | `src/mssql_database_documenter/profiling/__init__.py` | 6 | 2 |
| modified | `src/mssql_database_documenter/profiling/read_safety.py` | 280 | 44 |
| modified | `src/mssql_database_documenter/profiling/sampler.py` | 48 | 17 |
| modified | `src/mssql_database_documenter/profiling/stages.py` | 38 | 10 |
| modified | `src/mssql_database_documenter/programmable_queries.py` | 1 | 0 |
| modified | `src/mssql_database_documenter/publication_contract.py` | 56 | 4 |
| modified | `src/mssql_database_documenter/queries.py` | 16 | 2 |
| modified | `src/mssql_database_documenter/relationships/stages.py` | 11 | 1 |
| modified | `src/mssql_database_documenter/report_regeneration.py` | 30 | 15 |
| modified | `src/mssql_database_documenter/reporting/stages.py` | 25 | 6 |
| modified | `src/mssql_database_documenter/web/app.py` | 2 | 0 |
| modified | `src/mssql_database_documenter/web/compare_api.py` | 20 | 5 |
| modified | `src/mssql_database_documenter/web/static/js/compare.js` | 13 | 2 |
| modified | `src/mssql_database_documenter/web/templates/base.html` | 1 | 1 |
| modified | `src/mssql_database_documenter/web/templates/compare.html` | 4 | 4 |
| modified | `src/mssql_database_documenter/web/templates/help.html` | 8 | 5 |
| modified | `tests/test_comparison.py` | 129 | 23 |
| modified | `tests/test_config.py` | 44 | 10 |
| added | `tests/test_cross_domain_integration.py` | 287 | 0 |
| added | `tests/test_cross_source_comparison.py` | 298 | 0 |
| added | `tests/test_definition_fingerprints.py` | 217 | 0 |
| modified | `tests/test_evidence_safety.py` | 23 | 6 |
| modified | `tests/test_file_browser.py` | 13 | 1 |
| modified | `tests/test_fullrun.py` | 110 | 1 |
| modified | `tests/test_git_export_policy.py` | 529 | 11 |
| modified | `tests/test_metadata_completeness.py` | 3 | 0 |
| modified | `tests/test_mode_policy.py` | 3 | 2 |
| added | `tests/test_partial_profile_evidence.py` | 377 | 0 |
| modified | `tests/test_profiling_extrema.py` | 13 | 8 |
| modified | `tests/test_read_safety.py` | 275 | 5 |
| modified | `tests/test_report_regeneration.py` | 30 | 1 |
| modified | `tests/test_sampler.py` | 40 | 15 |
| added | `tests/test_v3_1_3_traceability.py` | 113 | 0 |
| modified | `tests/test_web_app.py` | 138 | 7 |

## Appendix B — reproduction commands / test method

- `PYTHONPATH=src:tests python -m unittest test_read_safety test_git_export_policy test_partial_profile_evidence test_cross_source_comparison test_definition_fingerprints test_evidence_safety test_v3_1_3_traceability -v` — 86 tests, OK.
- `python -m compileall -q src tests main.py` — success.
- `PYTHONPATH=src python -m mssql_database_documenter --env-file .env.example dry-run` — PASS, 37 SAFE, connection_attempted false.
- For every tracked file, compute SHA-1 of `b"blob " + decimal byte length + NUL + original bytes` and compare to exact Git tree entry. 292/292 match.
- Within the v3.1.3 pack, run `sha256sum -c PACK_CHECKSUMS.sha256`; 30/30 match. Compare all 31 file bytes to the original prompt pack created 17 Dec; no differences.
- R-01–R-03 were run as independent inline Python scripts using only synthetic fixtures, temp directories and mock calls; results and design are specified above. No production evidence was loaded. The source checkout was not modified.
