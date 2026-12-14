# V3.1.2 Remediation Report

## Current candidate

- Repository: `Database_Discovery_Tool`
- Branch: `v3.1.1-hardening`
- Baseline and current Git SHA: `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c`
- Candidate: the above SHA plus the existing uncommitted Prompt 03-10 working-tree changes
- Test environment: Windows, repository `.venv`, Python `3.13.14`
- Git authorization: no branch, stage, commit, push, merge, tag, release, or deployment authorized for Prompt 09
- Live database authorization: none; Prompt 09 used synthetic/offline evidence only
- Latest decision: **NOT READY TO FREEZE**. Prompt 11 and all later mandatory gates remain NOT RUN.

The working tree was already dirty from the sequentially authorized earlier remediation prompts and local untracked content. Prompt 09 preserved those changes. Historical prompt packs and implementation reports were not rewritten.

## Finding ledger

| Finding | Priority | Reproduction | Fix | Acceptance | Gate |
|---|---|---|---|---|---|
| A-07 | P2 | A synthetic full-run snapshot containing only prompt 02 `PASS` was written as `COMPLETED` with coverage `1/20`. Pre-fix test result: `1 failed`; actual assertion was `COMPLETED != PARTIAL`. | Additive lifecycle-v1 expected-plan evaluator shared by discovery, inventory, loaders, CLI/Web, registry, comparison consumption, and publication eligibility. | R01-R08 | PASS |
| A-08 | P2 | Synthetic rollback failure showed `close()` was called zero times. Timeout assignment also occurred before cleanup protection. | Protect immediately after acquisition; independently attempt rollback and close; preserve primary exceptions with sanitized cleanup diagnostics; surface cleanup-only failure. | X01-X06 | PASS |

Other A-01 through A-06 changes remain in the uncommitted predecessor working tree and retain their earlier per-prompt reports. They were exercised by the complete offline suite but were not independently re-adjudicated in this Prompt 09-10 report.

## Prompt 09 detailed handoff

- Predecessor: Prompt 08 accepted by the operator; full offline predecessor self-test was `239 passed, 2 skipped, 322 subtests passed`.
- Objective: distinguish requested-operation success from complete discovery coverage and make partial, failed, cancelled, warning, inventory, legacy, comparison, registry, Web, and export behavior truthful.
- Owning implementation:
  - `src/mssql_database_documenter/lifecycle.py`
  - `src/mssql_database_documenter/fullrun.py`
  - `src/mssql_database_documenter/reporting/stages.py`
  - `src/mssql_database_documenter/inventory.py`
  - `src/mssql_database_documenter/comparison/loaders.py`
  - `src/mssql_database_documenter/cli.py`
  - `src/mssql_database_documenter/git_export.py`
  - `src/mssql_database_documenter/web/api.py`
  - dashboard, run-detail, and help templates
- Tests and fixtures:
  - New `tests/test_run_lifecycle.py`
  - Targeted lifecycle compatibility updates in inventory, registry, export, evidence-safety, containment, CLI, and Web fixtures
- Documentation: `README.md`, `OPERATOR_RUN_GUIDE.md`, and `RUNTIME_OUTPUT_CONTRACT.md`.

### Lifecycle semantics

| Terminal state | Operation result | Discovery coverage |
|---|---|---|
| `COMPLETE` | success | complete expected plan |
| `COMPLETE_WITH_WARNINGS` | success with warnings | complete expected plan |
| `INTENTIONAL_PARTIAL` | success or success with warnings | requested prefix accounted; full plan partial |
| `PARTIAL_FAILURE` | failed | some expected evidence accounted |
| `FAILED` | failed | no expected stage accounted |
| `CANCELLED` | cancelled | partial or none |
| `INITIALIZING` / `RUNNING` | running | current observed coverage |
| `UNKNOWN_LEGACY` | unknown | not proven by lifecycle-v1 evidence |

Full discovery records an exact 20-stage mode-resolved plan. Direct inventory records a separate two-stage connection/metadata plan. A mode skip accounts for a stage only when the resolved policy expects that skip. Duplicate, missing, unexpected, failed, or policy-inconsistent stage rows cannot produce completion.

### Acceptance R01-R08

| ID | Evidence | Status |
|---|---|---|
| R01 | Lifecycle-v1 records run kind, intended operation, resolved mode, exact expected plan and IDs, observed/accounted IDs, counts, timestamps, and stop reason. | PASS |
| R02 | All five supported staged stops persist `SUCCESS` plus `INTENTIONAL_PARTIAL` / partial discovery coverage. CLI JSON exposes operation and discovery fields separately. | PASS |
| R03 | Direct inventory uses and tests its independent `2/2` plan, including complete-with-warnings and failure evidence. | PASS |
| R04 | Four-mode tests plus missing, duplicate, unexpected, and invalid-skip cases prove false completion is rejected. | PASS |
| R05 | Warning, early failure, cancellation, connection failure, and recoverable finalization-error paths retain truthful terminal states. | PASS |
| R06 | CLI, Web job results, run registry, run detail, and conservative loader use the same lifecycle evidence. Legacy green labels become `UNKNOWN_LEGACY`. | PASS |
| R07 | Existing lazy-root, collision, containment, manifest, checksum, and junction regressions pass. A simulated finalization error is recovered as failed evidence and the original error remains raised. | PASS |
| R08 | Prompt 06 category availability remains evidence-based. Sanitized export rejects partial, failed, cancelled, or unknown lifecycle before destination creation and records complete source coverage when permitted. | PASS |

### Executed evidence

| Command/check | Result |
|---|---|
| Pre-fix `pytest -q tests/test_run_lifecycle.py` | FAIL as expected: `1 failed`; incomplete observed stages were labeled `COMPLETED`. |
| Lifecycle synthetic gate | `6 passed, 14 subtests passed` before later test expansion. |
| Affected integration gate | `112 passed, 2 skipped, 190 subtests passed`. |
| Final focused gate | `61 passed, 2 skipped, 71 subtests passed`. |
| Official `python main.py self-test` | PASS: `248 passed, 2 skipped, 341 subtests passed`; `connection_attempted=false`; `output_or_export_created=false`. |
| `git diff --check` and new-file trailing-whitespace scan | PASS; only informational autocrlf conversion notices were emitted. |
| Live MSSQL connections | 0. |
| Git writes / CI claims | None. No GitHub Actions run was initiated or claimed. |

The two skips are existing platform-privilege path/junction cases. Synthetic run and export artifacts were created only inside test temporary directories and removed by the test harness. No canonical existing run was edited.

## Protected-boundary review

- SQL registry, execution guard, mode scan boundaries, query thresholds, and allowlist behavior were not weakened.
- No live database, remote enumeration, discovered SQL execution, DML/DDL/admin operation, or database publication occurred.
- Existing output evidence was not overwritten. New lifecycle evidence is additive and newly generated only.
- Partial and legacy evidence remains inspectable and conservatively comparable; absence is not promoted to proof.
- Sanitized Git export remains explicit, contained, independently audited, and now requires a complete lifecycle-v1 source.
- A persistently unwritable filesystem may prevent recovery evidence from being written; the operation raises and cannot truthfully claim success. Exception-safe connection cleanup is addressed by the subsequent Prompt 10 section.

## Proposed checkpoint

Suggested commit message from the prompt pack: `fix: distinguish staged completion from full discovery completion`.

No commit was created because Git write authorization was not granted for Prompt 09.

## Decision

Prompt 09 / A-07 / R01-R08: **PASS**. Its historical stop gate was satisfied by the operator's later Prompt 10 authorization.

Overall v3.1.2 freeze status: **NOT READY TO FREEZE**.

## Prompt 10 detailed handoff

- Predecessor: Prompt 09 accepted by the operator; predecessor self-test was `248 passed, 2 skipped, 341 subtests passed`.
- Objective: guarantee rollback and exactly one close attempt after every acquired connection while preserving primary setup, operation, cancellation, and interrupt exceptions.
- Owning implementation:
  - `src/mssql_database_documenter/connection.py`
  - `src/mssql_database_documenter/redaction.py`
  - `src/mssql_database_documenter/fullrun.py`
  - `src/mssql_database_documenter/web/job_manager.py`
- Tests:
  - New `tests/test_connection_lifecycle.py`
  - Web job cleanup propagation coverage in `tests/test_web_app.py`
- Documentation: `README.md`, `SAFETY_MODEL.md`, `OPERATOR_RUN_GUIDE.md`, and `RUNTIME_OUTPUT_CONTRACT.md`.

### Cleanup precedence

| Situation | Rollback | Close | Result |
|---|---|---|---|
| Acquisition fails | Not called | Not called | Acquisition exception retained; no retry. |
| Timeout setup fails after acquisition | Attempted | Attempted once | Setup exception retained; sanitized cleanup diagnostics attached. |
| Normal/body completion | Attempted | Attempted once | Success only if cleanup succeeds. |
| Body/query failure | Attempted | Attempted once | Primary body exception retained. |
| Cancellation/interrupt | Attempted | Attempted once | Cancellation/interrupt retained. |
| Rollback or close fails without a primary | Both attempted | Exactly once | Explicit sanitized `ConnectionCleanupError`. |
| Rollback and close both fail | Both attempted | Exactly once | Both sanitized diagnostics retained. |
| Primary plus cleanup failures | Both attempted | Exactly once | Primary exception identity/type retained; cleanup is secondary evidence. |

### Acceptance X01-X06

| ID | Evidence | Status |
|---|---|---|
| X01 | Timeout assignment is inside the cleanup-protected region immediately after driver acquisition. Synthetic timeout assignment failure rolls back and closes. | PASS |
| X02 | Fault matrix proves rollback then exactly one close attempt even when rollback, close, or both fail. | PASS |
| X03 | Acquisition failure performs no cleanup/retry. Body and cleanup interrupts plus full-run cancellation preserve BaseException/cancellation semantics while cleanup is attempted. | PASS |
| X04 | Primary exception object is retained. Secondary rollback/close diagnostics are attached via sanitized notes/attributes and reported without configured server/user/password values. | PASS |
| X05 | Cleanup-only failure marks full-run lifecycle `PARTIAL_FAILURE`, repairs inventory evidence, returns CLI failure, and marks the Web job failed. Cancellation remains `CANCELLED` with the cleanup limitation recorded. | PASS |
| X06 | Mock-driver assertions preserve `ApplicationIntent=ReadOnly`, configured timeout, `autocommit=False`, authentication/escaping and Prompt 08 allowlist. No commit and no additional connection occur. | PASS |

### Prompt 10 executed evidence

| Command/check | Result |
|---|---|
| Pre-fix rollback reproducer | FAIL as expected: close expected once, called zero times. |
| Core red-to-green reproducer | `1 passed`. |
| Complete fault matrix plus Web propagation | `23 passed`. |
| Protected allowlist/lifecycle/CLI/Web regression set | `93 passed, 150 subtests passed`. |
| Official `python main.py self-test` | PASS: `265 passed, 2 skipped, 341 subtests passed`; `connection_attempted=false`; `output_or_export_created=false`. |
| Live MSSQL connections | 0. Mock `pyodbc` modules made network activity impossible. |
| Git writes / CI claims | None. No GitHub Actions run was initiated or claimed. |

Synthetic failure strings contained only test canaries. Assertions prove configured server, username, password, and `PWD` material are absent from CLI, Web, inventory, full-run, and cleanup-error evidence. Temporary run artifacts were confined to test temporary directories and removed by the harness.

### Prompt 10 decision

Prompt 10 / A-08 / X01-X06: **PASS**. Suggested commit message: `fix: guarantee connection close on rollback and setup failures`. No commit was created because Git write authorization was not granted.

The Prompt 10 stop gate was satisfied by the operator's later explicit Prompt 11 authorization.

Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

## Prompt 11 detailed handoff

- Predecessor: Prompt 10 accepted by the operator; predecessor official self-test was `265 passed, 2 skipped, 341 subtests passed`.
- Objective: consolidate permanent, synthetic regression evidence for A-01 through A-08 and make the full acceptance-to-test mapping executable.
- Production implementation changes in Prompt 11: none.
- Prompt 11 test changes:
  - Added nested T-SQL UDF graph traversal coverage to `tests/test_read_safety.py`.
  - Added public staged-CLI lifecycle output coverage to `tests/test_cli_report_semantics.py`.
  - Added `tests/test_remediation_traceability.py`.
- Prompt 11 evidence index: `V3_1_2_TEST_TRACEABILITY.md`.

### Coverage audit and additions

The pre-existing Prompt 03-10 tests already covered the required direct/local, remote database/server/pass-through, synonym, opaque, cyclic, incomplete-catalogue, external-table, computed-column, RLS, publication, masking, comparison availability, native extrema, allowlist, lifecycle, and connection fault families. Prompt 11 made the publication-canary coverage explicit across source CSV, Markdown, HTML, and JSON representations, with all local derivative canaries absent from the independently audited export. It also identified and closed two specific public-boundary gaps:

1. A-01 had synonym and CLR-function coverage but no explicit view-to-T-SQL-UDF-to-leaf traversal case. The added test proves a local leaf is allowed, a remote leaf is denied, the nested path includes the function, and the remote database identity is not disclosed.
2. A-07 had lifecycle and dispatch coverage but no direct assertion of the JSON fields emitted by the staged CLI. The added test proves requested-operation `SUCCESS` remains distinct from `PARTIAL` discovery and `INTENTIONAL_PARTIAL` run state, with `8/20` coverage and the explicit requested-boundary stop reason. A patched connector fails the test if any database connection is attempted.

The traceability validator requires all 64 S/P/C/D/L/R/X/T acceptance IDs to resolve to an existing test method and an existing implementation or contract file. It also rejects skip or xfail directives in the Prompt 11 test surfaces.

### T01 red-to-green disposition

| Finding | Prompt 11 disposition | Result |
|---|---|---|
| A-01 through A-06 | Documented baseline nonreproduction. Prompt 11 began after the sequential fixes were present in the protected dirty working tree; reconstructing a pre-fix tree would have required unauthorized or destructive Git work. Each finding has permanent negative/integration tests indexed in `V3_1_2_TEST_TRACEABILITY.md`. | PASS |
| A-07 | Retains the observed pre-fix failure: an incomplete one-stage full run was labeled `COMPLETED` at `1/20`. Current lifecycle, registry, export, comparison, Web, and new CLI-output regressions pass. | PASS |
| A-08 | Retains the observed pre-fix failure: rollback failure prevented `close()` and timeout setup preceded cleanup protection. The complete fault matrix and caller propagation regressions pass. | PASS |
| Prompt 11 traceability validator | Initial run failed as intended on one stale implementation filename and a self-matching skip-marker literal (`2 failed`). Both validator defects were corrected; rerun passed. | PASS |

No historical commit was checked out, no user change was reverted, and no pre-fix result was fabricated.

### Acceptance T01-T05

| ID | Evidence | Status |
|---|---|---|
| T01 | A-07/A-08 retain observed red-to-green evidence. A-01 through A-06 have explicit baseline-nonreproduction records plus permanent green regressions, as permitted by the acceptance contract. | PASS |
| T02 | The consolidated A-01 through A-08 set passed `163 passed, 2 skipped, 174 subtests passed`. All data is synthetic, all filesystem writes use temporary roots, and connector mocks prohibit live access. | PASS |
| T03 | `V3_1_2_TEST_TRACEABILITY.md` maps every S01-S10, P01-P15, C01-C09, D01-D06, L01-L05, R01-R08, X01-X06, and T01-T05 ID to real tests and source. The validator passed `2 passed`. | PASS |
| T04 | Prompt 11 added assertions only; it added no skip/xfail directive, production fixture, or relaxed expectation. Production/documentation canary scan was clean. The only target-suite skips are two existing, explicit Windows symlink-privilege skips. | PASS |
| T05 | Protected read safety, sampling, publication/evidence safety, path containment, comparison, profiling, allowlist, run/inventory/registry/CLI/Web lifecycle, connection cleanup, and metadata SQL safety families all passed in the consolidated target gate. | PASS |

### Prompt 11 executed evidence

| Command/check | Result |
|---|---|
| New nested-UDF and staged-CLI boundary tests | `2 passed`. |
| Four-representation publication-canary policy matrix | `1 passed, 4 subtests passed`; CSV/Markdown/HTML/JSON source canaries were sanitized or omitted, with no source mutation. |
| Initial executable traceability validation | Expected validator red: `2 failed` because D01-D04 referenced a stale filename and the anti-skip assertion matched its own literal. |
| Corrected executable traceability validation | `2 passed`. |
| Consolidated A-01 through A-08 target/protected gate | `163 passed, 2 skipped, 174 subtests passed` in 23.64 seconds. |
| Skip adjudication | `11 passed, 2 skipped, 3 subtests passed`; both skips explicitly say symlink creation is unavailable to this Windows identity. |
| `git diff --check` | PASS; informational autocrlf notices only. |
| Production/documentation canary scan | PASS; no synthetic derivative, person, password, remote-database, or server canary in `src`, `README.md`, or `OPERATOR_RUN_GUIDE.md`. |
| Live MSSQL connections | 0. |
| Git writes / CI claims | None. No branch, stage, commit, push, merge, tag, release, deployment, or GitHub Actions run occurred. |

The full official offline self-test is deliberately reserved for Prompt 12's complete-suite gate. Prompt 11 does not claim Prompt 12, release freeze, packaging, deployment, live SQL Server validation, or CI evidence.

### Prompt 11 decision

Prompt 11 / T01-T05: **PASS**. Suggested commit message: `test: consolidate v3.1.2 remediation regression coverage`. No commit was created because Git write authorization was not granted.

The Prompt 11 stop gate was satisfied by the operator's later explicit Prompt 12 authorization.

Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

## Prompt 12 detailed handoff

- Prerequisite: Prompt 11 / T01-T05 accepted by the operator.
- Scope: complete offline suite and independent security re-audit only. No live SQL Server, CI, Git write, publication, release, or deployment was authorized.
- Branch: `v3.1.1-hardening`.
- HEAD/candidate parent: `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c` with upstream `origin/v3.1.1-hardening`.
- Reference baseline limitation: `7259de1ebfc32aee6b24105685de40fc7edcb760` is not present in the local Git object store (`fatal: bad object`). It was not fetched because Prompt 12 prohibits Git writes/network mutation. Therefore the complete baseline-to-candidate diff could not be reconstructed locally; the exact HEAD-to-working-tree candidate was audited instead.

### Actual inventory and isolated candidate

Fresh measurement, not a reuse of historical inventory:

| Item | Result |
|---|---|
| Git-tracked files | 209 |
| Tracked plus non-ignored candidate files | 248 |
| Modified or untracked candidate files | 92 |
| Strict UTF-8 read failures across those 92 files | 0 |
| Binary changed/untracked files | 0 |
| Tracked `.env`, runtime roots, SQL Server data/backup files | 0 |
| Candidate SQL Server/database artifacts (`mdf`, `ndf`, `ldf`, `bak`, `trn`, `bacpac`, `dacpac`, `db`, `sqlite`) | 0 |

The exact 248-file candidate was copied into the validated temporary workspace `D:\School ERP projects\School_ERP\.prompt12_snapshot_20261214_01`. It contained no `.git`, `.env`, `output`, or `git_export`. Every candidate file SHA-256 matched its source counterpart before and after the final test change; prompt-pack validation reported 24 checksum entries and zero failures. Six JSON files and `pyproject.toml` parsed successfully.

The original source workspace does contain pre-existing ignored `output/` and `git_export/` roots. `.gitignore` explicitly excludes both, `git ls-files` reports zero tracked files under either root, and neither was copied into or used by the isolated gate. Prompt 12 did not inspect them as publication-safe evidence, delete them, or intentionally mutate them. Clean-root assertions below refer to the isolated candidate snapshot, not those historical local roots.

The first snapshot command emitted a non-terminating PowerShell harness error because this host's `New-Item` did not accept `-LiteralPath`. Its validated per-file parent creation still copied all 248 files. This run was not accepted on output alone: a subsequent full source/snapshot hash comparison proved zero mismatches.

### Prompt 12 changes

The re-audit found one G06 release-identity defect: package/source metadata remained `0.3.1`, current README/operator sections still presented the historical v3.1.1 freeze as current, and `Prompts/README.md` did not identify the v3.1.2 pack as active.

Bounded correction:

- `pyproject.toml` and `src/mssql_database_documenter/__init__.py`: package version `0.3.2`.
- `README.md` and `OPERATOR_RUN_GUIDE.md`: v3.1.2 remediation is current and explicitly **NOT READY TO FREEZE**; v3.1.1 test/CI/live results are historical only.
- `RUNTIME_OUTPUT_CONTRACT.md` and `SAFETY_MODEL.md`: current pipeline identity `0.3.2`.
- `Prompts/README.md`: v3.1.2 pack is active for sequential, explicitly authorized execution; prior packs remain historical.
- `tests/test_config.py`: version identity updated and a permanent G06 documentation/authority regression added.

No production execution logic changed in Prompt 12.

### Independent execution-boundary review

| Boundary | Verified result |
|---|---|
| Driver acquisition | `connection.py` is the only `pyodbc.connect` site. It requires the selected configured allowlist identity, `ApplicationIntent=ReadOnly`, `autocommit=False`, timeout, rollback, and exactly one close attempt. |
| Cursor acquisition | CLI connection check, inventory, sequential discovery, and Web connection check immediately wrap the driver cursor in `ReadOnlyCursor`. No alternate raw cursor was found. |
| Final SQL execution | The only raw `_cursor.execute` is inside `ReadOnlyCursor.execute`, which revalidates every statement. `fetch` and `fetch_dynamic` also validate before reaching that final boundary. `executemany` is denied. |
| Registered SQL | Offline dry-run validated all 37 registered statements. They are single `SELECT`/`WITH ... SELECT` statements. No unsafe statement was accepted. |
| Dynamic data reads | Catalog-derived identifiers are bracket quoted. Sampling, profiling, exact count, low-cardinality, and relationship validation are bounded by resolved mode ceilings and read-safety/graph eligibility before driver execution. Metadata modes do not permit user-data scans. |
| Discovered code/external systems | Definitions, dependencies, SQL Agent commands, stored programs, synonyms, linked servers, pass-through providers, external tables, CLR functions, and opaque references are catalogued or denied; none is invoked or followed for data. |
| Arbitrary execution | Static scan found no `shell=True`, `eval`, Python `exec`, `os.system`, arbitrary SQL endpoint, stored-program/job execution, DML, DDL, administration, or remote deployment path. The sole subprocess is the fixed-argv self-test with `shell=False`. |
| Web boundary | Loopback host validation, same-origin/CSRF enforcement, predefined action and database allowlists, single controlled job, sanitized errors/logs, security headers, `debug=False`, and `use_reloader=False` remain intact. |
| Filesystem | Browser, output, Git export, regeneration, and comparison export retain traversal, absolute-path, symlink, junction/reparse, collision, and containment checks. Lazy import/help/dry-run/self-test/app construction created no runtime root. |
| Publication/privacy | Positive path/field contracts, staging-only transformation, fail-closed sample/profile policies, independent artifact/schema/render/checksum verifier, source hashes, atomic finalization, and human-review requirement passed. Local/historical evidence remains private by default. |
| Comparison/regeneration | Comparison stays in memory until explicit export. Regeneration is selected-run, offline, versioned, contained, and source preserving. Availability prevents unavailable evidence from becoming false absence. |
| Runtime pytest coupling | Production references are transient-file names, package inventory text, and the explicit fixed-argv `selftest.py`. Discovery stages do not import or invoke pytest. |

The 92 changed/untracked files were byte-decoded and scanned. Production diffs were reviewed by owning domain (connection/config/CLI/inventory/full run; profiling/read safety/relationships; publication/evidence/path safety; comparison; reporting/lifecycle; Web; docs/version). Tests and templates were reviewed through their diffs, static scans, and the complete suite. No candidate file was inaccessible. The missing reference-baseline object remains the stated corpus limitation.

### Privacy, secret, and artifact audit

- No private-key marker or database artifact was found.
- Credential-literal scanning identified four files only: `tests/test_config.py`, `tests/test_connection_lifecycle.py`, `tests/test_runtime_self_test.py`, and `tests/test_web_app.py`. Review confirmed synthetic redaction canaries inside temporary/mock-only tests; the complete privacy suite proves they do not enter production fixtures or publication evidence.
- Production and current-doc scans contained no Prompt 11 canaries and no stale `0.3.1` or current-v3.1.1 freeze claim.
- The untracked `.vscode/settings.json` contains only `python.terminal.useEnvFile=true`; it contains no credential.
- Existing historical reports and prompt contents were not rewritten. The v3.1.2 pack checksum set remains exact.
- Pre-existing ignored `output/` and `git_export/` evidence in the source workspace remains private and outside the candidate; no claim is made that historical local evidence is safe to upload.
- `git diff --check` passed; only informational autocrlf notices were emitted.
- A separate scan of untracked files found original trailing spaces on lines 5-7 of the immutable pack's `00_START_HERE.md`. They were preserved because changing them would alter the verified prompt/checksum evidence; they are not implementation whitespace or a Prompt 12 change.

### Acceptance T06-T12

| ID | Evidence | Status |
|---|---|---|
| T06 | Final isolated CI-equivalent command: `270 passed, 2 skipped, 343 subtests passed`; exit 0. | PASS |
| T07 | Final `python main.py self-test`: PASS, return code 0, same `270/2/343` counts, `connection_attempted=false`, `output_or_export_created=false`. | PASS |
| T08 | `compileall` passed; package, main, regeneration, and Web imports passed; Flask app construction exposed 22 routes; both help commands passed; no runtime roots were created. | PASS |
| T09 | Package dry-run passed with `connection_attempted=false`; all 37 registered SQL specs reported `SAFE`. | PASS |
| T10 | Path/browser gate: `11 passed, 2 skipped, 3 subtests passed`. Both skips explicitly state that this Windows identity cannot create symlinks; junction/reparse tests passed. | PASS |
| T11 | No arbitrary shell/Python/SQL execution surface or production pytest coupling was found. Fixed self-test uses explicit argv and `shell=False`. | PASS |
| T12 | Snapshot began without runtime roots or live configuration. A fail-fast socket/ODBC harness around app construction and dry-run passed with zero socket attempts and zero database-connect attempts. Final suite and self-test created no runtime roots. | PASS |

### Acceptance G01-G06

| ID | Evidence | Status |
|---|---|---|
| G01 | Every enumerated `.execute`, cursor, driver, query registry, and dynamic builder path was reviewed. Final guard and dry-run tests passed; discovered code and mutation/external execution remain unavailable. | PASS |
| G02 | Web route/method, loopback, host/origin/CSRF, action/database allowlist, job serialization, redaction, headers, renderer and debug protections passed the full Web suite. | PASS |
| G03 | Output/browser/publication/regeneration/comparison containment and lazy lifecycle passed, including Windows junction/reparse coverage and atomic failure tests. | PASS |
| G04 | All changed/untracked files and staged-publication tests were scanned. No live PII/secret/private key was found; synthetic test canaries remain isolated and independently rejected from publication. | PASS |
| G05 | No tracked runtime root, `.env`, credential file, SQL Server database/backup, or historical runtime evidence mutation was found. Pack checksums are unchanged. | PASS |
| G06 | Package/source/docs now consistently identify product v3.1.2/package 0.3.2, active prompt authority, historical earlier evidence, and not-ready-to-freeze status. Permanent regression passed. | PASS |

### Executed evidence and explained failures

| Check | Result |
|---|---|
| Initial complete-suite attempt | `267 passed, 2 skipped, 341 subtests, 2 failed`. Harness exported sentinel `OUTPUT_ROOT`/`GIT_EXPORT_ROOT`, correctly overriding one test's temporary dotenv; shared installed metadata was still 0.3.1. |
| First isolated package install attempt | Failed before tests: shared Python 3.13 environment lacked `setuptools.build_meta`. No network/download was attempted. |
| Local Python 3.11 wheel attempt | Failed before tests: local setuptools 65.5 had no `bdist_wheel`; network remained disabled. |
| Distribution metadata workaround | A temporary, source-external `.dist-info` overlay represented the 0.3.2 metadata CI installation would provide. Source version and distribution version both resolved to 0.3.2. This is test-harness evidence, not packaging/CI proof. |
| Corrected pre-final complete suite | `269 passed, 2 skipped, 341 subtests passed`. |
| Final G06 focused test | `16 passed, 2 subtests passed`. |
| Final complete suite | `270 passed, 2 skipped, 343 subtests passed` in 19.24 seconds; exit 0. |
| Final self-test | PASS: `270 passed, 2 skipped, 343 subtests passed` in 18.01 seconds; no connection/root. |
| Compile/import/app/help | PASS; 22 Flask routes; no runtime roots. |
| Dry-run | PASS; 37 registered SQL specs safe; no connection/root. |
| No-network/no-ODBC harness | PASS; zero socket attempts, zero DB-connect attempts. |
| Prompt checksums / JSON / TOML | 24/24 checksums, six JSON files, and TOML passed. |
| Platform | Windows 10 build 19045; CPython 3.13.14 for the local offline gate. |

One final combined audit command initially failed to parse because a Markdown backtick escaped its PowerShell regex quote. It made no filesystem change; the corrected command passed and is the evidence reported above.

### Residual limitations and later gates

- The reference baseline object is unavailable locally, so the baseline-to-candidate diff remains unverified here.
- The local environment could not perform a fresh real package build/install without downloading newer build tooling. Source/TOML/module identity and the isolated metadata assertion passed, but actual Windows/Python 3.11 installation belongs to Prompt 13 CI.
- The local suite ran on Python 3.13.14, not the workflow's Python 3.11. Prompt 13 must provide exact-candidate Windows CI evidence.
- Two symlink tests remain explicitly skipped for this Windows identity; non-symlink junction/reparse coverage passed.
- No live DB1/DB2, export/regeneration/comparison smoke on approved evidence, CI, commit, push, tag, release, deployment, or freeze decision occurred.

### Prompt 12 decision

Prompt 12 / T06-T12 / G01-G06: **PASS** with the explicitly documented baseline/build-tool/platform limitations above. No unresolved P0/P1/P2 safety or correctness defect was found in the reviewed candidate. Suggested commit message: `test: complete v3.1.2 offline security and evidence gate`. No commit was created because Git write authorization was not granted.

The Prompt 12 stop gate was satisfied by the operator's later explicit Prompt 13 authorization. Prompt 13's separate Git-write requirement was not implicitly broadened by that authorization.

Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

## Prompt 13 Windows CI and exact-candidate gate

- Prerequisite: Prompt 12 / T06-T12 / G01-G06 passed locally and was accepted by the operator.
- Repository: `Prajnanabodhini/Database_Discovery_Tool` (public; connected GitHub identity reports admin/maintain/push access).
- Local branch: `v3.1.1-hardening`, upstream `origin/v3.1.1-hardening`.
- Parent HEAD: `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c`.
- Exact implementation candidate: `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b` (`fix: complete v3.1.2 remediation candidate`).
- Git authorization: after the initial blocked finding, the operator explicitly authorized staging everything in the bounded candidate, committing, pushing the branch, and monitoring its exact-SHA Windows CI.
- Live database authorization: none; no live action occurred.

### Bounded checkpoint audit

The authorized checkpoint staged exactly 91 intended files: 25 prompt-pack files, 36 source files, 21 test files, and nine current documentation/configuration entry points. The staged audit found zero unexpected paths and zero forbidden paths. It excluded local `.vscode/settings.json`, `.env`, ignored `output/`, ignored `git_export/`, runtime evidence, credentials, SQL Server database files, and build/cache artifacts.

`git diff --cached --check` was clean outside three pre-existing Markdown hard-break spaces in the checksum-protected `00_START_HERE.md`; changing those bytes would have invalidated the prompt-pack manifest. The source/test/current-document subset passed `git diff --cached --check`. The final candidate contained 6,502 insertions and 368 deletions across the 91 files.

The commit was pushed by fast-forward from `3afe99b` to `4b4245f` on `origin/v3.1.1-hardening`.

### Workflow review

The tracked `.github/workflows/test.yml` remains unchanged with SHA-256 `F3A1A2B1511F659FD3B7DAFF14A6823ED91E88A2CFCFA48E8E830C8954A8F789`. It retains:

- `push`, `pull_request`, and manual triggers;
- read-only repository permission and checkout with persisted credentials disabled;
- Windows latest and Python 3.11;
- clean `output` / `git_export` assertions before and after the gate;
- editable install with test dependencies;
- compile/import sanity;
- `pytest -q -p no:cacheprovider -m "not live" tests`;
- no MSSQL credentials or live-test invocation.

No workflow weakening, skip, forced-green behavior, secret, or SQL connection was introduced.

### Exact-SHA GitHub evidence

The connected GitHub API returned completed Actions run `49288152054`, workflow `Offline developer quality gate`, run number 11, triggered by the candidate push. Its head SHA is exactly `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b`; status is `completed` and conclusion is `success`.

Job `151648233327`, `Windows / Python 3.11 / offline`, completed successfully. Every reported step completed successfully: setup, checkout, Python setup, clean offline starting-state assertion, dependency installation, compile/import sanity, offline regression suite, post-suite runtime-evidence assertion, post steps, and job completion. The sanitized job log records `272 passed, 343 subtests passed in 7.65s`. No live database test ran and no runtime evidence root was created.

The previously observed green run `34144254035` belonged to parent SHA `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c` and was correctly rejected as stale before the authorized checkpoint. Only run `49288152054` is used to satisfy the implementation-candidate gate.

### Acceptance T13-T16

| ID | Evidence | Status |
|---|---|---|
| T13 | Parent, branch, upstream, bounded 91-file scope, exact candidate SHA, commit and push are recorded. | PASS |
| T14 | Windows/Python 3.11 run `49288152054` completed successfully on exact SHA `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b`. | PASS |
| T15 | Exact-run job, required steps, clean-root assertions and sanitized regression summary were inspected; all passed and live tests remained excluded. | PASS |
| T16 | Stale CI was rejected; Git writes stayed within explicit authorization; no live DB action or unauthorized release/deployment action occurred. | PASS |

### Prompt 13 decision

Prompt 13 / T13-T16: **PASS**. The exact implementation candidate is committed, pushed, and green on the required Windows/Python 3.11 offline workflow. This report update is documentation-only; it does not change the tested production or test tree.

**STOP. Do not start Prompt 14.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.
