# V3.1.2 Remediation Report

## Current reconciled Prompt 01-02 status (2026-12-15)

This section supersedes the stale candidate snapshot immediately below it. It
does not rewrite that earlier execution record.

### Baseline and candidate identity

- Formal reference baseline: `7259de1ebfc32aee6b24105685de40fc7edcb760`,
  the remote merge commit titled `V3.1.1 hardening`.
- Tree-equivalent local parent: `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c`.
  GitHub comparison reports zero changed files between the two commits, with
  `3afe99b` as the merge base. The difference is merge topology only.
- Owner decision: on 2026-12-15 the owner explicitly accepted `3afe99b` as the
  tree-equivalent remediation baseline. No rebase, merge, history rewrite or
  local Git-object fetch is required for baseline scope.
- Current branch/head: `v3.1.1-hardening` at
  `a4e780dfc24d35a987d51102fc68441d5da73fcd`, tracking
  `origin/v3.1.1-hardening` at exactly zero ahead and zero behind.
- Exact implementation candidate: `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b`.
  The head commit after it is the documentation-only Prompt 13 CI record.

### Fresh working-tree and corpus inventory

This is a new measurement, not the historical count recorded before the
candidate checkpoint:

| Item | Reconciled result |
|---|---|
| Git-tracked files | 247 |
| Tracked plus non-ignored untracked files | 249 |
| Modified tracked files | 2: `Prompts/README.md` and this report |
| Untracked non-ignored files | 2: governance errata and local `.vscode/settings.json` |
| Candidate governance scope | Errata and current report/authority update; `.vscode/` excluded as local configuration |
| Ignored private/runtime scope | `.env`, `.venv/`, `output/`, and `git_export/`; none is tracked or approved for publication |

Five prompt-pack directories remain present: four historical generations plus
the active v3.1.2 pack. Historical implementation reports, file audits,
operator/runtime/safety documents, CI workflow, launchers, source, tests and
Web assets remain preserved. The sequential Prompt 01 review and later Prompt
12 independent audit covered the actual candidate corpus; the present
reconciliation does not falsely claim a new manual reread of every unchanged
file. No inaccessible changed text file or changed binary was recorded by the
Prompt 12 audit.

The active pack contains 25 files. Its 24 checksum entries were reverified with
zero missing, mismatched or malformed entries. The original pack was not edited.
`Prompts/V3_1_2_PROMPT_PACK_ERRATA.md` records two numbering clarifications
outside the checksum boundary, and `Prompts/README.md` links that errata.

### Baseline offline evidence and limitations

The connected GitHub API independently verified baseline workflow run
`34145428309`, `Offline developer quality gate`, run 10, for baseline SHA
`7259de1ebfc32aee6b24105685de40fc7edcb760`. Job `101816324000`,
`Windows / Python 3.11 / offline`, completed successfully. Checkout, Python
setup, clean-root assertion, dependency installation, compile/import sanity,
offline regression suite, post-suite no-runtime-evidence assertion and all
post steps completed successfully.

The old raw job log is no longer available through the connected API, so the
master contract's `192 passed, 2 skipped, 251 subtests` remains explicitly a
historical count rather than a newly retrieved result. The baseline run's
successful step conclusions are verified; its detailed count is not
independently reasserted. The original Prompt 02 raw local command log was not
persisted in this report. Later Prompt 11-13 sections contain the permanent
synthetic regressions, complete candidate suite and exact-candidate CI rather
than presenting them as baseline evidence.

No Prompt 01-02 live database connection, real `.env` load, database evidence
write, Git write or runtime-root creation occurred. The system Python's missing
test/runtime dependencies were an environment limitation, not a product test
failure; the approved project virtual environment was used for executable
offline gates.

### Finding-to-source and reproducer scope

| Finding | Owning source | Permanent synthetic reproducer family |
|---|---|---|
| A-01 recursive/indirect read safety | `profiling/read_safety.py`, sampler/profile/relationship orchestration | `tests/test_read_safety.py`, `tests/test_sampler.py` |
| A-02 derivative publication privacy | `git_export.py`, `publication_contract.py`, `evidence_safety.py` | `tests/test_git_export_policy.py` |
| A-03 fail-closed masked samples | `git_export.py`, `evidence_safety.py` | masked-only edge cases and tamper tests in `tests/test_git_export_policy.py` |
| A-04 comparison availability | `comparison/availability.py`, loaders/engine/exporters | `tests/test_comparison.py` |
| A-05 native extrema | `profiling/extrema.py`, `profiling/stages.py` | `tests/test_profiling_extrema.py` |
| A-06 database allowlist | `config.py`, CLI, connection and Web boundaries | `tests/test_database_allowlist.py` |
| A-07 truthful lifecycle | `lifecycle.py`, fullrun/reporting/inventory/registry consumers | `tests/test_run_lifecycle.py`, CLI lifecycle tests |
| A-08 exception-safe cleanup | `connection.py` and caller lifecycle propagation | `tests/test_connection_lifecycle.py` |

This mapping authorizes only the targeted A-01 through A-08 remediation and
direct protected-invariant regressions. It does not authorize unrelated feature
work, publication, deployment or database mutation.

### Acceptance B01-B06 reconciliation

| ID | Evidence | Status |
|---|---|---|
| B01 | Remote baseline, tree-equivalent parent, accepted topology, current branch/head/upstream, exact implementation SHA, dirty state and fresh inventory are recorded above. | PASS |
| B02 | All prompt generations and prior reports are preserved; the sequential review and later full candidate audit covered source/tests/docs/assets. Missing original Prompt 02 raw logs and unavailable old CI detail are disclosed rather than reconstructed. | PASS |
| B03 | Active pack has 25 files and 24/24 verified checksum entries; historical packs remain present and the external errata leaves protected bytes unchanged. | PASS |
| B04 | Exact baseline Windows/Python 3.11 run/job/required-step success is independently verified. The historical test count and missing original local stdout are explicitly distinguished from new execution evidence. | PASS |
| B05 | Baseline and Prompt 01-02 evidence used no live settings, SQL connection or runtime evidence; CI clean-root assertions passed. | PASS |
| B06 | All eight findings are mapped to actual owning source and permanent reproducer families, with the targeted protected scope accepted. | PASS |

Prompt 01-02 / B01-B06 reconciliation: **PASS WITH DISCLOSED HISTORICAL-LOG LIMITATIONS**. No Git write, database connection or application-code change was made during this reconciliation. Subsequent prompt gates remain subject to the newly identified RLS catalogue defect and its ordered remediation.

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

## Prompt 14 separately authorized DB1 read-only validation

- Predecessor: Prompt 13 / T13-T16 passed. Current branch `v3.1.1-hardening` is synchronized with `origin/v3.1.1-hardening` at documentation-only head `a4e780dfc24d35a987d51102fc68441d5da73fcd`; the production/test candidate remains `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b`.
- Exact-head CI: GitHub Actions run `49288850041`, `Offline developer quality gate` run 12, is `completed/success` for current head `a4e780dfc24d35a987d51102fc68441d5da73fcd`.
- Local state: no tracked change existed when Prompt 14 started. Pre-existing local `.vscode/` remains untracked and out of scope.
- Authorization received: permission to start Prompt 14 and evaluate its gate.
- Live DB1 authorization: incomplete. The owner has not yet supplied the mandatory current confirmations for the exact locally configured DB1 target, dedicated least-privilege reader, operational window, permitted modes, effective thresholds/timeouts, and private evidence handling.
- Existing local `.env` presence is not authorization. Its values were not printed, copied into the report, or treated as approval.

### Safety outcome

No live connection, connection test, SQL execution, database identity lookup, metadata scan, profile, export, regeneration, comparison, runtime-root creation, permission change, or credential request occurred. DB2 and full-readonly were not attempted. No Git write was performed for Prompt 14.

### Acceptance V01-V06

| ID | Evidence | Status |
|---|---|---|
| V01 | Prompt-start permission exists, but DB1-specific least-privilege, scope, window, mode, threshold/timeout and evidence-handling authorization is incomplete. | BLOCKED |
| V02 | Dry-run, authorized connection identity and metadata sequence cannot begin before V01. | NOT RUN |
| V03 | DB1 metadata+logic validation cannot begin before V01 and the ordered metadata gate. | NOT RUN |
| V04 | Safe-profile was not explicitly authorized and was not attempted. | NOT RUN |
| V05 | No live evidence exists to audit because the authorization gate blocked all DB activity. | NOT RUN |
| V06 | The authorization limitation is disclosed; DB2 and full-readonly were not attempted, and no live branch is claimed exercised. | PASS |

### Prompt 14 decision

Prompt 14 / V01-V06: **BLOCKED** at the mandatory authorization gate. Before any live action, the owner must confirm—without placing credentials in chat—that the already-configured local DB1 target is exact, the configured identity is a dedicated least-privilege reader, the safe operational window is open, which of `metadata`, `metadata+logic`, and optional `safe-profile` are permitted, that existing bounded thresholds/timeouts and hard ceilings must not be increased, and that evidence remains private/local with only sanitized reporting (plus whether a local Git export is separately authorized).

**STOP. Do not connect to DB1 and do not start Prompt 15.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

### Prompt 14 authorized continuation - supersedes the initial authorization snapshot above

- The owner subsequently authorized DB1 under the listed mandatory conditions, confirming the exact locally configured target, dedicated least-privilege reader, open operational window, unchanged bounded thresholds/timeouts, and private local evidence with sanitized reporting.
- Authorized modes: `metadata` and `metadata+logic`. `safe-profile`, full-readonly, local Git export, publication and DB2 were not explicitly authorized and remain forbidden.
- The local allowlist contains two configured targets. Only its first exact entry was selected internally and is reported as `DB1`; the second entry was neither connected to nor queried. No server, database, login or password value was printed or copied into this report.

#### Preflight, dry-run and connection gate

- Configuration validation passed with trusted authentication, server-name sanitization, one concurrent job and a 60-second query timeout. `output/` and `git_export/` are distinct ordinary directories, and the fixed drive reported approximately 968 GB available.
- The DB1-scoped metadata dry-run passed: 37 registered queries, zero unsafe queries and `connection_attempted=false`.
- The first local Python 3.11 connection command stopped before a connection because `pyodbc` was unavailable. It created no evidence and sent no SQL. The existing project Python 3.13 environment contained the already-installed binding and was used without installing or downloading anything.
- The authorized DB1 connection check then passed. `connection_identity`, `server_capabilities` and `database_capabilities` each returned one row; the database identity matched the exact selected allowlist entry, server names were sanitized and login names were redacted.

#### Metadata-only evidence review

Private run alias `DB1-METADATA-1` completed as `COMPLETE_WITH_WARNINGS` / `SUCCESS_WITH_WARNINGS`, with `COMPLETE` discovery coverage and all 20 expected stages accounted. Fourteen stages passed and six data/profile/logic stages were correctly `SKIPPED_BY_MODE`; there were no missing, failed, unexpected or duplicate stages. The pre-run safety record confirms registered SQL safe, masking enabled, positive timeout and positive large-table threshold.

The independent local integrity check verified all 162 checksum entries with zero missing, mismatched or malformed records. No Git export, regeneration, comparison, publication, source mutation or DB2/full-readonly action occurred.

One contained metadata query warning materially changes coverage. The `security_predicates` query returned SQL Server error 207 because the target catalogue does not expose the expected `predicate_id` column. The error was recorded and the `row_level_security_read_safety` evidence category is truthfully `UNSUPPORTED`; it is not a permission or timeout error. This limitation requires explicit operator acceptance before `metadata+logic` may begin. No RLS safety branch is claimed live-tested.

#### Current acceptance V01-V06

| ID | Evidence | Status |
|---|---|---|
| V01 | Current DB1-specific target, least privilege, scope, window, unchanged limits and private evidence handling were confirmed; DB1-only selection was enforced. | PASS |
| V02 | DB1 dry-run and identity/capability check passed. Metadata completed with 20/20 coverage and verified checksums, but the RLS catalogue warning requires operator acceptance before this row can close. | BLOCKED |
| V03 | DB1 metadata+logic has not run because the ordered metadata warning-acceptance gate is open. | NOT RUN |
| V04 | Safe-profile was not explicitly authorized and was not attempted. | NOT RUN |
| V05 | Metadata manifest/lifecycle and 162 checksums were independently audited; the final DB1 evidence audit remains open until the authorized sequence ends. | NOT RUN |
| V06 | The unsupported RLS catalogue coverage and unexercised safe-profile branch are disclosed; DB2/full-readonly were not attempted. | PASS |

Prompt 14 / V01-V06 remains **BLOCKED** pending explicit operator acceptance of the contained `security_predicates` / RLS catalogue limitation. If accepted, continue with DB1 `metadata+logic` only. Do not run `safe-profile` or create a local Git export without new explicit authorization.

**STOP. Do not run metadata+logic and do not start Prompt 15 until the warning is accepted.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

### Prompt 14 final continuation - supersedes the warning-acceptance stop above

The operator explicitly accepted the contained `security_predicates` / RLS catalogue limitation and authorized DB1 `metadata+logic` only. No additional mode, target, threshold, export or publication permission was inferred.

#### Metadata+logic evidence review

Private run alias `DB1-LOGIC-1` completed as `COMPLETE_WITH_WARNINGS` / `SUCCESS_WITH_WARNINGS`, with `COMPLETE` discovery coverage and all 20 expected stages accounted. Seventeen stages passed and the three user-data stages were correctly `SKIPPED_BY_MODE`; there were no missing, failed, unexpected or duplicate stages. The only recorded warning was the previously accepted `security_predicates` catalogue incompatibility.

The independent integrity check verified all 989 checksum entries with zero missing, mismatched or malformed records. Static logic evidence contained 822 available definitions and 2,545 dependency rows. It truthfully retained 834 unresolved identifiers, seven ambiguous references and 23 caller-dependent references rather than inventing resolution. The 114 cross-database references were documented statically and every `queried_external_system` value was false; no linked-server or external-table object was present. SQL Agent evidence contained three catalogue rows and four static step references, including one opaque and two external references; no job, step, definition, procedure or function was invoked.

The independent masking/privacy audit passed across 987 evidence files: 806 columns were classified, 145 were marked sensitive, no sensitive values were inspected because profiling/sampling was disabled, every publication/privacy control reported true, and the violation list was empty. `COLUMN_PROFILE.csv`, `SAMPLE_INDEX.csv` and `LOW_CARDINALITY_VALUES.csv` contained zero rows. Only `V3_1_2_REMEDIATION_REPORT.md` changed in the tracked tree; the private ignored evidence remained local.

Across the authorized sequence, the successful live operations were the DB1 identity/capability check, metadata run and metadata+logic run. The earlier Python 3.11 dependency failure stopped before connection. DB2, safe-profile, full-readonly, local Git export, regeneration, comparison, publication, permission changes and threshold increases were not attempted.

#### Final acceptance V01-V06

| ID | Evidence | Status |
|---|---|---|
| V01 | Current DB1 target, least-privilege identity, scope, window, unchanged limits and private evidence handling were confirmed; only the first exact configured target was selected. | PASS |
| V02 | DB1 dry-run, identity/capability check and metadata sequence passed; 162 metadata checksums verified and the single RLS limitation was disclosed and accepted. | PASS |
| V03 | DB1 metadata+logic completed with 20/20 stage coverage, 989 verified checksums, static definitions/dependencies/SQL Agent evidence, zero external queries and zero discovered-code invocation. | PASS |
| V04 | Safe-profile was explicitly outside the authorization used for this run and was not attempted, as permitted by the Prompt 14 contract. | NOT APPLICABLE |
| V05 | Local manifest, lifecycle, checksums, feature availability, error evidence, privacy audit and tracked-source preservation were independently reviewed. | PASS |
| V06 | RLS catalogue incompatibility, unresolved/ambiguous/caller-dependent references, opaque/external static SQL Agent references and the unexercised safe-profile branch are disclosed; DB2/full-readonly were not attempted. | PASS |

Prompt 14 / V01-V06: **PASS WITH ACCEPTED CONTAINED LIMITATIONS**. The authorized DB1 sequence completed without a mandatory-stage failure, unsafe query, external traversal, source mutation or privacy violation. The report update is local and uncommitted because no new Git-write authorization was supplied for Prompt 14.

**STOP. Do not start Prompt 15 until separately authorized.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

## Prompt 15 separately authorized DB2 read-only validation

- Predecessor: Prompt 14 / V01-V06 passed with accepted contained limitations. Prompt 13 remains valid for current documentation-only head `a4e780dfc24d35a987d51102fc68441d5da73fcd` and production/test candidate `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b`.
- Local tracked state at start: only this remediation report has the authorized Prompt 14 working-tree update; no production or test file changed. Pre-existing local `.vscode/` remains untracked.
- Authorization received: the owner explicitly named DB2 and authorized Prompt 15 to start.
- Mandatory DB2 conditions still unconfirmed: exact second locally configured target, dedicated least-privilege reader, permitted modes, currently open safe window, unchanged thresholds/timeouts and private evidence handling. Prompt 15 forbids inferring those conditions from DB1.

### Initial safety outcome

No DB1 or DB2 connection, connection test, SQL execution, discovery, runtime-root creation, export, regeneration, comparison, publication, permission change or Git write occurred under Prompt 15. No credential was requested or exposed.

### Initial acceptance V07-V10

| ID | Evidence | Status |
|---|---|---|
| V07 | DB2 was explicitly named, but its exact identity, least-privilege reader and complete operational authorization conditions remain unconfirmed. | BLOCKED |
| V08 | Ordered DB2 dry-run/live sequence cannot begin before V07. | NOT RUN |
| V09 | No DB2 evidence exists to audit because the authorization gate blocked live activity. | NOT RUN |
| V10 | DB1 evidence has not been opened for mutation and no DB1 connection or cross-database action occurred under Prompt 15. | PASS |

Prompt 15 / V07-V10: **BLOCKED** at the mandatory DB2 authorization gate. The owner must confirm, without sharing credentials, that the second exact locally configured target is DB2, its configured identity is a dedicated least-privilege reader, the safe window is open, which of `metadata`, `metadata+logic` and optional `safe-profile` are permitted, existing bounded thresholds/timeouts and hard ceilings remain unchanged, and evidence remains private/local with sanitized reporting only (plus whether local Git export is separately authorized).

**STOP. Do not connect to DB2 and do not start Prompt 16.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

### Prompt 15 authorized continuation - supersedes the initial authorization snapshot above

The owner confirmed the bounded DB2 conditions: second exact configured target, dedicated least-privilege reader, open safe window, `metadata` and `metadata+logic`, unchanged limits/timeouts and private local evidence. `safe-profile`, full-readonly, Git export, publication, DB1 connection and threshold changes remain unauthorized.

Before DB2 activity, aggregate SHA-256 fingerprints were recorded for both Prompt 14 DB1 run containers: 163 metadata files and 990 metadata+logic files. Configuration validation confirmed exactly two targets; only the second exact entry was selected internally as `DB2`.

#### DB2 preflight, connection and metadata

- The DB2-scoped metadata dry-run passed: 37 registered queries, zero unsafe queries, one selected target and `connection_attempted=false`.
- The DB2 identity/capability check passed. `connection_identity`, `server_capabilities` and `database_capabilities` each returned one row; the live database matched the exact second allowlist entry, server names were sanitized and login names were redacted.
- Private run alias `DB2-METADATA-1` completed as `COMPLETE_WITH_WARNINGS` / `SUCCESS_WITH_WARNINGS`, with all 20 expected stages accounted. Fourteen stages passed and six logic/data/profile stages were correctly `SKIPPED_BY_MODE`; there were no missing, failed, unexpected or duplicate stages.
- The independent integrity check verified all 273 checksum entries with zero missing, mismatched or malformed records.
- Both DB1 aggregate fingerprints remained exactly unchanged after the DB2 connection check and metadata run.

DB2 independently exhibits the same contained catalogue incompatibility observed on DB1. The `security_predicates` query returned SQL Server error 207 for the unavailable `predicate_id` column, and `row_level_security_read_safety` is truthfully `UNSUPPORTED`. It was not a permission or timeout failure. Prompt 15 requires independent operator acceptance of this DB2 coverage limitation before `metadata+logic`; DB1 acceptance is not reused.

#### Current acceptance V07-V10

| ID | Evidence | Status |
|---|---|---|
| V07 | DB2 exact identity, least privilege, bounded scope/window/limits and private evidence handling were confirmed; the connection identity matched the second allowlist entry. | PASS |
| V08 | DB2 dry-run and metadata completed with 20/20 coverage and 273 verified checksums, but the DB2-specific RLS warning requires acceptance before metadata+logic. | BLOCKED |
| V09 | Metadata integrity was audited; final DB2 evidence/privacy audit remains open until the ordered sequence ends. | NOT RUN |
| V10 | Both DB1 run-container fingerprints remain unchanged; no DB1 connection, evidence reuse or cross-database query occurred. | PASS |

Prompt 15 / V07-V10 remains **BLOCKED** pending explicit acceptance of DB2's contained `security_predicates` / RLS catalogue limitation. If accepted, continue with DB2 `metadata+logic` only.

**STOP. Do not run DB2 metadata+logic and do not start Prompt 16 until the warning is accepted.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

### Prompt 15 final continuation - supersedes the warning-acceptance stop above

The operator explicitly accepted DB2's contained `security_predicates` / RLS catalogue limitation and authorized DB2 `metadata+logic` only. No additional mode, target, export or publication permission was inferred.

#### DB2 metadata+logic evidence review

Private run alias `DB2-LOGIC-1` completed as `COMPLETE_WITH_WARNINGS` / `SUCCESS_WITH_WARNINGS`, with `COMPLETE` discovery coverage and all 20 expected stages accounted. Seventeen stages passed and the three user-data stages were correctly `SKIPPED_BY_MODE`; there were no missing, failed, unexpected or duplicate stages. The only recorded warning was the accepted `security_predicates` catalogue incompatibility.

The independent integrity check verified all 1,105 checksum entries with zero missing, mismatched or malformed records. Static logic evidence contained 827 available definitions and 2,495 dependency rows. It truthfully retained 260 unresolved identifiers, 12 ambiguous references and 24 caller-dependent references. The 114 cross-database references were documented statically and every `queried_external_system` value was false; no linked-server or external-table object was present. SQL Agent evidence contained three catalogue rows and four static step references, including one opaque and two external references; no job, step, definition, procedure or function was invoked.

The independent masking/privacy audit passed across 1,103 evidence files: 2,089 columns were classified, 275 were marked sensitive, no sensitive values were inspected because profiling/sampling was disabled, every publication/privacy control reported true, and the violation list was empty. `COLUMN_PROFILE.csv`, `SAMPLE_INDEX.csv` and `LOW_CARDINALITY_VALUES.csv` contained zero rows.

Summary-level review recorded real DB1/DB2 visibility/schema differences without normalizing them into false equivalence: DB1/DB2 static definition counts were 822/827, dependency counts 2,545/2,495, unresolved references 834/260, ambiguous references 7/12, caller-dependent references 23/24, and classified-column counts 806/2,089. Both documented 114 three-part references with zero external queries and the same contained RLS catalogue limitation. No actual run comparison, cross-database SQL join or Prompt 16 smoke was performed.

After all DB2 activity, the aggregate hashes and file counts for both DB1 run containers remained exactly unchanged. Only `V3_1_2_REMEDIATION_REPORT.md` changed in the tracked tree; all private runtime evidence remains ignored and local.

Across the authorized sequence, the successful live operations were the DB2 identity/capability check, metadata run and metadata+logic run. DB1, safe-profile, full-readonly, local Git export, regeneration, comparison, publication, permission changes and threshold increases were not attempted.

#### Final acceptance V07-V10

| ID | Evidence | Status |
|---|---|---|
| V07 | Independent bounded DB2 authorization was confirmed; the live identity matched the exact second allowlist entry and the first target was never selected. | PASS |
| V08 | DB2 dry-run, metadata and metadata+logic completed in order with 20/20 coverage; 273 and 1,105 checksums verified, and the single RLS limitation was disclosed and accepted. Safe-profile was outside the authorization and not attempted. | PASS |
| V09 | DB2 manifest, lifecycle, checksums, availability, errors, static dependency/external evidence and privacy audit passed with zero external query, invocation or sensitive-value scan. | PASS |
| V10 | Both DB1 evidence fingerprints remained unchanged; no DB1 connection, stale metadata reuse, cross-database SQL join or shared run path occurred. | PASS |

Prompt 15 / V07-V10: **PASS WITH ACCEPTED CONTAINED LIMITATIONS**. The authorized DB2 sequence completed without a mandatory-stage failure, unsafe query, external connection, DB1 mutation, sensitive leak or runtime-evidence commit. The report update is local and uncommitted because no new Git-write authorization was supplied for Prompt 15.

**STOP. Do not start Prompt 16 until separately authorized.** Overall v3.1.2 freeze status remains **NOT READY TO FREEZE**.

## Prompt 03 corrective re-entry - SQL Server RLS catalogue contract

Date: 2026-12-15. This corrective re-entry supersedes the earlier treatment of
the DB1/DB2 `security_predicates` warning as a contained target-catalogue
limitation. Independent source review, Microsoft catalogue documentation and a
guarded metadata-only inspection showed that both approved targets expose
`sys.security_predicates.security_predicate_id`. The candidate incorrectly
selected `sp.predicate_id`, causing SQL Server error 207 and making required RLS
safety evidence unavailable. `is_enabled` was already obtained correctly from
the joined `sys.security_policies` view.

### Red-to-green regression

- Added
  `MetadataCompletenessTests.test_security_predicates_uses_documented_catalogue_columns`
  in `tests/test_metadata_completeness.py`.
- Pre-fix result: **FAIL**, one failed test. The assertion proved that the
  registered query did not contain
  `sp.security_predicate_id AS predicate_id` and still contained
  `sp.predicate_id`.
- Smallest compatible production fix in `queries.py`:
  - select `sp.security_predicate_id AS predicate_id`;
  - order by `sp.security_predicate_id`;
  - retain the existing output field `predicate_id`, comparison identity,
    policy join and `pol.is_enabled` contract.
- Focused post-fix result: **PASS**, one passed test.
- Affected offline gate: **PASS**, `102 passed, 221 subtests passed`, covering
  metadata completeness, recursive read safety, sampling, full-run
  orchestration, native extrema, comparison and inventory.
- Clean no-configuration dry-run: **PASS**, 37 registered queries, zero unsafe
  queries, `connection_attempted=false`, metadata mode and no configured server.

### Safety and scope

The fix changes only a catalog metadata column reference and preserves a single
guarded `SELECT`. It does not query user data, weaken fail-closed read safety,
change thresholds, execute a policy/function/program/job, traverse an external
system or change the database. No live database connection occurred during this
implementation step. The live metadata-only catalogue inspection used to
diagnose the defect occurred during the separately authorized planning audit
and returned system-view column names only.

| Acceptance | Corrective evidence | Status |
|---|---|---|
| S07 | RLS catalogue SQL now uses the documented predicate identifier and policy enablement source; enabled/opaque/incomplete RLS denial regressions remain green. | PASS (offline) |
| S08 | Existing integration regression still proves RLS denial precedes profile, count, sample and relationship driver calls. | PASS |
| S10 | Metadata policy remains no-user-data-scan and all 37 registered SQL specs pass the read-only validator. | PASS |

Prompt 03 corrective gate: **PASS FOR THE FOCUSED OFFLINE FIX**. This source
change invalidates the earlier Prompt 12 complete-suite conclusion, Prompt 13
exact-SHA CI and Prompt 14/15 live evidence for final-candidate purposes. Those
gates must be repeated in order before Prompt 16 may start. No commit or push
was performed.

## Prompt 03 corrective re-entry - Step 5 catalogue-contract regressions

Date: 2026-12-15. Step 5 expanded the permanent synthetic/offline regression
contract around the corrected RLS catalogue query. No production source change
was required in this step.

### Added contract coverage

- `tests/test_read_safety.py` now proves that enabled policy representations
  (`True`, numeric/string `1`, and the accepted textual true forms) deny the
  affected read, while explicit disabled representations allow the otherwise
  safe local table. A predicate row with missing enablement evidence is denied
  conservatively rather than treated as disabled.
- The run adapter now has an explicit regression proving that an error recorded
  for `security_predicates` makes the required safety catalogue incomplete and
  denies the data read with
  `INCOMPLETE_SAFETY_CATALOGUE_SECURITY_PREDICATES`.
- `tests/test_metadata_completeness.py` now exercises a successful
  `security_predicates` result through the metadata runner, proves a `PRESENT`
  feature-support state, and verifies persistence of the stable exported
  `predicate_id` field and `is_enabled` value.
- `tests/test_comparison.py` now proves that two RLS rows retain the comparison
  identity `(target_object_id, policy_object_id, predicate_id)` and that a
  disabled-to-enabled transition is reported as one `CHANGED` row, not a false
  remove/add pair.

### Offline evidence

- Focused read-safety, metadata-completeness and comparison gate: **PASS**,
  `44 passed, 103 subtests passed`.
- Broader affected gate covering metadata completeness, recursive read safety,
  sampling, full-run orchestration, native extrema, comparison and inventory:
  **PASS**, `105 passed, 235 subtests passed`.
- The tests used synthetic catalogue rows and temporary local artifacts only.
  No SQL connection, network request, user-data read, external traversal or
  database mutation occurred.

| Acceptance | Step 5 evidence | Status |
|---|---|---|
| S07 | Enabled, disabled, unknown and unavailable RLS catalogue states have explicit conservative regressions. | PASS (offline) |
| S08 | Existing all-driver denial regression remains green, and a catalogue error is now explicitly denied by the run adapter. | PASS |
| S09 | The stable exported predicate identity and enablement transition are preserved and compared truthfully. | PASS |
| S10 | Metadata support records a successful RLS catalogue as `PRESENT`; no metadata-only user-data scan was added. | PASS |

Step 5 corrective gate: **PASS**. The new tests strengthen the candidate but do
not replace the later complete-suite, exact-SHA Windows CI, DB1 or DB2 reruns.
No commit or push was performed.

## Prompt 12 corrective re-entry - Step 6 complete offline/security gate

Date: 2026-12-15. This section supersedes the earlier Prompt 12 result for the
post-RLS-correction candidate. The gate used the current explicitly documented
uncommitted snapshot; no live configuration or production `.env` was loaded.

### Candidate and inventory

- Branch and HEAD: `v3.1.1-hardening` at
  `a4e780dfc24d35a987d51102fc68441d5da73fcd`, tracking
  `origin/v3.1.1-hardening`.
- Accepted tree-equivalent remediation baseline:
  `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c`.
- Inventory: 247 tracked files and 249 tracked-plus-nonignored files. The
  intended remediation candidate contains 248 files: the tracked tree plus
  `Prompts/V3_1_2_PROMPT_PACK_ERRATA.md`. The unrelated untracked
  `.vscode/settings.json` contains only an editor environment-file preference
  and is excluded from the candidate.
- Baseline-to-working-tree Git diff contains 91 tracked paths; adding the
  intended errata gives 92 candidate paths. Current Step 4-6 local changes are
  the RLS query correction, three test modules, prompt governance/reporting and
  the errata. No staging or commit exists for this corrective candidate.
- Local gate platform: Windows 10 build 19045, CPython 3.13.14. Source,
  installed distribution and `pyproject.toml` versions all resolve to `0.3.2`.

### Executed offline evidence

| Check | Result |
|---|---|
| Exact CI pytest scope: `python -m pytest -q -p no:cacheprovider -m "not live" tests` | **PASS**: `274 passed, 2 skipped, 357 subtests passed` in 22.97 seconds. |
| Documented `python main.py self-test` | **PASS**: the same `274/2/357` result in 18.43 seconds; `connection_attempted=false`, `output_or_export_created=false`. |
| Compile/import/application factory | **PASS**: `main.py` and `src` compiled; package, regeneration and Web imports passed; Flask construction exposed 22 routes and created no runtime root. |
| Help surfaces | **PASS**: canonical launcher and package CLI help completed successfully. |
| Unconfigured dry-run | **PASS**: 37 registered statements were `SAFE`, server/database were unconfigured and `connection_attempted=false`. |
| Fail-fast connection/root harness | **PASS** after two explained harness corrections: zero socket attempts, zero database attempts and no output/export root. |
| Dependency/version checks | **PASS**: `pip check` reported no broken requirements; all three version sources are `0.3.2`. |
| Prompt integrity | **PASS**: 25 pack files, 24/24 checksum entries, zero malformed/missing/mismatched entries; manifest parsed. |
| Candidate privacy/forbidden-file scan | **PASS**: no assigned secret-value pattern in the seven intended changed/untracked candidate files; no tracked SQL Server data/backup file or runtime root. The broad filename match was only the documented `.env.example` template. |
| Diff hygiene | **PASS**: `git diff --check` reported only informational LF-to-CRLF notices. |

The first fail-fast harness attempt targeted a nonexistent module-level
`connection.pyodbc`; `pyodbc` is intentionally imported inside `connect()`.
The second targeted a nonexistent module-level `cli.connect`; the CLI also
loads connection helpers only in connection commands. Both attempts stopped
before application execution and therefore provide no product failure
evidence. The corrected harness blocked `pyodbc` import plus socket calls and
passed app construction and dry-run with no attempt recorded.

The two test skips are the existing Windows privilege-dependent symlink
creation cases in `test_file_browser.py`. Junction/reparse containment coverage
remains active and passed; no new skip or xfail was introduced.

### Security execution boundaries

| Boundary | Re-audit result |
|---|---|
| Registered and dynamic SQL | Every enumerated driver execution remains behind `validate_read_only_sql` and `ReadOnlyCursor`; the dry-run accepted only the 37 registered guarded statements. |
| User-data reads | Recursive local-only eligibility, RLS/external/computed safeguards, mode ceilings and pre-driver denial regressions all passed. Metadata modes retain zero user-data scans. |
| Connections and lifecycle | Database allowlisting, `ApplicationIntent=ReadOnly`, autocommit-off, timeout, rollback/close and primary-exception preservation regressions passed. No Step 6 connection was attempted. |
| Web and filesystem | Loopback host, same-origin/CSRF, action/database allowlists, single-job control, renderer/path containment and junction/reparse tests passed. Import/help/app/dry-run remained lazy. |
| Publication and comparison | Staged derivative verification, source preservation, masking, availability, regeneration and comparison regressions passed using temporary synthetic evidence only. |
| Arbitrary execution | Static scan found no `shell=True`, Python `eval`/`exec`, `os.system`, arbitrary SQL endpoint or stored-program/job invocation. The developer self-test remains fixed-argv with `shell=False`. |

### Corrective acceptance T06-T12 and G01-G06

| ID | Evidence | Status |
|---|---|---|
| T06 | Complete offline suite passed at `274 passed, 2 skipped, 357 subtests passed`. | PASS |
| T07 | Explicit fixed-argv self-test passed, excluded `live`, attempted no DB connection and created no runtime root. | PASS |
| T08 | Compile, imports, 22-route app construction and both help surfaces passed lazily. | PASS |
| T09 | Unconfigured dry-run validated all 37 registered statements as safe. | PASS |
| T10 | Existing two Windows symlink privilege skips are disclosed; junction/reparse and remaining containment tests passed. | PASS |
| T11 | SQL execution guards and static arbitrary-execution/runtime-pytest boundaries remain intact. | PASS |
| T12 | Corrected fail-fast harness recorded zero socket/DB attempts and no temporary runtime roots; no production `.env` was loaded. | PASS |
| G01 | All enumerated SQL execution families remain guarded; no mutation, discovered-code execution or external traversal path was found. | PASS |
| G02 | Web host/origin/CSRF/action/database/job protections passed the complete suite. | PASS |
| G03 | Output, export, browser, regeneration and comparison containment/lifecycle regressions passed. | PASS |
| G04 | Intended corrective files passed the secret-pattern/privacy review; publication regressions passed. | PASS |
| G05 | No tracked runtime root, live `.env`, credential, SQL Server data/backup file or new runtime evidence was found; pack checksums remain valid. | PASS |
| G06 | Version identity is `0.3.2`; README/operator docs retain the truthful **NOT READY TO FREEZE** status and prompt governance points to the active pack plus errata. | PASS |

Step 6 / Prompt 12 corrective gate: **PASS**. No unresolved P0/P1/P2 defect was
found in the corrective diff or protected regression scope. This is local
offline evidence only: the earlier exact-SHA CI and DB1/DB2 evidence remain
invalidated for the corrected candidate and must be repeated in order. No live
database, Git staging, commit, push, CI trigger, merge, tag, release or
deployment occurred.

## Prompt 13 corrective re-entry - Step 7 exact-candidate Windows CI

Date: 2026-12-15. The operator authorized Step 7 after accepting the corrective
Prompt 12 gate. This checkpoint supersedes the earlier Prompt 13 evidence for
the implementation candidate while preserving its historical record.

### Bounded corrective checkpoint

- Parent: `a4e780dfc24d35a987d51102fc68441d5da73fcd`.
- Exact corrective implementation candidate:
  `0d146b04594262d22abd57ff4e50d802cd1233cf`
  (`fix: correct SQL Server RLS catalogue contract`).
- Branch/upstream: `v3.1.1-hardening` / `origin/v3.1.1-hardening`.
- The index contained exactly seven reviewed paths: the RLS query, three
  regression modules, remediation report, prompt README and external errata.
  It contained 676 insertions and three deletions.
- The staged-path comparison had zero scope mismatches, zero assigned-secret
  pattern matches, zero SQL Server data/backup files and zero `.env`, runtime
  evidence or export-root paths. `git diff --cached --check` passed.
- Unrelated `.vscode/settings.json`, ignored private `.env`, `output/`,
  `git_export/`, caches and local runtime evidence were excluded.
- Push was a fast-forward from `a4e780d` to `0d146b0` on the existing branch.
  No merge, tag, release, deployment or history rewrite occurred.

The tracked workflow remained byte-identical with SHA-256
`F3A1A2B1511F659FD3B7DAFF14A6823ED91E88A2CFCFA48E8E830C8954A8F789`.
It retained Windows/Python 3.11, a clean-start runtime-root assertion,
dependency installation, compile/import sanity, the explicit `not live`
pytest selector and the post-suite no-runtime-evidence assertion.

### Exact-SHA GitHub Actions evidence

GitHub Actions run `49404348146`, workflow `Offline developer quality gate`,
run number 13, was triggered by the push. Its head SHA is exactly
`0d146b04594262d22abd57ff4e50d802cd1233cf`; status is `completed` and
conclusion is `success`.

Job `152062384005`, `Windows / Python 3.11 / offline`, completed successfully.
Every reported step passed: job setup, checkout, Python setup, clean offline
starting-state assertion, project/test dependency installation, compile/import
sanity, offline regression suite, post-suite no-runtime-evidence assertion and
post-job cleanup.

The decoded 339-line job log confirms the command
`python -m pytest -q -p no:cacheprovider -m "not live" tests` and reports
`276 passed, 357 subtests passed in 4.61s`. The two Windows symlink tests that
were privilege-skipped locally ran in CI, explaining the local
`274 passed, 2 skipped` versus CI `276 passed`; the subtest count is identical.
No live test, database credential, SQL connection or runtime evidence creation
was used by the workflow.

### Corrective acceptance T13-T16

| ID | Evidence | Status |
|---|---|---|
| T13 | Exact seven-file scope, parent, branch/upstream, candidate commit `0d146b0` and fast-forward push are recorded. | PASS |
| T14 | Windows/Python 3.11 run `49404348146` completed successfully on exact SHA `0d146b04594262d22abd57ff4e50d802cd1233cf`. | PASS |
| T15 | Job `152062384005`, all required steps, explicit live-test exclusion, clean-root assertions and actual `276/357` log result were verified. | PASS |
| T16 | Stale earlier CI was not reused; the current exact-SHA gate passed before any DB1/DB2 rerun, and Git writes stayed within the authorized branch scope. | PASS |

Step 7 / Prompt 13 corrective gate: **PASS**. This report addition is
documentation-only and does not alter the green candidate's production or test
tree. The earlier DB1/DB2 evidence remains invalidated until those gates are
separately repeated. No live database, merge, tag, release or deployment
occurred.

## Prompt 14 corrective re-entry - Step 8 authorized DB1 validation

Date: 2026-12-15. The operator explicitly started Step 8 after the corrected
Prompt 13 gate passed. That authorization was applied to the previously defined
bounded DB1 contract: the first exact configured target, the established
dedicated least-privilege reader and current safe window, unchanged limits and
timeouts, private local evidence, and `metadata` plus `metadata+logic` only.
Safe-profile, full-readonly, DB2, Git export, publication, permission changes
and threshold increases were not authorized or attempted.

### Preflight and identity gate

- Branch head was documentation-only SHA
  `7e9c7c402a532f2558eee65a890d0ba7a42e1b5c`; its production/test tree had
  zero differences from exact green implementation candidate
  `0d146b04594262d22abd57ff4e50d802cd1233cf`.
- The local allowlist contained two targets. Only the first exact entry was
  selected internally and reported as `DB1`; selected-target count was one.
  Output and Git-export roots resolved separately, masking remained enabled,
  timeout was 60 seconds, configured sample limit was 50, profile threshold was
  1,000,000 and exact-count threshold was 100,000. Both authorized modes
  resolved to `permits_data_scans=false`. Workspace-drive free space exceeded
  900 GB.
- DB1-scoped dry-run passed with 37 registered statements, zero unsafe
  statements and `connection_attempted=false`.
- One authorized connection lifecycle ran only the three fixed
  identity/capability queries. The returned database matched the selected first
  target; server and login were sanitized, visibility scope was hashed, and
  rollback/close protections applied. No target name, server, login or
  credential was emitted into this report.

### Metadata run and audit

Private alias `DB1-METADATA-CORRECTIVE` completed as `COMPLETE` / `SUCCESS`
with `COMPLETE` discovery and 20/20 stage coverage. Fourteen stages passed and
six non-metadata stages were correctly `SKIPPED_BY_MODE`; no stage failed,
duplicated or went missing.

The independent audit verified all 162 checksum entries with zero missing or
mismatched files. There were zero warnings and zero discovery errors. The
corrected `security_predicates` query executed successfully and recorded
`ABSENT` with zero visible rows, replacing the earlier false SQL error and
unsupported-coverage result. `COLUMN_PROFILE.csv`, `SAMPLE_INDEX.csv` and
`LOW_CARDINALITY_VALUES.csv` contained zero data rows, and the resolved mode
policy prohibited data scans.

### Metadata+logic run and audit

Private alias `DB1-LOGIC-CORRECTIVE` completed as `COMPLETE` / `SUCCESS` with
`COMPLETE` discovery and 20/20 stage coverage. Seventeen stages passed and the
three data/profile stages were correctly `SKIPPED_BY_MODE`; warning and error
counts were zero.

The independent audit verified all 989 checksum entries. Static evidence
contained 822 available definition rows and 2,545 dependency rows, including
834 unresolved, seven ambiguous and 23 caller-dependent references retained
truthfully rather than guessed. It documented 114 cross-database/server
references statically with every `queried_external_system` value false. SQL
Agent evidence contained three catalogue rows and four sanitized static step
references; no raw command field persisted and no job, step, procedure or
function was invoked. The RLS catalogue again recorded `ABSENT` without error.
All three user-data artifacts remained empty and the resolved policy prohibited
data scans.

The live run itself completed before the first post-run audit attempt failed:
Python's default CSV parser rejected one large sanitized definition above its
131,072-byte field limit. This was an offline audit-harness limitation after
the connection closed, not a discovery or database failure. The database run
was not repeated. Raising the local parser limit and auditing the completed
container in place produced the successful results above.

### Privacy, integrity and residual coverage

The two private run containers contained 163 and 990 files. Their generated
masking-safety audits both reported `PASS`: all 12 checks true, zero violations,
806 classified columns, 145 sensitive columns and zero sensitive values
inspected. Aggregate fingerprints were recorded locally for later DB1
preservation checks; raw hashes, paths, object identities and evidence content
were not published. Runtime roots remained ignored and private. The tracked
tree remained synchronized with upstream except for this local sanitized report
update and the pre-existing excluded `.vscode/` directory.

No enabled RLS policy was present, so the enabled-policy denial branch was not
exercised live; its corrected catalogue contract and fail-closed behavior are
covered by the Step 4-6 synthetic tests. External, unresolved, ambiguous and
caller-dependent references were documented statically but not traversed.
Native extrema, profiling, sampling, relationship validation, export and
full-readonly branches were outside this authorization.

### Corrective acceptance V01-V06

| ID | Evidence | Status |
|---|---|---|
| V01 | Current Step 8 authorization was bounded to the exact first configured DB1 target, established least-privilege reader/window, unchanged limits, private evidence and two non-scanning modes. | PASS |
| V02 | DB1 dry-run, identity/capability gate and metadata run passed; 20/20 coverage, 162 checksums, zero warnings/errors and corrected RLS `ABSENT` evidence were verified. | PASS |
| V03 | DB1 metadata+logic passed with 20/20 coverage, 989 checksums, static definition/dependency/SQL Agent evidence, zero user-data scans, zero external queries and zero discovered-code invocation. | PASS |
| V04 | Safe-profile was outside the current authorization and was not attempted, as permitted by Prompt 14. | NOT APPLICABLE |
| V05 | Both manifests, lifecycles, checksums, availability, errors and masking-safety audits passed with source/runtime separation preserved. | PASS |
| V06 | Absent live enabled-RLS/profile branches and unresolved/ambiguous/static external references are disclosed; DB2 and full-readonly were not attempted. | PASS |

Step 8 / Prompt 14 corrective gate: **PASS WITH DISCLOSED UNEXERCISED
BRANCHES**. Exactly three DB1 connection lifecycles occurred: fixed
identity/capability, metadata, and metadata+logic. No DB2 connection, mutation,
user-data scan, external-system query, discovered-code execution, export,
publication, Git staging, commit or push occurred.

## Prompt 15 corrective re-entry - Step 9 authorized DB2 validation

Date: 2026-12-15. The operator independently authorized Step 9 after the
corrective DB1 gate passed. The authorization was applied only to the second
exact configured target under the established dedicated least-privilege reader
and safe window, unchanged limits/timeouts, private local evidence, and
`metadata` plus `metadata+logic`. DB1 connections, safe-profile, full-readonly,
Git export, publication, permission changes and threshold increases remained
outside scope.

### Independent DB2 preflight and identity gate

- The local allowlist contained two targets and only its second exact entry was
  selected internally as `DB2`; selected-target count was one. Production/test
  files still had zero difference from green implementation SHA
  `0d146b04594262d22abd57ff4e50d802cd1233cf`.
- Output/export roots remained isolated, masking enabled, query timeout 60
  seconds, sample limit 50, profile threshold 1,000,000 and exact-count
  threshold 100,000. Both authorized modes resolved to
  `permits_data_scans=false`.
- Before any DB2 activity, the two corrective DB1 containers were fingerprinted
  across all relative paths and file contents: 163 metadata files and 990
  metadata+logic files.
- DB2-scoped dry-run passed with all 37 statements safe, selected-target count
  one and `connection_attempted=false`.
- One authorized connection lifecycle ran only the three fixed
  identity/capability queries. The returned database matched the selected
  second target; server and login were sanitized, visibility scope was hashed,
  and rollback/close protections applied. No identity or credential is
  included here.

### Metadata run and audit

Private alias `DB2-METADATA-CORRECTIVE` completed as `COMPLETE` / `SUCCESS`
with `COMPLETE` discovery and 20/20 coverage. Fourteen stages passed and six
were correctly `SKIPPED_BY_MODE`; warning and error counts were zero.

All 273 checksum entries verified with zero missing or mismatched files. The
corrected `security_predicates` query executed successfully and recorded
`ABSENT` with zero visible rows and zero query errors. Column profile, sample
index and low-cardinality artifacts contained zero data rows. No user-data scan
or external query occurred.

### Metadata+logic run and audit

Private alias `DB2-LOGIC-CORRECTIVE` completed as `COMPLETE` / `SUCCESS` with
20/20 coverage. Seventeen stages passed and the three data/profile stages were
correctly skipped; warnings and errors were zero. All 1,105 checksum entries
verified.

Static evidence contained 827 definition rows and 2,495 dependency rows,
including 260 unresolved, 12 ambiguous and 24 caller-dependent references
retained truthfully. It documented 114 external references with every
`queried_external_system` value false. SQL Agent evidence contained three
catalogue rows and four sanitized static references; no raw command field
persisted and no job, step, procedure or function was invoked. The RLS
catalogue again recorded `ABSENT` without error, all user-data artifacts were
empty, and the mode prohibited scans.

### Independent privacy and DB1-preservation audit

The private DB2 metadata and logic containers contained 274 and 1,106 files.
Their generated masking-safety audits both reported `PASS`, with every check
true and zero violations. They recorded 2,089 classified columns, 275 sensitive
columns and zero sensitive values inspected because profiling/sampling was not
enabled. Runtime evidence remains ignored and private.

After all DB2 activity, both corrective DB1 container file counts and aggregate
content fingerprints were exactly unchanged. No DB1 connection, shared run
path, stale metadata reuse or cross-database SQL join occurred. This was a
summary-level structural review only, not an actual comparison/export smoke.

No enabled RLS policy was visible on DB2, so enabled-policy denial was not
exercised live; the permanent synthetic regressions remain its evidence.
External/unresolved/ambiguous references were documented statically but never
traversed. Safe-profile, native extrema, sampling, relationship validation,
export, full-readonly and Prompt 16 comparison/regeneration remained outside
scope.

### Corrective acceptance V07-V10

| ID | Evidence | Status |
|---|---|---|
| V07 | Step 9 independently authorized the exact second configured target under the established least-privilege/window/limits/private-evidence contract; identity matched DB2. | PASS |
| V08 | DB2 dry-run, metadata and metadata+logic completed in order with 20/20 coverage, 273 and 1,105 verified checksums, zero warnings/errors and corrected RLS `ABSENT` evidence. | PASS |
| V09 | Manifests, lifecycle, checksums, availability, static dependency/external/SQL Agent evidence and both privacy audits passed with zero user-data scan, external query or discovered-code invocation. | PASS |
| V10 | Both corrective DB1 containers remained byte-for-byte aggregate-fingerprint equivalent; no DB1 connection or cross-target contamination occurred. | PASS |

Step 9 / Prompt 15 corrective gate: **PASS WITH DISCLOSED UNEXERCISED
BRANCHES**. Exactly three DB2 connection lifecycles occurred: fixed
identity/capability, metadata, and metadata+logic. No DB1 connection, database
mutation, user-data scan, external-system query, export, publication, Git
staging, commit or push occurred.

## Prompt 16 corrective execution - Step 10 offline publication smoke

Date: 2026-12-15. Step 10 was authorized after the corrective DB1 and DB2
gates passed. The operation was bounded to approved private local evidence,
used sanitized aliases in this report, and hard-blocked both `pyodbc.connect`
and socket connection boundaries. No MSSQL or external-network connection was
attempted. Runtime derivatives remained ignored and local; no publication,
Git staging, commit or push was authorized or performed.

### Synthetic adversarial pre-gate

The Prompt 16-focused offline suite passed: 60 tests and 69 subtests across
Git-export policy, independent evidence safety, report regeneration,
two/three-run comparison and Web comparison behavior. This exercised all four
`exclude`/`masked_only` by `mask_unknown_text`/`aggregate_only` policy
combinations with synthetic canaries, raw-policy rejection, independent
tampered-derivative rejection, three-run added/removed/changed/reverted and
uncertain interval semantics, status filters, pagination, static HTML and
machine-readable CSV/JSON output.

### Approved real-evidence preflight

DB1 and DB2 each had two completed chronological `metadata` runs and two
completed chronological `metadata+logic` runs. That was sufficient for real
same-database two-run comparison after publication acceptance, but not for a
real three-run comparison within any compatible database/mode series. Six
selected source containers were fingerprinted before the smoke. The corrected
logic containers independently passed their canonical evidence-safety audits.

### Section A fail-closed result

The first mandatory real operation was the default local export
(`sample_policy=exclude`, `profile_value_policy=mask_unknown_text`). It failed
closed while staging DB1 and before any target was published. The canonical
`13_Data_Profiling/COLUMN_PROFILE.csv` is a truthful skipped-by-mode
placeholder with headers `status,explanation`; neither header belongs to the
43-field positive publication contract for that artifact. `project_csv`
therefore reported no recognized columns, and `create_git_export` rejected the
contracted representation instead of copying unknown fields.

A read-only check confirmed the corrected DB2 logic run has the same exact
placeholder schema and zero recognized contracted fields, so the issue is
deterministic and cross-target rather than data-specific. The pre/post source
tree SHA-256 values remained equal (`DB1`:
`46f4b8a4b868aa94e848aa41eccec5b59457b147e6e8ba2301139c38defef1e7`;
`DB2`: `c5852559210a95d2e632de9002ab9a2e8e521c809ef447bad21c9865c9979f21`).
There were zero Prompt 16 published files, zero partial/publishing targets and
no source mutation.

Because the default approved real export failed, real `aggregate_only` export
was not attempted, and the mandatory sequence stopped before sections B-D.
Synthetic `masked_only` coverage is not substituted for real authorization or
real evidence. Offline regeneration and real comparison were not run after the
section A failure. The real three-run gate would additionally remain blocked:
each compatible DB/mode history contains only two completed runs; the passing
synthetic three-run matrix is not real-evidence proof.

### Corrective acceptance V11-V17

| ID | Evidence | Status |
|---|---|---|
| V11 | Approved DB1/DB2 export preflight passed, but the first real default export rejected the mode-placeholder schema before publication. | **FAIL / BLOCKED** |
| V12 | Synthetic four-policy matrix, canaries, raw-policy rejection and independent tamper rejection all passed. | PASS (synthetic only) |
| V13 | Real offline regeneration was not started because mandatory section A failed. | NOT RUN |
| V14 | Real compatible two-run comparison/export was not started because mandatory section A failed. | NOT RUN |
| V15 | No compatible real three-run series exists (two completed runs per DB/mode); synthetic interval/status coverage passed but is not substituted. | BLOCKED |
| V16 | Synthetic mixed-mode/partial/filter/export coverage passed; real mixed-mode smoke was not started after the section A stop. | PARTIAL / BLOCKED |
| V17 | Zero database/network connections, equal source hashes, zero published/partial files and no runtime-evidence Git operation. | PASS |

Step 10 / Prompt 16 gate: **BLOCKED FAIL-CLOSED AT SECTION A**. Preserve the
exact candidate and source evidence. A bounded code correction must teach the
publication boundary to handle the exact documented skipped-by-mode
placeholder conservatively (for example, omit it with an explicit truthful
reason or emit an independently verifiable contracted representation), with a
real-fixture regression. Then rerun Prompt 16 from section A. Do not start the
next step on this candidate.

### Authorized bounded correction and final Prompt 16 restart - supersedes the Section A stop above

The owner authorized a bounded export-boundary correction, regression tests
and a restart of Step 10. Two real-evidence defects were corrected without
weakening the positive publication contract:

1. Only the exact header-only `status,explanation` placeholder emitted for a
   skipped profile/sample stage is omitted, with the explicit policy reason
   `EMPTY_MODE_PLACEHOLDER_OMITTED_BY_CONTRACT`. A nonempty lookalike still
   fails closed as an invalid contracted CSV.
2. Windows publication promotion no longer creates the final directory below
   `tempfile.mkdtemp`. That directory retained a restrictive ACL after rename
   and became unreadable to the next process. The audited tree is now copied
   into a unique validated sibling partial directory created normally beneath
   the destination parent, then atomically renamed. Containment, collision
   refusal and partial cleanup remain enforced.

The real-shape regression exercised both profile policies, verified all four
placeholder omissions and source immutability, rejected a nonempty placeholder
and independently audited the derivative. A subprocess regression then proved
the final manifest and publication tree remained readable and auditable after
the creating interpreter exited. Focused export/safety/containment coverage
passed 33 tests and 13 subtests. The exact final candidate passed the complete
offline suite: **277 passed, 2 skipped and 359 subtests passed**.

#### Final Section A - approved DB1/DB2 local exports

Four isolated real derivatives passed: DB1 and DB2 under the default
`exclude + mask_unknown_text` policy and DB1 and DB2 under
`exclude + aggregate_only`. Each derivative contained 14 files, recorded four
truthful placeholder omissions, passed all 12 independent audit checks with
zero violations, excluded raw sample payloads and retained the mandatory human
review marker. Source-tree hashes were equal before and after each operation.

A separate process then reopened all four destinations after the creator had
exited. All 56 files remained readable, every checksum/policy audit passed and
no partial directory remained. These are local ignored publication derivatives
only; they were not uploaded, staged or committed and are not approved for
sharing without human review. Synthetic `masked_only` coverage remains the
authorized evidence for that policy; it was not applied to the real runs.

#### Final Section B - offline regeneration

Three new versioned regenerations passed on the exact final candidate: DB1
twice and DB2 once. Each contained four files and three verified checksum
entries. The manifests recorded `database_connection_attempted=false` and
`canonical_source_mutated=false`; source inventories contained 990 DB1 files
and 1,106 DB2 files. The second DB1 regeneration did not alter the first. Both
canonical source hashes remained unchanged, and the reports truthfully carried
the canonical discovery-coverage narrative without claiming refreshed or
filled-in database evidence.

#### Final Section C - real two-run and mixed-mode comparison

Compatible same-database `metadata+logic` history comparisons passed with 46
categories each. DB1 produced 11,886 rows: 4 `CHANGED`, 1 `REMOVED`, 3,879
`UNCHANGED` and 8,002 `NOT_COMPARABLE`; 1,135 rows carried numeric evidence and
822 definition records were compared. DB2 produced 15,494 rows: 4 `CHANGED`,
1 `REMOVED`, 7,285 `UNCHANGED` and 8,204 `NOT_COMPARABLE`; 2,866 rows carried
numeric evidence and 827 definition records were compared. Definitions were
unchanged in both histories, so zero empty or fabricated definition-diff blocks
were emitted; the permanent synthetic changed-definition regression verifies
actual unified-diff behavior.

The DB1 metadata-versus-metadata+logic comparison produced 11,884 rows, one
explicit mode warning and zero false `ADDED`/`REMOVED` events in programmable
categories. Every in-memory comparison created no output until explicit
export. Static HTML contained no scripts, and JSON/CSV category and row totals
matched exactly. Status filtering and pagination reconciled to full filtered
totals. All six selected real source containers retained their hashes.

#### Final Section D - three-run availability

The dedicated synthetic three-run tests passed all six selected timeline,
numeric delta, definition diff, added/removed/changed/reverted, uncertain
interval, filter, pagination and static export cases; they are also included in
the final full-suite result above. Real inventory remains two completed
`metadata` and two completed `metadata+logic` runs for each of DB1 and DB2.
No database/mode series therefore has the three chronologically meaningful
approved runs required by Prompt 16. Synthetic evidence is not substituted for
that real gate.

#### Final corrective acceptance V11-V17

| ID | Evidence | Status |
|---|---|---|
| V11 | Four durable approved real DB1/DB2 derivatives passed exact policy markers, checksums, full independent audit, separate-process persistence and source-integrity verification. | PASS |
| V12 | All four synthetic policy combinations, canaries, raw-policy rejection, nonempty-placeholder rejection and independent tamper rejection passed. | PASS |
| V13 | Three versioned offline regenerations passed with independent checksums, no overwrite, truthful canonical limitations and unchanged sources. | PASS |
| V14 | Real compatible DB1/DB2 two-run comparisons passed identity/mode/availability/totals/status/delta/definition and explicit HTML/CSV/JSON export checks. | PASS |
| V15 | Synthetic three-run interval/filter/export matrix passed, but every compatible real DB/mode series has only two completed runs. | **BLOCKED - REAL EVIDENCE UNAVAILABLE** |
| V16 | Real mixed-mode comparison emitted its warning, produced zero false added/removed events and exported parseable matching HTML/CSV/JSON evidence. | PASS |
| V17 | All final operations recorded zero SQL/network connection attempts, equal pre/post source hashes, no source overwrite and no publication/Git operation. | PASS |

Final Step 10 / Prompt 16 gate: **BLOCKED ONLY ON V15 REAL THREE-RUN
AVAILABILITY**. Sections A-C and all mandatory synthetic adversarial cases pass
on the exact final candidate. No MSSQL connection, external query, upload,
staging, commit or push occurred. Do not start the next step unless the owner
accepts this evidence-availability block under the master contract or later
authorizes creation of a third compatible real run through the separate live
database workflow.

### Owner acceptance of the V15 evidence-availability limitation

Date: 2026-12-15. The owner explicitly accepted the disclosed V15 residual
limitation and authorized the documentation needed to disposition it. This is
acceptance of the current evidence gap and its operational consequences; it is
not authorization to connect to DB1 or DB2, create another discovery run,
publish evidence, stage files, commit, push, merge, tag or release.

The accepted facts are:

- DB1 has two completed `metadata` runs and two completed
  `metadata+logic` runs.
- DB2 has two completed `metadata` runs and two completed
  `metadata+logic` runs.
- No database/mode series therefore contains three chronologically meaningful,
  compatible approved real runs.
- The mandatory synthetic three-run matrix passed timeline, interval, status
  filter, pagination, numeric-delta, definition-diff and static export checks,
  but synthetic evidence is not represented as real V15 validation.
- Sections A-C and V11-V14/V16-V17 remain passed on the exact final code
  candidate, with zero SQL/network connections and unchanged source evidence.

The master contract cannot truthfully convert this acceptance into a V15
`PASS`: `ACCEPTANCE_MATRIX.md` defines V15 as a real three-run comparison;
Prompt 16 requires the real smoke to remain `BLOCKED` until approved evidence
exists; and the final freeze checklist states that any mandatory blocked gate
prevents freeze. Accordingly, the authoritative disposition is:

| Item | Owner disposition | Contract status |
|---|---|---|
| V15 residual risk and current evidence unavailability | **ACCEPTED AND ACKNOWLEDGED** | **BLOCKED - REAL EVIDENCE UNAVAILABLE** |
| Prompt 16 Sections A-C plus mandatory synthetic cases | Accepted | PASS |
| Prompt 16 overall mandatory gate | Accepted as a truthful limitation, not waived | **BLOCKED ON V15** |
| v3.1.2 freeze readiness | Owner understands the consequence | **NOT READY TO FREEZE** |

The minimum evidence needed to close V15 is one separately authorized third
compatible run in an existing same-database/same-mode history, using the same
least-privilege identity, visibility scope, bounded configuration and private
evidence controls, followed by the offline A-B/B-C/A-C comparison and all
interval/status/export/source-integrity checks. That future live run requires
its own explicit target, mode, safe-window and evidence-handling authorization;
none is inferred here.

V15 owner-acceptance disposition: **RESIDUAL LIMITATION ACCEPTED; MANDATORY
GATE REMAINS BLOCKED**. This documentation-only update does not invalidate the
final 277-passed/2-skipped/359-subtest offline result or the completed Prompt 16
Sections A-C evidence. STOP; do not claim V15 satisfied or begin Prompt 17 as a
freeze-ready audit.

### V15 real-evidence closure - supersedes the accepted availability block above

Date: 2026-12-16. The owner authorized the exact bounded V15-enabling
sequence previously documented: DB1 only; dry-run, one fixed
identity/capability lifecycle, `metadata`, then `metadata+logic`; the configured
least-privilege identity and safe window; unchanged limits/timeouts; no
`safe-profile`, `full-readonly`, samples, user-data scans, external queries,
DB2 activity, publication or Git write; private/local evidence followed by an
offline real three-run comparison.

#### Candidate and zero-connection preflight

The uncommitted candidate was pinned without a Git mutation. HEAD remained
`7e9c7c402a532f2558eee65a890d0ba7a42e1b5c`; the 102 production/test files had
aggregate SHA-256
`1ab30683bfb5c01c26fbabc678858b4719ede8cc5bdf45bae1c043caa17f1d4d`.
The broader tracked tree excluding this live report contained 247 files and
fingerprinted as
`5349a957a057ef3974f2873ee81c72cb9d2b8a011fd9b31206544f3697e56d49`.
Exactly two configured targets existed and only the first was selected
internally as `DB1`. The existing two DB1 runs in each authorized mode were
fingerprinted before live activity.

All 37 registered SQL statements passed static read-only validation. Both
`metadata` and `metadata+logic` resolved with
`permits_data_scans=false`, no samples, no exact counts and no relationship
validation. Query timeout remained 60 seconds, sample limit 50, profile
threshold 1,000,000 and exact-count threshold 100,000. No connection occurred
in this preflight.

#### Fixed identity/capability lifecycle

One connection lifecycle ran only `connection_identity`,
`server_capabilities` and `database_capabilities`; each returned one row. The
current database matched DB1 exactly. Server and login output were sanitized,
and the resulting visibility scope fingerprint was
`972e25c8b6cddf1d0fb785a9547b56ef6bd0a0e9133bd34085da4a8d3203d063`.
Rollback/close protections applied; no mutation or external query was
attempted.

#### Third DB1 metadata run

Private alias `DB1-METADATA-V15-C` completed as `COMPLETE` / `SUCCESS` with
`COMPLETE` discovery and 20/20 coverage. Fourteen stages passed and six were
correctly `SKIPPED_BY_MODE`; warnings and errors were zero. All 162 checksum
entries across 163 files verified. Corrected RLS evidence recorded `ABSENT`
with zero visible rows. Profile, low-cardinality, sample-index and masking
artifacts contained zero rows, and no sample payload existed.

The independent evidence audit passed all 12 checks with zero violations. It
classified 806 columns, including 145 sensitive columns, and inspected zero
sensitive values because the mode performed no profiling or sampling. The run
tree fingerprint was
`0c9502c181cfe5c2d6a842017d8233ce5ead82d73bf0aba425eb56b345585ed2`.

#### Third DB1 metadata+logic run

Private alias `DB1-LOGIC-V15-C` completed as `COMPLETE` / `SUCCESS` with 20/20
coverage. Seventeen stages passed and three data/profile stages were correctly
skipped; warnings and errors were zero. All 989 checksum entries across 990
files verified. RLS again recorded `ABSENT` with zero visible rows.

The run contained 822 sanitized definition rows and 2,545 static dependency
rows. It recorded 114 static external references with every external query
flag false. SQL Agent evidence contained three job rows and four static
reference rows; no raw command field persisted and no job, step, procedure or
function was invoked. User-data artifacts contained zero rows and no sample
payload existed. The 12-check privacy audit passed with zero violations, 806
classified columns, 145 sensitive columns and zero sensitive values inspected.
The run tree fingerprint was
`d67e2964650b33891892f55011bb0637351e95f82d5c83f435fd71241e9b9462`.

Exactly three DB1 live connection lifecycles occurred in the complete enabling
sequence: fixed identity/capability, metadata and metadata+logic. No DB2
connection, database mutation, user-data scan, external-system query or
discovered-code execution occurred.

#### Real three-run V15 smoke

After every live connection had closed, `pyodbc.connect` and socket connection
boundaries were hard-blocked. The three chronological DB1 `metadata+logic`
runs loaded as the same database, mode, tool version and visibility scope. All
three source hashes were recorded before comparison.

The in-memory comparison created no output. It produced 46 categories and
11,886 rows, with complete A-B, B-C and A-C interval and pair-availability
evidence on every row. Primary statuses were 3,879 `UNCHANGED`, 8,002
`NOT_COMPARABLE`, four `CHANGED_A_TO_B` and one `REMOVED_IN_B`. Across all
intervals there were 11,641 `UNCHANGED`, 24,005 `NOT_COMPARABLE`, eight
`CHANGED`, two `REMOVED` and two `NOT_AVAILABLE` occurrences. Timeline events
contained four `CHANGED_A_TO_B` and one `REMOVED_IN_B`.

All required filters and pagination totals reconciled: `ADDED` 0, `REMOVED` 1,
`CHANGED_ONLY` 4, `UNCHANGED` 3,883, `NOT_COMPARABLE` 8,002 and
`NOT_AVAILABLE` 2. A zero-row `ADDED` result is truthful; the permanent
synthetic matrix supplies the required added/re-added/reverted branch evidence
without fabricating a live event. Numeric evidence appeared on 1,135 rows with
A/B/C and B-A/C-B/C-A deltas. All 822 definition records carried three-run
sources; no definitions changed, so zero empty or fabricated diff blocks were
emitted.

Explicit JSON, CSV and static HTML exports passed. JSON summary/category totals
matched in-memory evidence, CSV contained all 11,886 rows, HTML contained A-B,
B-C and A-C interval labels using U+2192 and no scripts, and there were no
comparison warnings. All three source hashes were unchanged afterward and no
connection boundary fired. The dedicated synthetic three-run timeline,
uncertainty, filter, pagination, definition-diff and export set then passed
6/6 tests. The production/test fingerprint remained exactly unchanged, and
DB1 now contains three completed compatible runs in both `metadata` and
`metadata+logic` mode.

#### Authoritative V11-V17 disposition

| ID | Final evidence | Status |
|---|---|---|
| V11 | Four durable real DB1/DB2 exports passed policy, checksum, independent audit and cross-process persistence checks. | PASS |
| V12 | Synthetic four-policy, canary, nonempty-placeholder and tamper rejection matrix passed. | PASS |
| V13 | Versioned DB1/DB2 offline regenerations passed checksums, no-overwrite and source-integrity checks. | PASS |
| V14 | Real compatible DB1/DB2 two-run comparisons and explicit exports passed. | PASS |
| V15 | Three chronological compatible real DB1 runs passed A-B/B-C/A-C evidence, filters, pagination, deltas, definitions, static HTML/CSV/JSON and source-integrity checks; dedicated synthetic edge cases passed 6/6. | **PASS** |
| V16 | Real mixed-mode comparison produced its warning, zero false added/removed events and parseable matching exports. | PASS |
| V17 | Final smoke operations had zero comparison-time connections, unchanged source hashes and no publication or committed runtime evidence. | PASS |

V15 evidence-availability block: **CLOSED**. Final Step 10 / Prompt 16 gate:
**PASS**. The earlier blocked and owner-accepted limitation entries remain as
historical sequence evidence and are superseded by this real validation. No
runtime evidence was uploaded, staged or committed. No Git write was performed,
and the unrelated `.vscode/` directory remains untouched. STOP; Prompt 17 has
not been started and still requires separate authorization.

## Step 11 - final-candidate DB2 revalidation under Prompt 15

Date: 2026-12-16. The owner explicitly started Step 11 and authorized DB2
revalidation under the established Prompt 15 contract. Scope was the exact
second configured target only: zero-connection preflight, one fixed
identity/capability lifecycle, `metadata`, then `metadata+logic`; unchanged
limits/timeouts; no `safe-profile`, `full-readonly`, samples, user-data scans,
external queries, DB1 connection, publication or Git write. Steps 12 and 13
were not started during this gate.

### Candidate, scope and preflight

The 102 production/test files retained aggregate SHA-256
`1ab30683bfb5c01c26fbabc678858b4719ede8cc5bdf45bae1c043caa17f1d4d`.
Exactly two configured targets existed, and only the second was selected
internally as `DB2`. All 37 registered SQL statements passed static read-only
validation. Both authorized modes resolved with
`permits_data_scans=false`, no samples, no exact counts and no relationship
validation. Query timeout remained 60 seconds, sample limit 50, profile
threshold 1,000,000 and exact-count threshold 100,000.

Before DB2 activity, fingerprints were recorded for all six completed DB1
containers and the four existing compatible DB2 containers. No connection
occurred during preflight.

### Fixed DB2 identity/capability lifecycle

One connection lifecycle ran only `connection_identity`,
`server_capabilities` and `database_capabilities`; each returned one row. The
current database matched the exact second configured target. Server/login
output remained sanitized, and visibility scope fingerprint
`9949b86d096a31e7d7a7a21e69edc4280f73ac775749cb87e267e587a26de116`
was recorded. No DB1 connection, mutation or external query occurred.

### DB2 metadata revalidation

Private alias `DB2-METADATA-STEP11` completed `COMPLETE` / `SUCCESS` with
`COMPLETE` discovery and 20/20 coverage. Fourteen stages passed and six were
correctly `SKIPPED_BY_MODE`; warnings and errors were zero. All 273 checksum
entries across 274 files verified. Corrected RLS evidence recorded `ABSENT`
with zero visible rows. Profile, low-cardinality, sample-index and masking
artifacts contained zero rows, and no sample payload existed.

The independent audit passed all 12 checks with zero violations, 2,089
classified columns, 275 sensitive columns and zero sensitive values inspected.
The run tree fingerprint was
`cf4db167763ba5830de0057c8ed3511ae2833a26ed7305437ae66b260689dad5`.
All six DB1 source containers were equal before and after the run.

### DB2 metadata+logic revalidation

Private alias `DB2-LOGIC-STEP11` completed `COMPLETE` / `SUCCESS` with 20/20
coverage. Seventeen stages passed and three data/profile stages were correctly
skipped; warnings and errors were zero. All 1,105 checksum entries across 1,106
files verified. RLS again recorded `ABSENT` with zero visible rows.

Static evidence contained 827 sanitized definition rows, 2,495 dependency
rows and 114 external-reference rows, with zero external queries. SQL Agent
evidence contained three job rows and four static reference rows; no raw
command field persisted and no job, step, procedure or function was invoked.
User-data artifacts contained zero rows and no sample payload existed.

The independent audit again passed all 12 checks with zero violations, 2,089
classified columns, 275 sensitive columns and zero sensitive values inspected.
The run tree fingerprint was
`f679e9a8b918dcdcc181a38bb17debf0a988df76db5a8bbf21f5ac01afb93e98`.
All six DB1 source containers were equal before and after this run.

### Step 11 Prompt 15 acceptance

| ID | Final Step 11 evidence | Status |
|---|---|---|
| V07 | The owner separately authorized DB2; the exact second configured identity matched through the fixed capability lifecycle. | PASS |
| V08 | Ordered DB2 dry-run/identity, metadata and metadata+logic completed with 20/20 coverage, zero warnings/errors and 273/1,105 verified checksums. | PASS |
| V09 | Both independent privacy audits passed; modes prohibited scans; RLS, external references and Agent evidence were truthful and non-executing. | PASS |
| V10 | All six DB1 containers remained byte-for-byte fingerprint equivalent; no DB1 connection or cross-target contamination occurred. | PASS |

Step 11 / Prompt 15 revalidation gate: **PASS**. Exactly three DB2 connection
lifecycles occurred: fixed identity/capability, metadata and metadata+logic.
The production/test fingerprint remained unchanged. DB1 and DB2 now each have
three completed compatible runs in both `metadata` and `metadata+logic` mode.
No runtime evidence was uploaded, staged or committed; no Git write occurred,
and `.vscode/` remained untouched. **STOP before Step 12.**

## Step 12 - Prompt 00-15 acceptance reconciliation

Date: 2026-12-16. The owner explicitly started Step 12 after the Step 11 DB2
revalidation. This is a reconciliation and audit checkpoint only. It did not
authorize or perform a database connection, runtime-evidence mutation, Git
stage/commit/push, publication, merge, tag, release or deployment. Prompt 16
and Prompt 17 criteria are outside this reconciliation. Step 13 has not been
started.

### Reconciled candidate and fresh checks

- Branch and HEAD are `v3.1.1-hardening` at
  `7e9c7c402a532f2558eee65a890d0ba7a42e1b5c`, exactly zero commits ahead of or
  behind `origin/v3.1.1-hardening`.
- The current candidate is not representable by that SHA. In addition to this
  report, `src/mssql_database_documenter/git_export.py` has 30 added and four
  removed lines and `tests/test_git_export_policy.py` has 98 added lines.
  `.vscode/` remains unrelated, untracked and untouched.
- The exact current production/test candidate previously passed the complete
  offline suite at **277 passed, 2 skipped and 359 subtests passed**. The
  focused export/security/containment gate passed 33 tests and 13 subtests.
  The documented fixed-argv self-test returned the same complete-suite result
  with `connection_attempted=false` and
  `output_or_export_created=false`. Compile, imports, help, lazy 22-route app
  construction and the sanitized dry-run also passed; dry-run classified all
  37 registered SQL statements safe without a connection or runtime-root
  creation.
- Both executable Prompt 11 traceability assertions were rerun directly and
  passed. The active pack again verified all 24 checksum entries with zero
  missing or mismatched files. `git diff --check` found no error (only the
  repository's informational LF-to-CRLF notices).
- Fresh local scans found no tracked `.env`, output/export runtime root,
  credential file, or SQL Server data/backup artifact; no `.mdf`, `.ndf`,
  `.ldf`, `.bak`, `.trn`, `.sqldump` or `.bacpac` exists anywhere in the
  working tree. No private-key marker, production pytest import,
  `shell=True`, `os.system`, Python `eval` or Python `exec` path was found.
  The ignored local `.env`, `output/` and `git_export/` remain private and
  untracked.
- The repository `.venv` is a stale Python 3.13 environment whose recorded
  WindowsApps base executable is no longer accessible; the global Python 3.11
  installation does not contain pytest. This was observed after the recorded
  complete-suite run and is an operator-environment limitation, not a product
  regression. No dependency installation or environment mutation was
  authorized or attempted in this reconciliation.

### Exact-SHA CI prerequisite finding

The connected GitHub API freshly reconfirmed both historical green runs:

| SHA | Run / job | Result |
|---|---|---|
| `0d146b04594262d22abd57ff4e50d802cd1233cf` | run `49404348146`, job `152062384005` | `Offline developer quality gate`; `Windows / Python 3.11 / offline`; all required steps completed successfully |
| `7e9c7c402a532f2558eee65a890d0ba7a42e1b5c` | run `49404770114`, job `152063870640` | documentation-head rerun; the same required steps completed successfully |

Neither SHA contains the current `git_export.py` fix or its permanent
regressions. There is therefore no commit SHA and no Windows/Python 3.11 run
for the exact current candidate. The Prompt 13 prerequisite is no longer
valid. Moreover, live third-run and DB2 revalidation work was performed after
the current export correction without first re-establishing exact-candidate
CI. No unauthorized Git write occurred, but the mandatory stale-CI stop rule
was not preserved. This makes T16 a current **FAIL**, not merely missing
evidence.

Prompts 14 and 15 expressly require Prompt 13 PASS on the same exact code
candidate. Their underlying sanitized DB1/DB2 evidence remains useful and the
current export-only change does not establish a database-read defect, but it
cannot be promoted to formal current-candidate acceptance while that
prerequisite is invalid. In addition, safe-profile was outside the live
authorizations and was not exercised; V04 and the safe-profile part of V08
therefore have no current mandatory live evidence.

### Acceptance B01-B06

| ID | Reconciled evidence | Status |
|---|---|---|
| B01 | HEAD, ancestry/baseline reconciliation, branch/upstream, dirty state and current inventory are recorded; the uncommitted candidate is explicitly distinguished from HEAD. | PASS |
| B02 | Active and historical packs, reports, implementation corpus and commit history were reviewed through the ordered prompt work; historical-log and environment limitations remain disclosed. | PASS |
| B03 | Active pack checksum verification is 24/24; all historical packs remain preserved. | PASS |
| B04 | Baseline and later offline commands/results, including explained harness/environment failures, are recorded without upgrading historical counts into current evidence. | PASS |
| B05 | Baseline work used no live settings/connection/runtime evidence; Step 12 likewise opened no DB connection or runtime operation. | PASS |
| B06 | A-01 through A-08 remain mapped to owning source, permanent reproducers and protected scope. | PASS |

### Acceptance S01-S10

| ID | Reconciled evidence | Status |
|---|---|---|
| S01 | Local-only direct/transitive dependency regression passes with resolved proof. | PASS |
| S02 | Other-database, linked-server and pass-through leaves are denied with sanitized reason paths. | PASS |
| S03 | Nested T-SQL UDF and synonym chains are recursively resolved or denied. | PASS |
| S04 | Opaque, inaccessible, ambiguous, caller-dependent and missing evidence fails closed. | PASS |
| S05 | Cycle and traversal-budget regressions fail closed without looping. | PASS |
| S06 | Same-database multipart and case-distinct identifiers require exact safe resolution. | PASS |
| S07 | External tables, computed dependencies, CLR and corrected RLS catalogue semantics are guarded. | PASS |
| S08 | RLS and other ineligible surfaces are denied before profile/count/sample/relationship driver calls in all modes. | PASS |
| S09 | Sampler/profile coverage and reason paths truthfully record guarded skips. | PASS |
| S10 | Safe tables, metadata no-scan behavior, validated SQL and hard limits remain covered by the current full suite. | PASS |

### Acceptance P01-P15

| ID | Reconciled evidence | Status |
|---|---|---|
| P01 | Actual report-derivative canaries and all data-bearing representations are covered by the positive publication inventory. | PASS |
| P02 | Default publication policy masks unknown/sensitive text and redacts binary payloads. | PASS |
| P03 | Aggregate-only removes extrema/distribution payloads while retaining allowed aggregate metrics. | PASS |
| P04 | Exclude omits samples and payload copies while retaining control evidence. | PASS |
| P05 | Unsupported/legacy schemas are rejected or truthfully omitted; the exact empty-mode placeholder now has an explicit omission contract. | PASS |
| P06 | Independent verification rejects tampering, unexpected paths and unsupported derivative representations. | PASS |
| P07 | Policy counters, inventories, omissions and checksums reconcile. | PASS |
| P08 | Source hashes remain unchanged; failed staging is unpublished; containment, atomic promotion and durable cross-process readability pass. | PASS |
| P09 | Local reports/comparisons are distinct from public handoff and every derivative retains mandatory human review. | PASS |
| P10 | Masked-only transforms every nonempty cell, including locally non-sensitive and unknown cells. | PASS |
| P11 | Credential/binary cells, zero, false, null and Unicode edge cases have the required distinct handling. | PASS |
| P12 | Duplicate headers, malformed row widths and invalid/missing classification evidence fail closed. | PASS |
| P13 | Independent verification rejects raw/local-mask sample values and derivative copies. | PASS |
| P14 | Four synthetic policy combinations and already-masked provenance pass; raw publication policy remains unavailable. | PASS |
| P15 | Final catalogue reconciliation detects earlier unknown sensitive profiles; no unresolved persistence invariant remains. | PASS |

### Acceptance C01-C09

| ID | Reconciled evidence | Status |
|---|---|---|
| C01 | Versioned category availability, reason and provenance are persisted. | PASS |
| C02 | Complete queried-empty evidence is distinguished from placeholders, missing and inaccessible evidence. | PASS |
| C03 | Partial/failed/cancelled and legacy evidence remains conservative. | PASS |
| C04 | Visibility/mode mismatches suppress false additions, removals and field claims. | PASS |
| C05 | Three-run pair/timeline uncertainty and numeric/definition suppression pass synthetic and real evidence checks. | PASS |
| C06 | Genuine complete compatible changes, interval events and deltas remain represented. | PASS |
| C07 | Definition/metric and local-versus-export compatibility behavior remains correct. | PASS |
| C08 | Filters, pagination, summaries and script-free HTML/CSV/JSON preserve availability and matching totals. | PASS |
| C09 | Comparison remains offline/in-memory until explicit export and all selected source hashes remain unchanged. | PASS |

### Acceptance D01-D06

| ID | Reconciled evidence | Status |
|---|---|---|
| D01 | Native SQL ordering occurs before bounded serialization. | PASS |
| D02 | Exact integer/decimal/date/time and null semantics pass permanent fixtures. | PASS |
| D03 | Text, bit, unsupported/specialized and alias types have truthful status and serialization policy. | PASS |
| D04 | Extrema status remains independent of other profile metrics. | PASS |
| D05 | Legacy lexical extrema are marked not comparable with native-v1 evidence. | PASS |
| D06 | Mode bounds, native distribution limits, masking and publication privacy remain enforced. | PASS |

### Acceptance L01-L05

| ID | Reconciled evidence | Status |
|---|---|---|
| L01 | Single/multi configured selections preserve exact canonical identity. | PASS |
| L02 | Unknown, empty and ambiguous CLI targets are rejected before output or connection. | PASS |
| L03 | Web selection and connection actions use the same allowlist boundary. | PASS |
| L04 | No server database enumeration exists; dry-run and other offline commands remain available. | PASS |
| L05 | Operator/runtime documentation separates configured allowlisting from explicit live authorization. | PASS |

### Acceptance R01-R08

| ID | Reconciled evidence | Status |
|---|---|---|
| R01 | Run kind and exact unique expected-stage plan are persisted for every mode. | PASS |
| R02 | Staged operation success remains distinct from full discovery completion. | PASS |
| R03 | Direct inventory retains its independent two-stage completion contract. | PASS |
| R04 | Missing, duplicate and invalid-mode skips cannot produce completed full runs. | PASS |
| R05 | Warnings, failure, cancellation and early setup retain truthful status/coverage. | PASS |
| R06 | CLI, Web, registry, loaders and partial-manifest indexing share lifecycle semantics. | PASS |
| R07 | Manifest/checksum finalization, lazy roots, collision refusal and containment pass. | PASS |
| R08 | Publication and comparison reject or conservatively qualify partial/failed evidence. | PASS |

### Acceptance X01-X06

| ID | Reconciled evidence | Status |
|---|---|---|
| X01 | A connection is cleanup-protected immediately after acquisition, before timeout setup. | PASS |
| X02 | Rollback and exactly one close attempt remain independent even when rollback fails. | PASS |
| X03 | Acquisition failure performs no invalid cleanup; cancellation/interrupt paths remain covered. | PASS |
| X04 | Primary exceptions win and secondary cleanup detail is sanitized. | PASS |
| X05 | Cleanup-only failures become truthful partial caller lifecycle evidence. | PASS |
| X06 | Read-only intent, autocommit-off, timeout, allowlist and one-connection/no-commit contract passes. | PASS |

### Acceptance T01-T16

| ID | Reconciled evidence | Status |
|---|---|---|
| T01 | All eight findings have red-to-green evidence or a documented protected-tree baseline nonreproduction. | PASS |
| T02 | Required negative and integration-style synthetic cases are present and pass in the complete suite. | PASS |
| T03 | The executable traceability index maps every Prompt 11 ID to an existing test and source; its assertion passed. | PASS |
| T04 | Prompt 11 test sources contain no skip/xfail directive; existing tests were not weakened. | PASS |
| T05 | All protected regression families pass in the current 277-test offline result. | PASS |
| T06 | Exact current production/test candidate complete offline suite: 277 passed, 2 justified platform skips, 359 subtests. | PASS |
| T07 | Fixed-argv self-test passed the same scope with live tests excluded, no DB connection and no runtime roots. | PASS |
| T08 | Compile/import/help and lazy app construction passed without runtime evidence creation. | PASS |
| T09 | Sanitized dry-run classified all 37 registered SQL statements safe and made no connection. | PASS |
| T10 | Junction/reparse containment passes; two symlink cases retain their documented Windows privilege skips. | PASS |
| T11 | Guard review and static scan found no production pytest coupling or arbitrary shell/Python/SQL execution surface. | PASS |
| T12 | Clean-root/fail-fast evidence records zero network/ODBC attempts for offline gates and no generated runtime roots. | PASS |
| T13 | HEAD and prior checkpoints are known, but the current production/test changes have no exact candidate commit SHA or currently authorized checkpoint. | **BLOCKED - CURRENT CANDIDATE UNCOMMITTED** |
| T14 | Green Windows/Python 3.11 runs exist only for older SHAs; none contains the current export fix/tests. | **BLOCKED - NO EXACT-CANDIDATE CI** |
| T15 | Workflow structure and historical job steps are verified, but required current-candidate job/log evidence cannot exist before T13/T14. | **BLOCKED - NO CURRENT RUN** |
| T16 | No unauthorized Git write occurred, but stale CI did not block later live third-run/DB2 revalidation activity after the export correction. | **FAIL - MANDATORY SEQUENCE VIOLATED** |

### Acceptance G01-G06

| ID | Reconciled evidence | Status |
|---|---|---|
| G01 | Every enumerated execution path remains behind the read-only validator/cursor; no mutation, discovered-code execution or external traversal path was found. | PASS |
| G02 | Loopback host, origin/CSRF, action/database allowlists, job control, redaction, headers and no-debug behavior remain covered. | PASS |
| G03 | Output, browser, publication, regeneration and comparison containment and safe lifecycle tests pass. | PASS |
| G04 | Changed files, local credential-value patterns and staged publication evidence passed privacy/secret review without printing sensitive values. | PASS |
| G05 | No tracked runtime root, `.env`, credential or SQL Server database/backup file exists; historical private evidence was not mutated by Step 12. | PASS |
| G06 | Package/source version remains 0.3.2, README identifies v3.1.2 and not-ready status, and prompt authority/governance remains consistent. | PASS |

### Acceptance V01-V10

| ID | Reconciled evidence | Status |
|---|---|---|
| V01 | Bounded DB1 authorization and least-privilege/window/scope evidence exists, but Prompt 13 is not valid for the current candidate. | **BLOCKED - PREREQUISITE INVALID** |
| V02 | DB1 identity, dry-run and metadata evidence passed underneath, but it predates a valid same-candidate Prompt 13 gate. | **BLOCKED - PREREQUISITE INVALID** |
| V03 | DB1 metadata+logic/no-scan/static-logic evidence passed underneath, but not after a valid current Prompt 13 gate. | **BLOCKED - PREREQUISITE INVALID** |
| V04 | Safe-profile was not authorized or exercised, and Prompt 13 is invalid for the current candidate. | **BLOCKED - MANDATORY LIVE EVIDENCE ABSENT** |
| V05 | DB1 manifests/privacy/integrity audits passed underneath, but cannot be current-candidate acceptance without Prompt 13. | **BLOCKED - PREREQUISITE INVALID** |
| V06 | DB1 limitations are disclosed and no DB2/full mode occurred in its prompt, but formal current-candidate validity is absent. | **BLOCKED - PREREQUISITE INVALID** |
| V07 | Separate DB2 authorization and exact identity were verified in Step 11, but Prompt 15 requires Prompt 14 and Prompt 13 valid on the same candidate. | **BLOCKED - PREREQUISITE INVALID** |
| V08 | Ordered DB2 identity/metadata/logic passed; safe-profile was not exercised and the Prompt 13/14 prerequisite chain is invalid. | **BLOCKED - PREREQUISITE AND PROFILE EVIDENCE ABSENT** |
| V09 | DB2 privacy/read-only/coverage audits passed underneath, but cannot cure the invalid prerequisite chain. | **BLOCKED - PREREQUISITE INVALID** |
| V10 | DB1 hashes remained unchanged and no cross-target traversal occurred, but formal Prompt 15 validity still depends on Prompt 13/14. | **BLOCKED - PREREQUISITE INVALID** |

### Step 12 verdict and required repair order

| Status | Count |
|---|---:|
| PASS | 83 |
| BLOCKED | 13 |
| FAIL | 1 |
| **Total Prompt 00-15 IDs** | **97** |

All 97 Prompt 00-15 acceptance IDs are accounted for. The remediation is
**NOT READY FOR A FINAL DOCUMENTATION-ONLY CHECKPOINT OR FREEZE**. The minimum
contract repair is: obtain fresh bounded Git authorization; checkpoint only
the intended candidate (excluding `.env`, runtime evidence and `.vscode/`);
run and verify Windows/Python 3.11 CI on that exact SHA; then revalidate DB1
under Prompt 14 and DB2 under Prompt 15 in order with explicit live scope,
including safe-profile only if separately authorized. This ordered rerun is
what converts T16 from a sequence failure and clears V01-V10; documentation
alone cannot do so.

No such Git or database action is authorized by Step 12. **STOP before Step
13.**

## Step 12 corrective rerun after exact-SHA checkpoint

Date: 2026-12-17. The owner requested a fresh Step 12 reconciliation after
authorizing the corrective checkpoint and push. This rerun was offline only;
it opened no SQL Server connection and did not mutate local runtime evidence.

### Corrective checkpoint and current evidence

- The intended three-file remediation was committed as
  `c710aedd27fe56b768876de71da2a96061520dcb` with message
  `fix: harden v3.1.2 export publication boundary` and fast-forward pushed to
  `origin/v3.1.1-hardening`. The branch is zero ahead and zero behind.
- Protected `.env`, `output/`, `git_export/`, SQL Server data/backup files and
  unrelated `.vscode/` were not staged or uploaded. The only remaining
  nonignored working-tree item before this report update was `.vscode/`.
- Exact-SHA GitHub Actions run `49675004029`, job `153008943756`,
  `Windows / Python 3.11 / offline`, completed successfully. Checkout,
  Python setup, clean-root assertion, dependency installation,
  compile/import, the non-live regression suite, the final no-runtime-root
  assertion and all post steps passed. The job log reports
  **279 passed and 359 subtests passed** in 7.80 seconds.
- The repaired ignored project environment uses Python 3.11.9 and has no
  broken declared dependency. The fresh local exact-candidate gate passed at
  **277 passed, 2 skipped and 359 subtests passed** in 33.35 seconds. The two
  skips remain the documented Windows symlink-privilege cases.
- The active pack again verified 24/24 checksums. Diff hygiene passed. No
  tracked runtime root, `.env`, credential or `.mdf`, `.ndf`, `.ldf`, `.bak`,
  `.trn`, `.sqldump` or `.bacpac` file was found.

### Previously blocked/failed acceptance reconciliation

| ID | Corrective result | Status |
|---|---|---|
| T13 | Exact candidate SHA, bounded three-file checkpoint, commit message, branch and fast-forward push are recorded. | PASS |
| T14 | Windows/Python 3.11 run `49675004029` passed on exact SHA `c710aedd27fe56b768876de71da2a96061520dcb`. | PASS |
| T15 | Every required workflow step passed; the suite command excludes the `live` marker and both clean-root assertions passed. | PASS |
| T16 | The stale-CI condition was corrected before any new live operation: the current checkpoint is green, live gates remain stopped pending explicit authorization, and all Git writes were expressly authorized and bounded. The earlier sequence violation remains disclosed rather than erased. | PASS |
| V01-V06 | No DB1 connection or Prompt 14 rerun occurred after the restored Prompt 13 gate. Current target/reader/window/mode authorization, ordered evidence and separately authorized safe-profile evidence remain absent. | **BLOCKED - POST-CI DB1 RERUN REQUIRED** |
| V07-V10 | No DB2 connection or Prompt 15 rerun occurred after a current Prompt 14 PASS. The independent DB2 authorization and ordered post-CI evidence therefore remain absent. | **BLOCKED - DB1 THEN DB2 RERUN REQUIRED** |

The corrected Prompt 00-15 totals are now:

| Status | Count |
|---|---:|
| PASS | 87 |
| BLOCKED | 10 |
| FAIL | 0 |
| **Total Prompt 00-15 IDs** | **97** |

The exact-SHA checkpoint and CI blockers are solved, and no acceptance ID is
currently failed. Ten mandatory live IDs remain blocked. The next permissible
operation is Prompt 14 DB1 only, after the owner explicitly confirms the exact
configured DB1 target, approved least-privilege identity, execution window,
permitted modes/limits and private evidence handling. Safe-profile requires
separate explicit authorization. Prompt 15 DB2 must wait for Prompt 14 PASS
and its own independent authorization. **STOP before any live connection.**

## Prompt 14 post-CI DB1 corrective validation

Date: 2026-12-17. The owner explicitly authorized the exact configured DB1
target `Chikhali SchoolERP` and instructed continuation. The authorization was
applied to the existing approved least-privilege Windows identity, current
execution window, unchanged 60-second timeout and limits, and private local
evidence. Safe-profile was not separately authorized and was not run. DB2 was
not connected.

### Preflight and identity

- Production/test candidate and exact-SHA CI remained
  `c710aedd27fe56b768876de71da2a96061520dcb`; the branch was synchronized with
  upstream. The only working-tree changes were this documentation update and
  the pre-existing unrelated `.vscode/` directory.
- The repaired ignored environment used Python 3.11.9 with no broken
  dependency. More than 900 GiB was free. Offline dry-run had classified all
  37 registered statements safe and attempted no connection.
- Control fingerprints and file counts were captured for all 31 existing DB1
  and DB2 run containers before the live operation.
- The single authorized identity/capability lifecycle passed for DB1 only.
  Server/login values stayed sanitized/redacted; the database identity matched
  exactly and the visibility-scope fingerprint was
  `cea2a74823eb81477f432aa720ce7ef6fdb4c65d18e81c7ad15501fe7c754e94`.
  The database itself reported online and writable, so safety continued to
  rely on the approved least-privilege identity, read-only connection intent,
  transaction rollback and SQL validation boundaries.

### Metadata result

- New private run: `run_20261216_220051`.
- Lifecycle: `COMPLETED / SUCCESS / COMPLETE`, 20/20 accounted stages,
  14 PASS and six truthful mode skips, zero warnings and zero errors.
- Evidence: 163 files, 162 checksum entries, zero missing/mismatched entries;
  full-tree SHA-256
  `22acd06108ecd2888be913337560ff5ff4ac54caf118fbdc39e683b47081e28a`.
- Resolved policy recorded `permits_data_scans=false`, profiles false and
  samples false. Profile and sample artifacts contained zero data rows.
- The RLS/security-predicate catalogue was accessible and returned zero rows,
  recorded as `ABSENT` with the metadata-visibility limitation. No policy was
  synthesized or exercised.
- The independent masking-safety audit passed all 12 checks with zero
  violations, 806 classified columns, 145 sensitive columns and zero values
  inspected.

### Metadata+logic result

- New private run: `run_20261216_220204`.
- Lifecycle: `COMPLETED / SUCCESS / COMPLETE`, 20/20 accounted stages,
  17 PASS and three truthful mode skips, zero warnings and zero errors.
- Evidence: 990 files, 989 checksum entries, zero missing/mismatched entries;
  full-tree SHA-256
  `ece7de328ec826d744ebd9adad92b92ec122b26f1bd719094bc83cb201f2f1f5`.
- Resolved policy enabled static programmable and pipeline metadata but kept
  `permits_data_scans=false`, profiles false and samples false. It catalogued
  822 definition records, 2,545 dependency rows and 114 static external
  references; none was traversed or invoked.
- SQL Agent evidence contained three job rows, four pipeline edges and four
  reference rows. No non-placeholder command text persisted and no job, step,
  procedure or function was executed.
- Profile/sample artifacts again contained zero data rows. The independent
  audit passed all 12 checks with zero violations, 806 classified columns,
  145 sensitive columns and zero values inspected.

### Integrity and Prompt 14 acceptance

Post-run comparison found zero control-fingerprint or file-count change among
all 31 pre-existing DB1/DB2 containers. Exactly the two new DB1 containers
above were added. No runtime evidence was tracked, staged, uploaded or
published; no Git write occurred.

| ID | Post-CI DB1 evidence | Status |
|---|---|---|
| V01 | Exact DB1 authorization, target, existing approved identity/window, unchanged limits and private evidence handling were applied. | PASS |
| V02 | Offline dry-run, exact identity/capability gate and metadata completed with 20/20 coverage, verified checksums and zero warning/error. | PASS |
| V03 | Metadata+logic completed with 20/20 coverage, zero scans, static-only definitions/dependencies/external/Agent evidence and no invocation. | PASS |
| V04 | Safe-profile was not separately authorized and was not attempted. | **BLOCKED - SEPARATE SAFE-PROFILE AUTHORIZATION REQUIRED** |
| V05 | Both private runs passed independent 12-check privacy audits, checksum verification and full-tree integrity hashing. | PASS |
| V06 | Unexercised enabled-RLS, profiling/sampling/relationship branches and static external references are disclosed; DB2 and full-readonly were not attempted. | PASS |

Current Prompt 00-15 totals are **92 PASS, 5 BLOCKED and 0 FAIL**. Prompt 14
is blocked only on V04 under the strict mandatory acceptance reconciliation.
DB2 cannot begin until V04 is either exercised under separate explicit
safe-profile authorization or otherwise dispositioned through an explicitly
contract-supported owner decision. **STOP before safe-profile or DB2.**

### Authorized DB1 safe-profile continuation

The owner then separately authorized bounded safe-profile for the same exact
DB1 target, approved identity/window, unchanged configured limits and private
evidence handling. A fresh control fingerprint was captured for all 33
existing DB1/DB2 containers before the run.

Private run `run_20261216_221126` completed as
`COMPLETED_WITH_WARNINGS / SUCCESS_WITH_WARNINGS / COMPLETE`, with all 20/20
stages PASS, zero fatal errors and one contained object-level warning. Its
resolved policy recorded:

- sample limit 50 rows;
- profile and relationship thresholds 1,000,000 rows;
- low-cardinality limit 50;
- exact counts disabled; and
- full-readonly extended validation disabled.

The run contained 1,064 files and 1,063 checksum entries; every checksum
verified. Its full-tree SHA-256 was
`9c2aca8d71f9cfdf86f41a3e9d5cc31b65d74100304413da94ef03b90d4f4dc4`.

Coverage was bounded and truthful:

- 794 column profiles completed and one column was skipped for safety/type;
- extrema were available for 589 rows, 204 had no non-null values and two
  used the unsupported-type status;
- 63 objects were sampled, ten were empty and one was inaccessible, for 1,974
  returned masked rows in total;
- masking policy recorded 644 preserve, 159 pseudonymize and three redact
  actions;
- all 159 eligible relationship checks were data validated; and
- all 72 table-shape rows recorded exact count not requested/outside the
  applicable threshold.

The independent 12-check privacy audit passed with zero violations. It
reviewed 1,061 files, 806 classified columns, 162 sensitive columns and 11,589
values for correct masking without printing values in this report.

The single warning was a pre-existing SQL Server binding failure while running
one bounded sample against one view: SQL Server reported invalid column
`paymode` and could not use that view/function because of binding errors. The
error was recorded as object-level evidence unavailable; only that object was
skipped and the stage continued. No timeout, permission escalation, external
query, mutation, cleanup error or connection failure occurred. No fixture or
schema repair was attempted.

Post-run integrity comparison found zero change across all 33 pre-existing
DB1/DB2 control fingerprints and file counts. Exactly the one new DB1
safe-profile container was added. No runtime evidence was tracked, staged,
uploaded or published.

V04 is now technically exercised but remains **BLOCKED PENDING OWNER
ACCEPTANCE OF THE CONTAINED COVERAGE WARNING**, as Prompt 14 requires explicit
operator acceptance before progression when a warning changes coverage.
Current Prompt 00-15 totals remain **92 PASS, 5 BLOCKED and 0 FAIL** until that
acceptance. **STOP before DB2.**

### Owner acceptance of contained DB1 safe-profile warning

The owner explicitly accepted the disclosed single-object coverage warning
and authorized continuation. The acceptance applies only to the existing
view-binding defect and its truthful `INACCESSIBLE` sample evidence; it does
not treat that object as sampled, authorize a database repair, waive privacy
or read-only controls, or independently authorize DB2.

V04 is therefore **PASS WITH THE ACCEPTED CONTAINED LIMITATION**. Prompt 14 is
now **PASS** on exact production/test candidate
`c710aedd27fe56b768876de71da2a96061520dcb`: identity, metadata,
metadata+logic, bounded safe-profile, checksums, privacy and source-preservation
gates all passed, with the one inaccessible view explicitly retained.

Current Prompt 00-15 totals are **93 PASS, 4 BLOCKED and 0 FAIL**. The only
remaining blocked IDs are V07-V10. Prompt 15 requires its own explicit DB2
authorization for the exact second configured target, approved
least-privilege identity/window, permitted modes and private evidence. **STOP
before any DB2 connection.**

## Prompt 15 post-CI DB2 corrective validation

Date: 2026-12-17. The owner independently authorized the exact configured DB2
target `Shirgaon SchoolERP` under the current approved least-privilege Windows
identity/window, unchanged timeout/limits and private evidence handling. The
authorization covered identity, metadata and metadata+logic. Safe-profile was
not separately confirmed and was not run. No DB1 connection occurred.

### DB2 preflight and identity

- Exact production/test candidate remained
  `c710aedd27fe56b768876de71da2a96061520dcb` with green exact-SHA CI and the
  branch synchronized to upstream. This report and unrelated `.vscode/` were
  the only working-tree differences.
- The repaired Python 3.11 environment remained healthy, more than 900 GiB was
  free, and all 37 registered statements retained the prior offline safe
  classification.
- Control fingerprints and counts were captured for all 34 existing DB1/DB2
  containers before connecting.
- The single identity/capability lifecycle selected only DB2 and matched
  `Shirgaon SchoolERP` exactly. Server/login stayed sanitized/redacted. The
  visibility-scope fingerprint was
  `cea2a74823eb81477f432aa720ce7ef6fdb4c65d18e81c7ad15501fe7c754e94`,
  matching the established reader scope. The database reported online and
  writable, so the approved least-privilege/read-only application boundaries
  remained mandatory.

### DB2 metadata result

- New private run: `run_20261216_221955`.
- Lifecycle: `COMPLETED / SUCCESS / COMPLETE`, 20/20 accounted stages,
  14 PASS and six mode skips, zero warnings and zero errors.
- Evidence: 274 files and 273 checksum entries with zero verification failure;
  full-tree SHA-256
  `1733d66fe07dba9aa8465e164ec352e730fab9d8a87920fa6a5dedcb6a703996`.
- Resolved policy prohibited data scans, profiles and samples; profile/sample
  artifacts contained zero rows. The accessible RLS catalogue returned zero
  visible predicates and recorded truthful `ABSENT` evidence.
- The 12-check privacy audit passed with zero violations, 2,089 classified
  columns, 275 sensitive columns and zero values inspected.

### DB2 metadata+logic result

- New private run: `run_20261216_222036`.
- Lifecycle: `COMPLETED / SUCCESS / COMPLETE`, 20/20 accounted stages,
  17 PASS and three mode skips, zero warnings and zero errors.
- Evidence: 1,106 files and 1,105 checksum entries with zero verification
  failure; full-tree SHA-256
  `ee9c5fdc177f86ad7ed7637700738c08a0d0c4f9bb8b6a58643f531ae225bbc4`.
- Policy enabled static programmable/pipeline cataloguing while continuing to
  prohibit data scans, profiles and samples. It recorded 827 definitions,
  2,495 dependencies and 114 static external references without traversal or
  invocation.
- SQL Agent evidence contained three jobs, four pipeline edges and four
  references. No non-placeholder command text persisted and no job, step,
  procedure or function was executed.
- The 12-check privacy audit again passed with zero violations, 2,089
  classified columns, 275 sensitive columns and zero values inspected.

### DB2 integrity and Prompt 15 acceptance

Post-run comparison found zero file-count or control-fingerprint change among
all 34 pre-existing containers. This includes every DB1 metadata,
metadata+logic and safe-profile container. Exactly the two new DB2 runs above
were added. No runtime evidence was tracked, staged, uploaded or published;
no Git write occurred.

| ID | Post-CI DB2 evidence | Status |
|---|---|---|
| V07 | Independent exact DB2 authorization and identity/capability verification passed under the approved reader/window/limits/private-evidence contract. | PASS |
| V08 | Ordered identity, metadata and metadata+logic passed; DB2 safe-profile was not separately authorized or executed. | **BLOCKED - SEPARATE DB2 SAFE-PROFILE AUTHORIZATION REQUIRED** |
| V09 | Both runs passed lifecycle, checksums, no-scan/static-only coverage and independent 12-check privacy audits. | PASS |
| V10 | All 34 prior containers, including every DB1 container, remained unchanged; no DB1 connection, cross-target cache or traversal occurred. | PASS |

Current Prompt 00-15 totals are **96 PASS, 1 BLOCKED and 0 FAIL**. V08 is the
only remaining blocked criterion. Prompt 15 cannot become a full mandatory
PASS until DB2 safe-profile is separately authorized, executed and audited,
including operator disposition of any coverage-changing warning. **STOP before
DB2 safe-profile.**

### Authorized DB2 safe-profile continuation

The owner then separately authorized bounded safe-profile for the same DB2
target, approved identity/window, unchanged configured limits, masking and
private evidence. Control fingerprints were captured for all 36 existing
DB1/DB2 containers before the run.

Private run `run_20261216_222421` completed as
`COMPLETED_WITH_WARNINGS / SUCCESS_WITH_WARNINGS / COMPLETE`, with all 20/20
stages PASS, zero fatal errors and one contained object-level warning. The
effective policy retained the 50-row sample limit, 1,000,000-row profile and
relationship thresholds, low-cardinality limit 50, exact counts disabled and
full-readonly extended validation disabled.

The run contained 1,291 files and 1,290 checksum entries; every checksum
verified. Its full-tree SHA-256 was
`2769f4aed4117bebd5eeb64be734db158052fc2db6f3a815ba225664de245303`.

Bounded coverage results were:

- 2,075 column profiles completed and three were skipped for safety/type;
- extrema were available for 950 rows, 1,124 had no non-null values and four
  used the unsupported-type status;
- 106 objects were sampled, 78 were empty and one was inaccessible, for 2,989
  returned masked rows;
- masking policy recorded 1,802 preserve, 285 pseudonymize and two redact
  actions;
- all 605 eligible relationship checks were data validated; and
- all 183 table-shape rows recorded exact count not requested/outside the
  applicable threshold.

The independent 12-check privacy audit passed with zero violations. It
reviewed 1,288 files, 2,089 classified columns, 287 sensitive columns and
12,872 values for correct masking without printing data values.

The sole warning was the same class of pre-existing SQL Server view-binding
failure observed on DB1: one bounded sample reported invalid column `paymode`
and could not use the affected view/function. That object's sample evidence
was truthfully `INACCESSIBLE`; the object was skipped and the stage continued.
No timeout, permission escalation, external query, mutation, cleanup error or
connection failure occurred. No database repair or fixture was attempted.

Post-run comparison found zero file-count or control-fingerprint change among
all 36 pre-existing containers, including every DB1 run. Exactly one new DB2
safe-profile container was added. No runtime evidence was tracked, staged,
uploaded or published.

V08 is technically exercised but remains **BLOCKED PENDING OWNER ACCEPTANCE
OF THE CONTAINED COVERAGE WARNING**. Current Prompt 00-15 totals remain
**96 PASS, 1 BLOCKED and 0 FAIL** until that acceptance. **STOP before final
reconciliation or any further live operation.**

### Owner acceptance and final Prompt 15 disposition

The owner explicitly accepted the disclosed single-object DB2 coverage
warning and authorized continuation. This accepts the truthful inaccessible
sample limitation only; it does not claim that the affected view was sampled,
authorize schema repair, waive privacy/read-only controls, or permit another
live operation.

V08 is therefore **PASS WITH THE ACCEPTED CONTAINED LIMITATION**. Prompt 15 is
now **PASS** on exact production/test candidate
`c710aedd27fe56b768876de71da2a96061520dcb`: independent DB2 authorization,
identity, metadata, metadata+logic, bounded safe-profile, checksums, privacy,
DB1 preservation and no-cross-target gates all passed.

## Step 12 final Prompt 00-15 reconciliation

Date: 2026-12-17. The final offline closing checks found:

- HEAD and upstream both remain
  `c710aedd27fe56b768876de71da2a96061520dcb`, zero ahead and zero behind;
- the production/test candidate remains the exact SHA that passed Windows
  run `49675004029`, job `153008943756`;
- only this documentation update and the pre-existing unrelated `.vscode/`
  directory differ locally;
- diff hygiene has no error, with only informational LF-to-CRLF notices;
- no `.env`, runtime root, credential, SQL Server data/backup or publication
  evidence is tracked; and
- the active prompt pack still verifies all 24 protected checksum entries.

Final Prompt 00-15 acceptance totals:

| Status | Count |
|---|---:|
| PASS | 97 |
| BLOCKED | 0 |
| FAIL | 0 |
| **Total** | **97** |

All previously blocked or failed Prompt 00-15 criteria are now solved. The
accepted DB1 and DB2 warnings remain documented limitations, not hidden clean
coverage claims. Runtime evidence remains ignored/private and no database
mutation, external query, publication or unauthorized Git operation occurred.

Step 12 is **PASS**. This report update is not yet committed. **STOP before
Step 13 final documentation-only checkpoint, commit or push.**

## Step 13 final documentation-only checkpoint

Date: 2026-12-17. The owner explicitly started the final documentation-only
checkpoint after Step 12 reached 97/97 PASS. This checkpoint does not change
production code, tests, workflow, prompt-pack bytes or runtime evidence. It
does not authorize another database connection, publication, merge, tag,
release or deployment.

Final pre-checkpoint audit:

- exact production/test candidate
  `c710aedd27fe56b768876de71da2a96061520dcb` remains synchronized with
  upstream and green in Windows/Python 3.11 run `49675004029`, job
  `153008943756`; every required job step passed;
- the final local candidate has one intended tracked difference only:
  `V3_1_2_REMEDIATION_REPORT.md`;
- `.vscode/` remains unrelated and untracked; `.env`, `.venv/`, `output/` and
  `git_export/` remain ignored/private and outside the checkpoint;
- no SQL Server data/backup file, runtime root, credential or publication
  evidence is tracked;
- the report contains no configured server/login value, raw password
  assignment or private-key marker;
- `git diff --check` has no error, only informational LF-to-CRLF notices; and
- the active prompt pack still verifies all 24 checksum entries.

The documentation records 97 PASS, zero BLOCKED and zero FAIL for Prompt
00-15, while retaining the accepted DB1/DB2 view-binding limitations and all
private-evidence boundaries. The intended checkpoint contains this report
only, with commit message
`docs: record final Prompt 00-15 remediation evidence`.

Step 13 documentation gate: **PASS AND READY FOR THE AUTHORIZED
DOCUMENTATION-ONLY CHECKPOINT**. The checkpoint remains distinct from final
freeze, merge, tag, release and deployment decisions.

## Prompt 17 independent final fine-comb and freeze gate

Date: 2026-12-17. The owner explicitly started Prompt 17 after Prompts 00-16
and the separate Step 13 documentation checkpoint passed. This audit made no
database connection, runtime-evidence mutation, publication, Git write, merge,
tag, release or deployment. It independently rechecked the repository rather
than inheriting the earlier conclusion.

### Executive pre-checkpoint verdict

The technical, privacy, live and smoke evidence supports a freeze
recommendation. One mandatory administrative gate is still open at this
pre-checkpoint point: the final Prompt 17 governance/test/report delta is
uncommitted and therefore has no exact-SHA Windows CI. Until an explicitly
authorized final checkpoint is pushed and green, the authoritative verdict is:

**MSSQL DOCUMENTATION TOOL v3.1.2 - NOT READY TO FREEZE**

Blocking IDs are F04 and, transitively, F08. There is no unresolved product
P0/P1/P2. If the bounded final checkpoint is authorized and its exact-SHA
Windows/Python 3.11 workflow passes, these two administrative blockers close
without another live database or smoke run because no production module has
changed since their evidence was generated.

### Candidate, baseline and complete corpus

- Branch and committed head: `v3.1.1-hardening` at
  `6d0e6179a2ef5d740a13b02c1515cb045fccb5e0`, equal to
  `origin/v3.1.1-hardening` before this local finalization.
- Formal reference baseline:
  `7259de1ebfc32aee6b24105685de40fc7edcb760`.
- Accepted tree-equivalent local baseline:
  `3afe99bd8cc00b21b0b625c3ee735ba77f37f31c`. Connected GitHub comparison
  freshly reported zero file differences between the formal and local
  baselines; their difference is merge topology. The local baseline is an
  ancestor of the candidate and is its merge base.
- Committed baseline-to-head delta: 92 files, 8,680 additions and 366
  deletions. The local Prompt 17 candidate changes only status documentation,
  its regression and this report; production source is unchanged.
- Tracked corpus: 248 files, 1,721,366 bytes and 31,098 text lines. Every
  tracked file was byte-read with strict UTF-8 decoding; 248 were readable
  text, zero were binary/non-UTF-8 and zero were unreadable.
- Five prompt-pack directories remain present: the active-at-audit v3.1.2
  pack and four historical generations. Historical prompts and reports remain
  preserved. The active pack verified all 24 protected checksum entries.

Every tracked file was mechanically read for encoding, inventory and static
patterns. Semantic review was independently concentrated on the 92-file final
delta, all public entry points, the eight owning source domains, their tests,
CI, governance and private evidence controls. The audit does not falsely claim
human line-by-line interpretation of every unchanged historical prose file.

### Final changed-file inventory

The exact 92 baseline-to-candidate paths are:

```text
OPERATOR_RUN_GUIDE.md
Prompts/README.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/00_START_HERE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/01_MASTER_REMEDIATION_PROMPT.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/02_BASELINE_AND_GUARDRAILS.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/03_RECURSIVE_EXTERNAL_DEPENDENCY_SAFETY.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/04_GIT_EXPORT_DERIVATIVE_DOCUMENT_PRIVACY.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/05_FAIL_CLOSED_MASKED_SAMPLE_EXPORTS.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/06_COMPARISON_EVIDENCE_AVAILABILITY.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/07_NATIVE_TYPE_PROFILING_EXTREMA.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/08_CONFIGURED_DATABASE_ALLOWLIST.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/09_PARTIAL_RUN_STATUS_AND_LIFECYCLE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/10_EXCEPTION_SAFE_CONNECTION_LIFECYCLE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/11_TARGETED_REGRESSION_SUITE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/12_FULL_OFFLINE_SECURITY_REAUDIT.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/13_WINDOWS_CI_AND_CANDIDATE_GATE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/14_LIVE_DB1_READONLY_VALIDATION.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/15_LIVE_DB2_READONLY_VALIDATION.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/16_EXPORT_REGENERATION_COMPARISON_SMOKE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/17_FINAL_FINE_COMB_AND_FREEZE_GATE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/ACCEPTANCE_MATRIX.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/DO_NOT_CHANGE_SCOPE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/FINAL_FREEZE_CHECKLIST.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/IMPLEMENTATION_REPORT_TEMPLATE.md
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/PACK_CHECKSUMS.sha256
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/PACK_MANIFEST.json
Prompts/SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack/SOURCE_FINDINGS_REFERENCE.md
Prompts/V3_1_2_PROMPT_PACK_ERRATA.md
README.md
RUNTIME_OUTPUT_CONTRACT.md
SAFETY_MODEL.md
V3_1_2_REMEDIATION_REPORT.md
V3_1_2_TEST_TRACEABILITY.md
main.py
pyproject.toml
src/mssql_database_documenter/__init__.py
src/mssql_database_documenter/cli.py
src/mssql_database_documenter/comparison/availability.py
src/mssql_database_documenter/comparison/diff.py
src/mssql_database_documenter/comparison/engine.py
src/mssql_database_documenter/comparison/exporters.py
src/mssql_database_documenter/comparison/loaders.py
src/mssql_database_documenter/config.py
src/mssql_database_documenter/connection.py
src/mssql_database_documenter/contracts.py
src/mssql_database_documenter/evidence_safety.py
src/mssql_database_documenter/fullrun.py
src/mssql_database_documenter/git_export.py
src/mssql_database_documenter/inventory.py
src/mssql_database_documenter/lifecycle.py
src/mssql_database_documenter/profiling/__init__.py
src/mssql_database_documenter/profiling/extrema.py
src/mssql_database_documenter/profiling/read_safety.py
src/mssql_database_documenter/profiling/sampler.py
src/mssql_database_documenter/profiling/stages.py
src/mssql_database_documenter/programmable_queries.py
src/mssql_database_documenter/publication_contract.py
src/mssql_database_documenter/queries.py
src/mssql_database_documenter/redaction.py
src/mssql_database_documenter/relationships/stages.py
src/mssql_database_documenter/reporting/stages.py
src/mssql_database_documenter/web/api.py
src/mssql_database_documenter/web/compare_api.py
src/mssql_database_documenter/web/job_manager.py
src/mssql_database_documenter/web/static/js/compare.js
src/mssql_database_documenter/web/static/js/dashboard.js
src/mssql_database_documenter/web/templates/browser.html
src/mssql_database_documenter/web/templates/compare.html
src/mssql_database_documenter/web/templates/dashboard.html
src/mssql_database_documenter/web/templates/help.html
src/mssql_database_documenter/web/templates/run_detail.html
tests/test_cli_report_semantics.py
tests/test_comparison.py
tests/test_config.py
tests/test_connection_lifecycle.py
tests/test_database_allowlist.py
tests/test_evidence_safety.py
tests/test_file_browser.py
tests/test_fullrun.py
tests/test_fullrun_characterization.py
tests/test_git_export_policy.py
tests/test_inventory.py
tests/test_metadata_completeness.py
tests/test_mode_policy.py
tests/test_path_containment.py
tests/test_profiling_extrema.py
tests/test_read_safety.py
tests/test_remediation_traceability.py
tests/test_run_lifecycle.py
tests/test_runtime_self_test.py
tests/test_sampler.py
tests/test_web_app.py
```

### Independent finding closure

| Finding | Priority | Owning implementation | Permanent regression evidence | Final disposition |
|---|---|---|---|---|
| A-01 | P1 | `profiling/read_safety.py:94`, run adapter at line 264 and guarded sampler/full-run callers | `test_read_safety.py:55,80,152,247`; sampler/source SQL checks | CLOSED - recursive local proof and all opaque/remote/indirect surfaces fail closed before a driver call; S01-S10 PASS |
| A-02 | P1 | `git_export.py:137,461`, `evidence_safety.py:92`, positive publication contract | `test_git_export_policy.py:400,444,521,584` plus four independently re-audited real derivatives | CLOSED - every representation is contracted, transformed/omitted, independently verified and atomically published; P01-P09 PASS |
| A-03 | P1 | `git_export.py:217`, publication verifier | `test_git_export_policy.py:668,741,758,773` | CLOSED - every nonempty masked-only cell is transformed and malformed/unknown/provenance cases fail closed; P10-P15 PASS |
| A-04 | P2 | `comparison/availability.py:17,123,159`, `comparison/engine.py:168,208` | `test_comparison.py:148,286,360,383` and real two/three-run exports | CLOSED - unavailable evidence cannot become false absence; intervals, filters and exports reconcile; C01-C09 PASS |
| A-05 | P2 | `profiling/extrema.py:23,40,84,109,119` | `test_profiling_extrema.py:53,68,125,140,201` | CLOSED - native extrema precede serialization, unsupported/null/history semantics are explicit and bounded; D01-D06 PASS |
| A-06 | P2 | canonical validation/selection in `config.py:67,78,86`, CLI/Web/connection boundaries | `test_database_allowlist.py:18,100,125,145` | CLOSED - configured exact identity is enforced before output/connection and offline operation remains usable; L01-L05 PASS |
| A-07 | P2 | `lifecycle.py:44,68,88,220` and registry/reporting consumers | `test_run_lifecycle.py:52,65,140,170,182` | CLOSED - full/staged/inventory status and coverage cannot overstate partial, failed or cancelled work; R01-R08 PASS |
| A-08 | P2 | immediate cleanup protection in `connection.py:86` | `test_connection_lifecycle.py:73,89,104,120,225,255,271` | CLOSED - rollback/close independence, primary-error preservation and truthful caller failure are verified; X01-X06 PASS |

No new material safety/correctness defect was reproduced. Static review found
one `pyodbc.connect` site, a single final guarded cursor-execution boundary,
denied `executemany`, no mutation token in the registered SQL, no arbitrary
SQL endpoint, `shell=True`, `os.system`, Python `eval`/`exec`, stored-program
or Agent invocation, or external-system traversal path.

### Per-prompt ledger

| Prompt | Final evidence | Status |
|---|---|---|
| 00-02 | Authority/baseline/corpus/findings B01-B06 | PASS |
| 03 | Recursive read-safety S01-S10, including corrected RLS catalogue contract | PASS |
| 04-05 | Publication/privacy P01-P15 | PASS |
| 06 | Evidence availability/comparison C01-C09 | PASS |
| 07 | Native extrema D01-D06 | PASS |
| 08 | Configured allowlist L01-L05 | PASS |
| 09 | Truthful lifecycle R01-R08 | PASS |
| 10 | Exception-safe connection X01-X06 | PASS |
| 11 | Targeted regressions T01-T05 | PASS |
| 12 | Complete offline/security T06-T12 and G01-G06 | PASS |
| 13 | Exact-candidate Windows CI T13-T16 | PASS |
| 14 | Separately authorized DB1 V01-V06, including accepted bounded-profile limitation | PASS |
| 15 | Independently authorized DB2 V07-V10, including accepted bounded-profile limitation and DB1 preservation | PASS |
| 16 | Real exports/regeneration/two/three-run comparison V11-V17 | PASS |
| 17 | Fine-comb F01-F09 | BLOCKED only on final checkpoint/CI (F04/F08) |

### Commit and authorization audit

| SHA | Scope and traceability | Evidence |
|---|---|---|
| `4b4245fe5c93d94d5e8f084f7ade72e1e7ac818b` | Authorized grouped implementation checkpoint; 91 files, +6,502/-368, covering A-01-A-08, docs, pack and tests | Exact-SHA run `49288152054` passed. Grouping reduces per-prompt commit granularity, but `V3_1_2_TEST_TRACEABILITY.md`, prompt report sections and tests retain acceptance-level traceability. |
| `a4e780dfc24d35a987d51102fc68441d5da73fcd` | Documentation-only CI record | Report only; no source/test hidden. |
| `0d146b04594262d22abd57ff4e50d802cd1233cf` | Authorized focused RLS catalogue correction, governance errata/report and four affected test/source files | Red-to-green RLS proof; exact-SHA run `49404348146` passed. |
| `7e9c7c402a532f2558eee65a890d0ba7a42e1b5c` | Documentation-only corrected CI record | Report only; run `49404770114` passed. |
| `c710aedd27fe56b768876de71da2a96061520dcb` | Authorized export-boundary durability/placeholder correction, permanent regressions and report | Local 277/2/359; exact-SHA run `49675004029`, job `153008943756`, passed 279/359. |
| `6d0e6179a2ef5d740a13b02c1515cb045fccb5e0` | Authorized Step 13 documentation-only checkpoint | Report only; exact-SHA run `49922411817`, job `153864244845`, passed 279/359. |

No documentation-only commit contains production or test changes. No history
rewrite, merge, tag, release or deployment occurred. The initial grouped
implementation commit is a disclosed traceability limitation rather than a
fabricated per-prompt history.

### Final offline, CI and protected-boundary evidence

- Fresh Prompt 17 complete offline gate: **277 passed, 2 skipped and 359
  subtests passed** in 18.27 seconds. The two skips are the existing local
  Windows-identity symlink-creation limitations; focused path coverage passed
  11 tests and three subtests, and junction/reparse coverage remained active.
- Fixed-argv self-test: PASS with the same 277/2/359 scope,
  `connection_attempted=false` and `output_or_export_created=false`.
- Compile/import/app: PASS using a validated temporary pycache after the
  sandbox denied writes to old ignored repository pycache files; 22 routes
  constructed lazily. Both help surfaces passed.
- Dry-run: PASS, 37/37 registered statements safe, zero connection attempt.
  `pip check` found no broken dependency.
- Current committed documentation head `6d0e617...` remains green in run
  `49922411817`; every required Windows/Python 3.11 step passed and the job
  reported 279 passed and 359 subtests. The local Prompt 17 status/test/report
  delta still requires its own exact-SHA run before F04 can pass.
- Version identity is `0.3.2` in `pyproject.toml`, the package module and the
  installed editable distribution. Six tracked JSON files and the tracked TOML
  parsed. Prompt checksums remain 24/24.

### Independent live and smoke evidence review

No Prompt 17 database connection was opened. The six final private DB1/DB2
runs were re-read and all 4,882 checksum entries independently rehashed:

| Target/mode | Status | Coverage | Files/checksums | Audit |
|---|---|---:|---:|---|
| DB1 metadata | COMPLETED | 20/20 | 163 / 162 | PASS, zero violations |
| DB1 metadata+logic | COMPLETED | 20/20 | 990 / 989 | PASS, zero violations |
| DB1 safe-profile | COMPLETED_WITH_WARNINGS | 20/20 | 1,064 / 1,063 | PASS; one accepted inaccessible view sample |
| DB2 metadata | COMPLETED | 20/20 | 274 / 273 | PASS, zero violations |
| DB2 metadata+logic | COMPLETED | 20/20 | 1,106 / 1,105 | PASS, zero violations |
| DB2 safe-profile | COMPLETED_WITH_WARNINGS | 20/20 | 1,291 / 1,290 | PASS; one accepted inaccessible view sample |

Both accepted warnings are the pre-existing `paymode` view-binding defect;
the affected object is truthfully inaccessible rather than claimed sampled.
No schema repair, fixture, permission change or threshold increase occurred.

All four final real DB1/DB2 derivatives under `exclude + aggregate_only` and
`exclude + mask_unknown_text` were independently rerun through
`audit_run_evidence`: each contained 14 published files, required human review,
recorded source mutation false and passed all 12 checks with zero violations.
The latest three real regenerations each contained four files, verified three
checksum entries, recorded no connection and no canonical source mutation.
The four final real three-run comparison exports each loaded three runs and 46
categories, had 11,886 JSON rows matching 11,886 CSV rows, contained A-to-B,
B-to-C and A-to-C evidence, no script and zero warning. Source hashes were
unchanged as recorded in Prompt 16. Synthetic four-policy/tamper and three-run
edge cases remain green in the full suite.

### Privacy, artifacts and residual limitations

- Zero tracked/staged `.env`, output/export root, SQL Server data/backup,
  credential or publication-evidence file; zero staged files.
- Exact configured server/credential values produced zero tracked-corpus hits.
  Private-key, AWS-key, GitHub-token and raw-password assignment scans were
  clean. The unrelated `.vscode/` directory remains untracked/excluded.
- Historical private evidence remains ignored. One old diagnostic ACL probe
  directory is unreadable to the current identity; it is not a selected source
  or final derivative. The corrected final four derivatives independently pass
  cross-process readability and audit.
- Full-readonly was not exercised live and remains a separately authorized
  operational mode, not a required remediation test.
- The databases report writable, so application read-only intent is not a
  permission boundary; the accepted validations used the approved
  least-privilege identity plus SQL validation, rollback and close controls.
- Local symlink creation remains unavailable to this Windows identity; two
  tests skip for that explicit reason. Windows CI ran the full 279-test scope.
- Pseudonymization is not anonymization and Git export always requires human
  review. No private evidence is approved for public sharing by this verdict.

### Acceptance F01-F09 pre-checkpoint reconciliation

| ID | Independent evidence | Status |
|---|---|---|
| F01 | Actual head/upstream/baseline/merge base, complete 248-file corpus and 92-file final delta were independently enumerated and reviewed with limitations above. | PASS |
| F02 | A-01-A-08 are closed with current source/test/live evidence and no unresolved P0/P1/P2. | PASS |
| F03 | Six actual commits, file scopes, CI and authorizations are recorded; grouped implementation traceability is explicitly disclosed. | PASS |
| F04 | Fresh complete suite/self-test pass and committed head CI is green, but the final Prompt 17 governance/test/report delta is uncommitted and has no exact-SHA CI. | **BLOCKED - FINAL CHECKPOINT CI REQUIRED** |
| F05 | DB1, DB2 and Prompt 16 real/synthetic smoke evidence remains valid because Prompt 17 changes no production module. | PASS |
| F06 | Tracked/staged artifact and secret scans are clear; no unauthorized mutation/publication occurred. | PASS |
| F07 | Version, docs, prompt authority, structured files and 24 protected prompt checksums verify; final status wording and its regression are locally corrected. | PASS |
| F08 | All 104 earlier IDs reconcile PASS, but all 113 cannot pass until F04 closes. | **BLOCKED BY F04** |
| F09 | The current NOT READY verdict is truthful; merge/tag/release/deploy/publication remain separately unauthorized. | PASS |

Pre-checkpoint acceptance totals are **111 PASS, 2 BLOCKED and 0 FAIL** across
all 113 mandatory IDs. The exact action needed is an owner-authorized bounded
checkpoint containing only `README.md`, `OPERATOR_RUN_GUIDE.md`,
`Prompts/README.md`, `tests/test_config.py` and this report, followed by push
and exact-SHA Windows/Python 3.11 CI. If green, append the exact checkpoint/run
closure and change F04/F08 plus the executive verdict to PASS/READY in a final
documentation-only record. No live database or smoke rerun is required unless
production source changes.

**STOP. No Git write, merge, tag, release, deployment, data publication or
database operation is authorized by this audit.**

### Prompt 17 exact-SHA checkpoint closure

The owner explicitly authorized the bounded five-file final-audit checkpoint.
Commit `2ae82f39a8dff434fcef15f70dd6af3a41a98afb`, message
`docs: record v3.1.2 final audit and freeze recommendation`, contains exactly:

- `README.md`;
- `OPERATOR_RUN_GUIDE.md`;
- `Prompts/README.md`;
- `tests/test_config.py`; and
- this report.

No production module, workflow, prompt-pack byte, runtime evidence or private
configuration changed. The commit was fast-forward pushed to
`origin/v3.1.1-hardening`.

GitHub Actions run `49973984121`, job `154038820963`,
`Windows / Python 3.11 / offline`, completed successfully on that exact SHA.
Checkout, Python setup, clean offline starting-state assertion, dependency
installation, compile/import sanity, the non-live regression suite, final
no-runtime-root assertion and every post step passed. The job log reports
**279 passed and 359 subtests passed** in 5.58 seconds.

Accordingly:

| ID | Final closure evidence | Status |
|---|---|---|
| F04 | Fresh local 277/2/359, self-test, compile/import/dry-run and exact final-audit checkpoint Windows CI are green. | PASS |
| F08 | All 113 mandatory acceptance IDs now reconcile individually to PASS; accepted limitations remain disclosed. | PASS |
| F09 | Freeze verdict below is truthful; merge, tag, release, deploy and publication remain separate future authorizations. | PASS |

Final acceptance totals are **113 PASS, 0 BLOCKED and 0 FAIL**.

**MSSQL DOCUMENTATION TOOL v3.1.2 - READY TO FREEZE**

This is a freeze recommendation for the reviewed source and evidence contract.
It is not authorization to merge, tag, release, deploy, publish local evidence,
change either database or schedule a production maintenance window. Those
operations require distinct owner review and authorization.

Prompt 17 / F01-F09 and all prior mandatory IDs: **PASS**. **STOP.**
