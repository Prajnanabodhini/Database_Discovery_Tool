# SchoolERP MSSQL Documenter v3.1.2 — Independent post-merge audit

**Date:** 17 December 2026 (India)  
**Repository:** Prajnanabodhini/Database_Discovery_Tool (public)  
**Branch:** main  
**Audited commit:** f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b  
**Reference baseline:** 7259de1ebfc32aee6b24105685de40fc7edcb760  
**Python package version:** 0.3.2 (product name v3.1.2)

## 1. Executive verdict

**MSSQL DOCUMENTATION TOOL v3.1.2 — NOT READY TO FREEZE (independent post-merge assessment).**

The merge and post-merge Windows CI are genuine, and substantial remediation is present. The repository's final historical report records 113 PASS / 0 FAIL / 0 BLOCKED. This audit does not rewrite that historical record; it supersedes the recommendation for future operational use based on newly reproduced synthetic defects.

Five findings (two P1, three P2) remain: an indirect data-read safety bypass and missing-root fail-open case; invalid typed profile payload published under the default policy; incompatible cross-database comparison visibility fingerprints; incomplete object-level profile evidence treated as complete; and definition hashes that can hide literal changes. No P0 defect or actual unauthorized database access or real data disclosure was observed. The findings concern demonstrated code behavior, not observed incidents in the schools.

**Do not use safe-profile/full-readonly, publish new Git exports, or rely on the cross-school comparison for ERP unification decisions until the relevant defects are addressed and validated.** Retain the merged history; implement a bounded follow-up on a new branch, preferably product v3.1.3 if the owner approves. Metadata/metadata+logic remain comparatively lower-risk modes, with existing operator prerequisites and the limitations below.

## 2. Evidence and scope

- Commit: https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b
- Baseline comparison: https://github.com/Prajnanabodhini/Database_Discovery_Tool/compare/7259de1ebfc32aee6b24105685de40fc7edcb760...f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b
- Exact-SHA Windows CI: https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/49977466701
- Job/log: https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/49977466701/job/154050301839
- Original implementation report: https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b/V3_1_2_REMEDIATION_REPORT.md
- Original prompt pack: all 25 files match the supplied ZIP byte-for-byte; 24 protected SHA-256 entries validate. The external errata correctly preserves original pack bytes and fixes the two sequence references.

All 248 tracked blobs were retrieved at the pinned merged SHA and independently matched to their Git blob SHA-1 and size (1,744,106 bytes; 31,461 text lines). The tree is not truncated. It includes 70 src files (including templates and static assets), 32 test files and 122 prompt files. The baseline-to-main comparison is 9 commits ahead, 0 behind, 92 changed files (+9,042/-365 lines). The merge has no content differences from its second parent fba0f8d52234b1f8bc0d953074786a560f2bf609.

All tracked files were mechanically read, hashed and scanned; 90 Python files parsed via AST (application, tests and launcher). Semantic review focused on the eight remediation domains, major entry points, data flows, new source and tests, audit report and governance. This is not a claim of manual line-by-line interpretation of every historical prompt or an exhaustive vulnerability search.

### Verification results

| Check | Result |
|---|---|
| Latest main branch and ancestry | Verified |
| 248/248 tracked Git blobs | Exact hash and size match |
| Original prompt pack | 25/25 files identical; 24/24 protected checksum entries |
| Windows / Python 3.11 post-merge CI | Success; actual checkout is the audited SHA |
| CI test log | 279 passed, 359 subtests passed, 6.00 s |
| Local Python 3.12 subset | 199 unittest cases passed using actual retrieved code and local package installation |
| Local full pytest suite | Not independently runnable: pytest, Flask, Markdown, bleach, pyodbc unavailable and package index installation failed; relied on exact GitHub Actions log for full suite |
| AST/compileall | Passed |
| Registered SQL static validation | 37/37 passed; no database connection |
| Runtime roots | Neither output nor git_export created in repository by local offline checks |
| Tracked secrets/artifacts | No tracked .env, output, git_export, DB backup/data files, private-key files, GitHub/AWS key-pattern hits. This is a heuristic public-corpus scan, not proof of all possible secrets or a check of actual configured credential values. |
| Real database and private runtime artifacts | Not available to this independent audit; no live connection made |
| Git modification | None; retrieval, source review and synthetic tests only |

The local test subset excluded Flask-dependent modules and one Web package import check. The distribution was installed locally without external dependencies; temporary synthetic fixtures were kept separate. Local tests do not substitute for Windows or live validation. Some tests are pytest functions rather than unittest methods; they were included in CI but not the local subset.

## 3. Five independently reproduced findings

Paths and line references below are relative to src/mssql_database_documenter unless specified. Severity is proposed under this audit, not a claim of real-world exploitation.

### B-01 — P1 — Recursive read-safety proof ignores computed-column dependencies reached through views; missing roots are fabricated

**Location:** profiling/read_safety.py:117-129, 233-261; profiling/stages.py:170-201; programmable_queries.py:106-124.  
**Related:** A-01, S04, S07, S08; F02/F08.

The proof excludes all ordinary table expression dependencies because direct base-table callers omit computed columns. That assumption is not valid for a view or UDF that references a computed expression. The view's projected column may be exposed as an ordinary view column even though evaluation accesses a computed base-table column. The catalog query already retains source_column_id and target_column.

Synthetic evidence: a local view, a local base table, a computed-column dependency on a local scalar function, and a function edge to another database. The actual proof returned ELIGIBLE_LOCAL_ONLY_DATA_READ, allowed=True; the actual sampler produced an enabled bounded SELECT plan. No SQL was executed. Separately, an absent USER_TABLE root with all four catalogue flags true was fabricated by the helper and allowed. That contradicts fail-closed proof of existence. Existing tests cover direct base-table projection and nested functions separately, not this combined path.

**Required:** distinguish root-only projection from transitive expression evaluation; traverse all relevant computed-column expression dependencies or deny ambiguous transitive evaluation. Missing object/column/metadata visibility proof must fail closed. Retain safe known physical-column direct reads, metadata-only behavior and existing bounds. Add tests for view-to-computed-to-UDF-to-external, a local chain, unresolved root, missing column and the actual sampler/cursor denial. Review positive metadata-visibility permissions rather than treating a successful empty query as universal proof. No external live probing.

### B-02 — P1 — False numeric/date type metadata bypasses default publication masking and independent audit

**Location:** git_export.py:137-207, 485-500; evidence_safety.py:196-233; publication_contract.py:project_csv.  
**Related:** A-02, P02/P05, publication G04/F02.

The positive representation contract and regenerated derivatives are a major improvement. However, exporter and verifier trust a CSV row's data_type. Under mask_unknown_text they preserve any value whose asserted type is numeric/date without validating the value's syntax/type or trusted provenance. A malformed or stale profile evidence artifact can therefore carry unknown free text through both gates.

Synthetic reproduction: use the repository's profile_run fixture, replace a row labelled int (Unknown classification, unreviewed SequenceValue) with the synthetic text 'Synthetic Canary Person', create an exclude + mask_unknown_text export, then independently audit it. The exported minimum_value retained the entire canary, and audit_run_evidence reported passed=True, violations=(). No actual school data was used or published. The fixture is deliberately malformed; there is no evidence this occurred in a real run.

**Required:** validate actual native lexical representations for admitted numeric/date types, require coherent classification/type/semantic provenance, reject or mask malformed/ambiguous values, handle spreadsheet neutralization and typed negatives explicitly, independently check the same contract. Also verify canonical source manifest/checksum inventory where required before admitting the run, not just pre/post tree hash. Preserve aggregate_only, sample exclude, masked_only, atomicity and source integrity. Add negative tests for malformed numeric/date labels, inconsistent classification and source integrity.

### B-03 — P2 — Cross-database comparisons cannot report genuine structural changes

**Location:** reporting/stages.py:69-78; queries.py:connection_identity; comparison/diff.py:41-52; comparison/engine.py:168-205, 208-225.  
**Related:** A-04, C04/C06/C07, V14 coverage, F02.

The scope fingerprint is SHA-256(database_name + separator + login SID hash). Distinct DB names necessarily have different fingerprints. Pair comparison immediately returns NOT_COMPARABLE for any differing scope, even when both structural records were actually observed in complete categories. Category summary may still say AVAILABLE because it only looks at absence_supported. Same database and same SID also do not by themselves prove identical effective permissions after grants/role changes.

Synthetic reproduction: create complete evidence for DB1 and DB2 with the identical reader identity hash, a matching table whose field differs, and another table present in DB2. Actual compare_rows reports NOT_COMPARABLE for both. The same-db history checks in the original report (Section C, lines 1289 onward) did not exercise DB1 versus DB2. This matters directly to the Chikhali/Shirgaon unification workflow.

**Required:** separate source identity from proof of comparable visibility; compare genuinely observed structural records as observations, with explicit contextual limits. Claim absence only with valid coverage/visibility proof, otherwise UNKNOWN/NOT_COMPARABLE. Account for effective permissions, same-name separate-server cases and compatibility of scope under different DB names. Keep honest warnings and pair-specific uncertainty, fix category summaries, and include explicit DB1-vs-DB2 complete/partial and mixed-mode synthetic tests; run an offline comparison of already approved snapshots when authorized.

### B-04 — P2 — Object-level profiling errors can be mislabeled AVAILABLE_COMPLETE

**Location:** comparison/availability.py:100-147; fullrun.py:190-202; profiling/stages.py:362-450.  
**Related:** A-04, C01/C03/C05/C07; F02.

The availability builder matches category aliases via substring of error query/stage/impact. The real dynamic failure uses stage column_profile and the column name as query_name; the category is column_profiles (plural). Consequently the error can be missed. A passed producer stage plus present CSV is declared AVAILABLE_COMPLETE even when rows indicate skipped or inaccessible value metrics. This can report false field changes or incorrectly infer complete coverage.

Synthetic reproduction: a COLUMN_PROFILE.csv with a row marked failed/inaccessible, a stage PASS, COMPLETED_WITH_WARNINGS and a recorded column_profile object-level error. Actual infer_availability returned AVAILABLE_COMPLETE, absence_supported=True, observed_supported=True. The production error status is ERROR_RECORDED. Both status and object-level error need explicit mapping.

**Required:** map categories to actual query/stage identifiers, validate row-level status/artifact schemas, distinguish available column identities from unavailable metric values, handle unavailable/failed/skipped rows and metric-specific compatibility in diff/deltas. Test object-level timeout/access errors and mode skips, including a mixed complete and partial category and all three intervals.

### B-05 — P2 — Definition hashing can hide meaningful SQL literal changes

**Location:** lineage/static_sql.py:116-129; comparison/diff.py:41-52, 142-154.  
**Related:** C07; F02. This appears to be an inherited issue rather than a new v3.1.2 regression.

The hash collapses whitespace and lowercases the entire SQL definition, including quoted literals and identifiers. Two different literals (synthetic 'Alpha  Beta' versus 'alpha beta') generated the exact same definition hash. Actual comparison returned UNCHANGED while producing a non-empty unified definition diff. This could hide a meaningful stored-program/view difference during school ERP unification.

**Required:** use byte-exact or token-aware semantic fingerprints that preserve literal/quoted-identifier content and expose the fingerprint scheme version. Compare legacy hashes conservatively; align status and diff behavior, test literal case/whitespace, quoted identifiers and benign whitespace outside literals. Do not execute discovered SQL.

## 4. Original eight-finding disposition

| Original finding | Post-merge evidence | Disposition |
|---|---|---|
| A-01 Recursive external-read safety | Substantial new graph traversal, RLS/external checks, safe direct projection and regressions | REOPEN — B-01 |
| A-02 Derivative export privacy | Positive allowlist, report omission/regeneration, atomic publish, independent audit/canaries | REOPEN — B-02 typed-value validation |
| A-03 Fail-closed masked-only samples | Export-scoped HMAC pseudonyms, blank preservation, malformed CSV rejection; existing tests pass | No new defect reproduced in covered sample-cell path |
| A-04 Availability/comparison | Availability contract, timelines, filters, legacy handling; existing CI green | REOPEN — B-03/B-04; B-05 definition issue also affects C07 |
| A-05 Native extrema | Native SQL aggregation and type-aware serialization; local regressions passed | No new defect reproduced within reviewed scope |
| A-06 Database allowlist | Selection checks in configuration/CLI/Web/connection paths; CI green | No new defect reproduced within reviewed scope |
| A-07 Lifecycle | Exact stage-plan checks, partial/failed/cancelled states, export guard | No new defect reproduced within reviewed scope |
| A-08 Connection cleanup | Immediate try/finally after acquisition, independent rollback and close, primary-error preservation | No new defect reproduced; local regression subset passed |

These are not individual blanket PASS declarations for all 113 matrix rows. S04/S07/S08, P02/P05/G04, C03/C06/C07 and F02/F08 require follow-up; the broader C04/F05 real-world coverage needs reconciliation. The historical CI and live evidence should be retained unchanged with a new supersession record.

## 5. Commit scope and actual live evidence

The connected GitHub compare endpoint confirmed the following sequential scopes:

| Commit (short) | Scope |
|---|---|
| 4b4245f | 91-file initial grouped implementation, tests, prompt/docs |
| a4e780d | Report only |
| 0d146b0 | 7-file RLS catalogue correction, tests, governance/report |
| 7e9c7c4 | Report only |
| c710aed | 3-file export correction (source, test, report) |
| 6d0e617 | Report only |
| 2ae82f3 | 5-file final documentation + one config test; no production changes |
| fba0f8d | Report only |
| f5cb2f4 | Merge; 0-file tree delta from second parent; exact main CI success |

The original report's private evidence states DB1 metadata and metadata+logic at 20/20 each, DB2 metadata and metadata+logic at 20/20 each, and both safe-profile runs at 20/20 with a contained accepted view-binding warning. It records 4,882 checksums across the six runs, four tested publication derivatives, three regenerations, same-database two-run histories and real three-run DB1 history. Those are reported historical results, not independently rehashed private artifacts by this audit. Full-readonly was not live exercised according to the report. No school database, live server, .env, credentials, or private runtime evidence was accessed.

## 6. Bounded next steps

1. Retain current main and all original evidence. Create a follow-up branch after owner approval; no force push, reset, tag or deployment.
2. Fix B-01 first; deny before driver call. Use synthetic metadata fixtures and mocked driver tests only.
3. Fix B-02; verify all policy combinations, malformed input rejection, checksums and no partial destination.
4. Fix B-03 and B-04 with explicit cross-school/partial evidence cases; fix B-05 with versioned exact/token-safe definition hashes.
5. Repeat targeted tests, complete offline suite, dry-run, independent privacy/SQL/path audit and Windows CI at the exact candidate SHA. Reconcile affected acceptance IDs.
6. Only with distinct approval, verify DB1 then DB2 read-only in the safe window, and then the offline real cross-school comparison and publication/regeneration smokes. Avoid external SQL probing or actual production mutation.
7. Update the final freeze report, docs and version deliberately, without weakening policy or retrospectively changing historical PASS records. Freeze only when no unresolved P0/P1/P2 is left.

**Release note:** post-merge CI success is verified but is not itself evidence that a newly discovered scenario is safe. No code, repository metadata, DB, generated production evidence or user data has been changed by this review.
