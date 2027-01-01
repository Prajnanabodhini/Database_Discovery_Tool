# Mandatory acceptance matrix — 243 criteria

Every row starts NOT_RUN. This is a specification, not a report of completed fixes. Each criterion is used once by its numbered owner prompt; all findings also cross integration, traceability, offline, CI, and final gates. Use separate INITIAL_ACCEPTANCE_LEDGER.json working copy. A mandatory blocked/failed/not-run row prevents unconditional freeze; a documented exception cannot become PASS.

## 00 — Orientation, pack verification and sequence

| ID | Criterion | Initial status |
|---|---|---|
| N01 | All 39 files in the verified manifest inventory present, and every pack checksum verifies. | NOT_RUN |
| N02 | Read start, master, source audit, findings, scope and evidence policy; user confirms this is the Database_Discovery_Tool project. | NOT_RUN |
| N03 | Current repo access, candidate baseline and user authorization boundaries acknowledged; no assumption that historical freeze is current approval. | NOT_RUN |
| N04 | Prompt order, mandatory acceptance statuses and stop/decision rules understood. | NOT_RUN |
| N05 | No implementation, Git changes, paid scan, real DB connection, private evidence access or publication attempted. | NOT_RUN |

## 01 — Master directive and release authority

| ID | Criterion | Initial status |
|---|---|---|
| M01 | Pinned source, release target, previous freeze and authority boundaries acknowledged. | NOT_RUN |
| M02 | All 12 substantive IDs and D-01 mapped to owning prompts and requirements. | NOT_RUN |
| M03 | Sequence, dependency and stop rules acknowledged without skipping approvals. | NOT_RUN |
| M04 | Safety, read-only, privacy and legacy compatibility preserved in plan. | NOT_RUN |
| M05 | One acceptance ledger initialized with all criteria NOT_RUN and evidence placeholders. | NOT_RUN |
| M06 | Owner approval and branch/change scope captured before any product edits. | NOT_RUN |
| M07 | No scan, live database, Git publication, private evidence or operational configuration access attempted in this gate. | NOT_RUN |
| M08 | Open risks, assumptions and design decisions explicitly surfaced. | NOT_RUN |

## 02 — Exact baseline, inventories and safe red fixtures

| ID | Criterion | Initial status |
|---|---|---|
| B01 | Actual current branch, exact HEAD/tree, clean/dirty state and remote/ancestry recorded with no destructive action. | NOT_RUN |
| B02 | Entire tracked file inventory and change delta from audited baseline reconciled. | NOT_RUN |
| B03 | v3.1.3 prompt-pack 30 hash entries and unchanged historical records verified at appropriate byte boundary. | NOT_RUN |
| B04 | v3.1.4 pack inventory/checksums verified and all 12 + D-01 mapped to current component owners. | NOT_RUN |
| B05 | Baseline compile/import/dry-run and local test results recorded accurately with environment limits. | NOT_RUN |
| B06 | Safe deterministic negative tests defined for each of DB-01 through DB-09 and R-01 through R-03. | NOT_RUN |
| B07 | Historical positive regressions and required compatibility contracts enumerated. | NOT_RUN |
| B08 | All fixtures are synthetic and isolated; mocked database/worker boundaries are verified. | NOT_RUN |
| B09 | No DB connections, scanner launch, real evidence reads or Git mutation without explicit approval. | NOT_RUN |
| B10 | Implementation branch decision and private evidence retention location recorded. | NOT_RUN |

## 03 — Operator identity, dashboard authority and session security

| ID | Criterion | Initial status |
|---|---|---|
| A01 | Owner-approved threat model and local authentication mechanism documented, including residual same-user trust. | NOT_RUN |
| A02 | Unauthenticated operator cannot access private pages or any evidence API. | NOT_RUN |
| A03 | Unauthenticated job, cancel, comparison, export and regeneration requests are denied without work. | NOT_RUN |
| A04 | Authenticated authorized client can perform the existing fixed safe actions and file browsing. | NOT_RUN |
| A05 | Session bootstrap/rotation/expiry/logout operate correctly; secrets absent from URL/log/artifacts. | NOT_RUN |
| A06 | Host, loopback, CSRF, Origin and action allowlist regressions pass. | NOT_RUN |
| A07 | Job and comparison results do not cross unauthorized session/scope; stale or guessed IDs are rejected. | NOT_RUN |
| A08 | Production-mode guards exercised; test mode cannot silently disable auth. | NOT_RUN |
| A09 | Error/status responses sanitized and non-sensitive; unauthorized request makes no database/worker call. | NOT_RUN |
| A10 | No remote listener or arbitrary action introduced; behavior and tests trace to DB-02. | NOT_RUN |

## 04 — Unified file containment and guarded run admission

| ID | Criterion | Initial status |
|---|---|---|
| F01 | Complete read-path inventory (all Web readers, comparator, worker, regeneration and publication) traceable. | NOT_RUN |
| F02 | Guard rejects traversal, ambiguous root, absolute/outside paths and nonregular targets. | NOT_RUN |
| F03 | Actual open/read uses verified stable object or equivalent immutable snapshot; validation/use mock fails safely. | NOT_RUN |
| F04 | Stable nested links/reparse and manifest/summary descendants rejected before parsing. | NOT_RUN |
| F05 | Windows junction/reparse behavior verified where supported; unavailable capabilities disclosed and safe behavior proved. | NOT_RUN |
| F06 | Source run inventory/checksums/identity validated, no partial or invalid admission. | NOT_RUN |
| F07 | Direct and isolated comparison protect every descendant read, including text render and export. | NOT_RUN |
| F08 | Existing valid contained file render/raw/download and manifested run smoke pass. | NOT_RUN |
| F09 | Legacy inputs fail conservatively without source mutation or status upgrade. | NOT_RUN |
| F10 | Concurrent change, failure/cancellation and cleanup preserve roots and existing destination. | NOT_RUN |
| F11 | Authentication combined with containment; unauthorized requests never reach file loader. | NOT_RUN |
| F12 | No outside-file benign canary reaches results, errors, logs or staged derivatives; DB-01 and DB-03 separately traced. | NOT_RUN |

## 05 — SQL Agent explicit scope and metadata minimization

| ID | Criterion | Initial status |
|---|---|---|
| J01 | Agent disabled by secure default in Settings, environment example, UI and docs. | NOT_RUN |
| J02 | Separate exact system metadata authorization documented; no inherited application allowlist permission. | NOT_RUN |
| J03 | Final SQL/query scope validation refuses undeclared cross-database targets while allowing only explicitly authorized registered metadata. | NOT_RUN |
| J04 | No Agent driver call when disabled, denied, unsupported or unapproved; status truthful. | NOT_RUN |
| J05 | No complete command body/arguments persisted even for apparently static T-SQL. | NOT_RUN |
| J06 | Only approved safe references/digests and bounded structural metadata retained; unknown evidence opaque. | NOT_RUN |
| J07 | Synthetic metadata canaries absent from every persisted/error/report/Web/publication representation. | NOT_RUN |
| J08 | No stored programs executed, no administrative or write SQL introduced. | NOT_RUN |
| J09 | Old run handling and contract evolution preserve original bytes; no automatic legacy upgrading. | NOT_RUN |
| J10 | Registered query catalog/dry-run, fixed read-only operations and positive metadata regression pass. | NOT_RUN |
| J11 | DB-04 and DB-07 findings each have negative and positive regression evidence. | NOT_RUN |

## 06 — Authenticated encryption and safe connection configuration

| ID | Criterion | Initial status |
|---|---|---|
| L01 | Settings/default environment contract requests encryption and server certificate validation. | NOT_RUN |
| L02 | Every connection string path uses effective secure ODBC flags. | NOT_RUN |
| L03 | Remote/unknown insecure configurations rejected before driver call/reservation. | NOT_RUN |
| L04 | No automatic downgrade or retry after verification failure. | NOT_RUN |
| L05 | Explicit local compatibility decision documented without broad insecure override or server change. | NOT_RUN |
| L06 | Integrated and SQL authentication supported; logs/errors never contain credentials/connection string. | NOT_RUN |
| L07 | Allowlist/timeout/autocommit/rollback-close primary-error tests pass. | NOT_RUN |
| L08 | CLI/Web/test-connection share guard and truthful dry-run; no DB connected. | NOT_RUN |
| L09 | Operator guide documents certificate trust and owner responsibility, not bypass instructions. | NOT_RUN |
| L10 | DB-05 trace includes default, negative, error and positive mock tests. | NOT_RUN |

## 07 — Indirect dependency safety and exact projections

| ID | Criterion | Initial status |
|---|---|---|
| S01 | Every actual data-read callsite mapped to proof context and final SQL validation. | NOT_RUN |
| S02 | Unproved indirect synonym/computed path denied with zero mocked driver calls. | NOT_RUN |
| S03 | Unknown projection distinct from explicit physical count-only. | NOT_RUN |
| S04 | Missing/inconsistent root/column/projection and incomplete catalogue fail closed. | NOT_RUN |
| S05 | Complete local indirect chain with valid attribution remains eligible where mode allows. | NOT_RUN |
| S06 | Physical-only safe projection and count controls remain correct. | NOT_RUN |
| S07 | Cycle/budget/opaque/RLS/CLR/external/other-db negative cases pass. | NOT_RUN |
| S08 | Sampling, profiling, exact count and relationship paths verified using actual owning stage functions. | NOT_RUN |
| S09 | Denied reads record sanitized skip/unknown evidence, not fake row counts or success. | NOT_RUN |
| S10 | Original B-01/A-01 regression suite remains green; R-01 traced independently. | NOT_RUN |

## 08 — Safe CSV cells and headers without semantic corruption

| ID | Criterion | Initial status |
|---|---|---|
| X01 | Producer/consumer inventory covers all CSV and dynamic header paths. | NOT_RUN |
| X02 | One versioned encoding/rejection contract preserves logical identity without ambiguity. | NOT_RUN |
| X03 | Formula-shaped synthetic cell/headers and control/whitespace variants safely handled. | NOT_RUN |
| X04 | Dynamic sample headers protected including duplicates/collisions and width mismatches. | NOT_RUN |
| X05 | Publication verifier independently checks headers and values. | NOT_RUN |
| X06 | All four policy combinations tested with safe header and cell behavior. | NOT_RUN |
| X07 | Machine readers preserve exact logical identities, signed numerics and dates; no double encoding. | NOT_RUN |
| X08 | Legacy files read conservatively without rewriting; no raw unsafe derivative offered as safe. | NOT_RUN |
| X09 | Comparison/report/export outputs reconcile with machine evidence. | NOT_RUN |
| X10 | Source preserved and no partial staged destination on failure; DB-06 traced. | NOT_RUN |

## 09 — Privacy-first publication and reviewed typed values

| ID | Criterion | Initial status |
|---|---|---|
| P01 | Default policy does not preserve any exact Unknown value-bearing typed extrema or distribution label. | NOT_RUN |
| P02 | Separate reviewed non-sensitive publication authorization documented and enforced per column/field. | NOT_RUN |
| P03 | Typed validation retains exact native lexical/range/scale/time/precision/provenance verification. | NOT_RUN |
| P04 | Sensitive/credential/mask precedence unchanged; sample exclude/masked-only safe. | NOT_RUN |
| P05 | All supported SQL type families tested with reviewed positives and unreviewed/invalid negatives. | NOT_RUN |
| P06 | Repeated distribution handling remains correct with protected labels. | NOT_RUN |
| P07 | Source admission rejects malformed, stale, duplicate, conflicting or incomplete provenance. | NOT_RUN |
| P08 | Independent staged verifier rejects policy or checksum/header/data tampering. | NOT_RUN |
| P09 | All four profile/sample combinations tested; no uncontracted or private derivative paths. | NOT_RUN |
| P10 | Atomic failure/source preservation and no overwrite of existing destination tested. | NOT_RUN |
| P11 | Legacy artifacts not promoted, changed or automatically republished. | NOT_RUN |
| P12 | Documentation, UI, counters and publication version consistent; DB-09 traced. | NOT_RUN |

## 10 — Comparison evidence integrity and field gating

| ID | Criterion | Initial status |
|---|---|---|
| E01 | All special comparison branches share positive row/field observation gates. | NOT_RUN |
| E02 | Duplicate identities fail with no silent last-wins definitive values. | NOT_RUN |
| E03 | Rejected category yields NOT_COMPARABLE/explicit uncertainty and no false numeric delta. | NOT_RUN |
| E04 | Missing or invalid metric never converted to zero; precise numeric semantics retained. | NOT_RUN |
| E05 | Exact/estimated, incompatible mode/population and failed/profile fields do not yield deltas. | NOT_RUN |
| E06 | Definition fingerprints obey category rejection and reliable versioned contract. | NOT_RUN |
| E07 | Partial valid observations still compare only within supported fields. | NOT_RUN |
| E08 | 2/3-run pair and temporal statuses/timeline/events remain truthful. | NOT_RUN |
| E09 | Summary/filter/pagination and JSON/CSV/HTML reconcile to field decisions. | NOT_RUN |
| E10 | Direct and isolated comparator tests succeed with unchanged source bytes. | NOT_RUN |
| E11 | B-04/B-05 regressions plus R-02 negative and positive production tests traced. | NOT_RUN |

## 11 — Cross-school permission-aware comparison

| ID | Criterion | Initial status |
|---|---|---|
| C01 | Source identity and capability/coverage/completeness contracts distinct and reason-coded. | NOT_RUN |
| C02 | LIMITED/UNKNOWN/denied source cannot prove absence merely by known fingerprint. | NOT_RUN |
| C03 | PASS stage or header-only file alone insufficient; category proof positive and query-specific. | NOT_RUN |
| C04 | Real producer/loader/comparator tests for both missing-side directions under LIMITED/UNKNOWN. | NOT_RUN |
| C05 | Legitimate positively complete structural ONLY_IN result still available. | NOT_RUN |
| C06 | Both observed compatible fields compare across distinct sources regardless of reader fingerprint. | NOT_RUN |
| C07 | Same-source history requires source identity, time and coverage; mixed 3-run no false reversion. | NOT_RUN |
| C08 | Legacy/contradictory contract, case collisions and invalid/failed categories conservative. | NOT_RUN |
| C09 | Row/field/delta/summary/filter/export/Web statuses agree, with no unsupported absence. | NOT_RUN |
| C10 | No school mapping guessed, no DB migration inferred, source unchanged. | NOT_RUN |
| C11 | Prior B-03/A-04 positive and negative test matrix plus R-03 traced. | NOT_RUN |

## 12 — Bound comparison workload and private cache

| ID | Criterion | Initial status |
|---|---|---|
| Q01 | Input and result resource model with owner-approved finite limits and documented platform behavior. | NOT_RUN |
| Q02 | Oversize input/field/row/category/aggregate rejects before unsafe materialization. | NOT_RUN |
| Q03 | Bounded concurrency/admission and operator ownership across public compare requests. | NOT_RUN |
| Q04 | Worker time, memory/CPU or equivalent enforceable budget, stdout/result/temp size protected. | NOT_RUN |
| Q05 | Timeout/cancel/failure terminate and clean private resources without new final exports. | NOT_RUN |
| Q06 | Parent result admission validates envelope and bounded file before parse. | NOT_RUN |
| Q07 | Cache enforces bytes/count/TTL and session ownership; deterministic eviction tested. | NOT_RUN |
| Q08 | No silent truncation or fabricated completeness; failures clearly reason-coded. | NOT_RUN |
| Q09 | Synthetic benchmark and small-budget race/admission controls pass without load on actual workstation. | NOT_RUN |
| Q10 | Valid 2/3-run direct/isolated comparison and exports reconcile, sources unchanged. | NOT_RUN |
| Q11 | Daybreak DB-08 separately traced; prior memory isolation regression preserved. | NOT_RUN |

## 13 — Cross-domain integration and migration-free readers

| ID | Criterion | Initial status |
|---|---|---|
| I01 | All 12 findings have integrated cross-domain owner/consumer trace. | NOT_RUN |
| I02 | New and legacy schema compatibility matrix truthful with no in-place upgrade. | NOT_RUN |
| I03 | CLI/launcher/Web and direct paths pass auth/scope/proof/containment before work. | NOT_RUN |
| I04 | Secure defaults, Agent-disabled state and TLS failure propagate correctly. | NOT_RUN |
| I05 | Source artifact integrity and publication independent verifier match current encoding/contract. | NOT_RUN |
| I06 | Comparison admission/bounds and results honor operator authorization and availability. | NOT_RUN |
| I07 | Actual synthetic positive read/browse/compare/regenerate/export workflows pass. | NOT_RUN |
| I08 | Negative mixed-domain cases deny before mocked DB/file/work boundary and log no canary. | NOT_RUN |
| I09 | Prior historical prompt and run sources hashes unchanged. | NOT_RUN |
| I10 | No uncontrolled surface or runtime root created. | NOT_RUN |
| I11 | No unresolved P0/P1/P2 from integration; deviations explicitly reported. | NOT_RUN |

## 14 — Independent tests and finding-to-acceptance mapping

| ID | Criterion | Initial status |
|---|---|---|
| T01 | All 12 findings have mapped red/green negative and positive tests or scoped documented static proof. | NOT_RUN |
| T02 | Every new implementation acceptance ID mapped to test or actual evidence artifact. | NOT_RUN |
| T03 | Original v3.1.3 tests and traceability preserved; no weakened assertions/hidden failures. | NOT_RUN |
| T04 | All affected entrypoints/outputs/permission/legacy/platform variants covered. | NOT_RUN |
| T05 | Actual targeted suite results include counts, skips, platform, command and exact source. | NOT_RUN |
| T06 | No live markers, database connections, private data, real workload or external calls. | NOT_RUN |
| T07 | Traceability integrity machine-checked; no duplicate/missing IDs. | NOT_RUN |
| T08 | Any skipped or blocked test has specific reason and planned independent validation. | NOT_RUN |
| T09 | Status ledger distinguishes planned, executed, pass/fail and scanner states. | NOT_RUN |
| T10 | No P0/P1/P2 open from targeted review. | NOT_RUN |

## 15 — Version, operator/security contract and historical integrity

| ID | Criterion | Initial status |
|---|---|---|
| D01 | Version project/package/CLI/launcher/Web set consistently to approved target. | NOT_RUN |
| D02 | Current README/status pointer clearly differentiates candidate from historical freeze. | NOT_RUN |
| D03 | Historical v3.1.3 reports/ledger/pack hashes preserved. | NOT_RUN |
| D04 | Security and operator docs match actual auth/TLS/Agent/CSV/publication/budget behavior. | NOT_RUN |
| D05 | Compatibility/config migration instructions conservative, no real config changed. | NOT_RUN |
| D06 | New packet byte hashes and line-ending contract verified on both authoritative and intended checkout. | NOT_RUN |
| D07 | Output scheme and legacy behavior documented accurately; no hidden migration. | NOT_RUN |
| D08 | Help/version and docs commands verified without DB connection. | NOT_RUN |
| D09 | D-01 reconciled in new current ledger and no false release approval claimed. | NOT_RUN |

## 16 — Complete offline independent re-audit

| ID | Criterion | Initial status |
|---|---|---|
| O01 | Isolated candidate inventory, exact hashes, platform and dependency state recorded. | NOT_RUN |
| O02 | Compile/import/help/version/dry-run pass with no driver connection. | NOT_RUN |
| O03 | Full actual fixed self-test and independent offline suite green, no invalid skip/xfail. | NOT_RUN |
| O04 | SQL scope, TLS, Agent, proof, lifecycle and mode boundaries independently reviewed. | NOT_RUN |
| O05 | Authentication/session/route/containment and platform-specific file controls reviewed. | NOT_RUN |
| O06 | Comparison resources, guarded worker, cache and failure cleanup challenged. | NOT_RUN |
| O07 | CSV/header and publication proof/privacy/counters/atomicity reviewed with synthetic cases. | NOT_RUN |
| O08 | Comparison evidence, absence, history and full export reconciliation independently challenged. | NOT_RUN |
| O09 | No private files/roots/logs accidentally created or secret values emitted. | NOT_RUN |
| O10 | All 12 finding dispositions backed by red/green or independent source evidence; no open P0/P1/P2. | NOT_RUN |
| O11 | All prior protected historical hashes unchanged; pack integrity confirmed. | NOT_RUN |
| O12 | Actual candidate manifest and retest scope recorded; no DB or external scan during this gate. | NOT_RUN |

## 17 — Exact candidate Git and Windows offline CI

| ID | Criterion | Initial status |
|---|---|---|
| W01 | Git action expressly authorized, target branch scoped and exact candidate commit/tree recorded. | NOT_RUN |
| W02 | Candidate influence manifest matches tested commit; ancestry/clean state documented. | NOT_RUN |
| W03 | Actual exact-SHA Windows CI job success with counts, subtests, skips and runner log URL. | NOT_RUN |
| W04 | Actual installed metadata and no-live runner/import checks pass; no evidence roots. | NOT_RUN |
| W05 | Windows containment/reparse, authentication and worker resource regressions corroborated. | NOT_RUN |
| W06 | Immutable pack checksums/line endings verified and historical files unchanged. | NOT_RUN |
| W07 | No private Git contents, workflow secrets or automatic live scan/action introduced. | NOT_RUN |
| W08 | Owner acceptance of exact offline checkpoint recorded; blocked if any required unsupported test. | NOT_RUN |
| W09 | All material changes after checkpoint trigger retest; merge/tag/release not implied. | NOT_RUN |

## 18 — Daybreak scan reconciliation and candidate closure

| ID | Criterion | Initial status |
|---|---|---|
| Y01 | Baseline nine findings, canonical IDs, severity and exact revision retained unchanged. | NOT_RUN |
| Y02 | Owner authorizes candidate scan and target revision without automatic paid action. | NOT_RUN |
| Y03 | Candidate scan references repository and exact SHA accepted in 17. | NOT_RUN |
| Y04 | Scan actually completed, all pages/details read; run/output IDs and warnings recorded. | NOT_RUN |
| Y05 | Every original finding independently mapped to candidate fix, tests and current scan evidence. | NOT_RUN |
| Y06 | Any re-observed/new P0/P1/P2 remains open and blocks unconditional release. | NOT_RUN |
| Y07 | No finding status modified without explicit authorization and verified readback. | NOT_RUN |
| Y08 | Static scan versus independent execution evidence accurately distinguished. | NOT_RUN |
| Y09 | Exact candidate gate accepted by owner before DB1 re-entry; unavailable scan marked BLOCKED. | NOT_RUN |

## 19 — Separately authorized DB1 bounded validation

| ID | Criterion | Initial status |
|---|---|---|
| V01 | Separate DB1 owner authorization, exact alias/mapping, candidate and each approved operation recorded privately. | NOT_RUN |
| V02 | Verified dedicated reader and TLS/certificate prerequisites; no reused historical exception. | NOT_RUN |
| V03 | Exactly DB1 scope and system Agent default disabled or separately authorized. | NOT_RUN |
| V04 | Dry-run/identity stage approval and actual safe capability evidence verified. | NOT_RUN |
| V05 | Metadata bounded run completed and reviewed; manifests/checksums verified. | NOT_RUN |
| V06 | Metadata+logic bounded run completed and reviewed, no unauthorized Agent/other DB read. | NOT_RUN |
| V07 | Safe-profile bounded run completed and reviewed with proof skips and truthful limitations. | NOT_RUN |
| V08 | Actual lifecycle/query/row/time bounds and cleanup documented; no full-readonly or mutation. | NOT_RUN |
| V09 | Private evidence preserved and no Git publication; sanitized summary and owner acceptance recorded. | NOT_RUN |
| V10 | No P0/P1/P2, no unapproved operation; DB2 not started. | NOT_RUN |

## 20 — Separately authorized DB2 bounded validation

| ID | Criterion | Initial status |
|---|---|---|
| Z01 | Actual separate DB2 authorization, alias/mapping, operations and candidate recorded privately. | NOT_RUN |
| Z02 | Verified least-privilege reader and authenticated TLS; no historical exception inherited. | NOT_RUN |
| Z03 | Only DB2 allowlisted, Agent off absent separate approval; no combined DB access. | NOT_RUN |
| Z04 | Dry-run and authorized identity/capability checks verified. | NOT_RUN |
| Z05 | Metadata gate actual run and review with manifest/checksums. | NOT_RUN |
| Z06 | Metadata+logic gate actual run and review with bounded metadata scope. | NOT_RUN |
| Z07 | Safe-profile bounded actual run and review with read proof and field availability. | NOT_RUN |
| Z08 | Lifecycle, errors, scope/limits and cleanup recorded; no mutation/full-readonly. | NOT_RUN |
| Z09 | Verified DB2 evidence immutable/private and distinct source from DB1; no publication. | NOT_RUN |
| Z10 | Owner accepts DB2 gate and limitations; no comparison or export automatically started. | NOT_RUN |

## 21 — Owner-approved real offline comparison and history

| ID | Criterion | Initial status |
|---|---|---|
| K01 | Owner authorizes specific distinct DB1 and DB2 verified sources and private comparison. | NOT_RUN |
| K02 | Actual source identities distinct, school mapping confirmed privately, manifests/checksums verified. | NOT_RUN |
| K03 | Real offline comparison completed within approved resource limits with actual measured envelope. | NOT_RUN |
| K04 | Positive observed structural differences and supported equality reviewed; unknown absence conservative. | NOT_RUN |
| K05 | Rejected/partial/missing/incompatible data has no false delta or absence proof. | NOT_RUN |
| K06 | Definition/metric/source pair semantics and category/row/field totals independently reconciled. | NOT_RUN |
| K07 | Filter/pagination/JSON/CSV/HTML outputs agree with results; private no-publication scope. | NOT_RUN |
| K08 | Separately authorized real same-source history/mixed 3-run gate exercised or BLOCKED explicitly. | NOT_RUN |
| K09 | Source bytes unchanged, temp cleanup and auth/cache ownership verified. | NOT_RUN |
| K10 | No DB connection; owner accepts actual cross-school and history evidence. | NOT_RUN |

## 22 — Guarded private export and regeneration smoke

| ID | Criterion | Initial status |
|---|---|---|
| U01 | Owner authorizes exact two verified private source runs, operations and destination. | NOT_RUN |
| U02 | Separate regenerated reports for DB1 and DB2 reviewed; no original modification. | NOT_RUN |
| U03 | Guarded private derivatives for each approved source created and independently audited. | NOT_RUN |
| U04 | Actual manifest/checksum/path inventory and source integrity verified. | NOT_RUN |
| U05 | CSV headers/cells safe, Unknown native values masked/omitted, reviewed publication proof enforced. | NOT_RUN |
| U06 | Samples excluded/masked, sensitivity priority and no uncontracted private content. | NOT_RUN |
| U07 | Counters/provenance/lifecycle and human-review requirement correct. | NOT_RUN |
| U08 | Atomic failure/existing-destination preservation and secure cleanup verified. | NOT_RUN |
| U09 | Four policy pairs synthetic contract evidence remains green; actual private validation only authorized pairs. | NOT_RUN |
| U10 | No Git publication, DB connection, external upload, real sensitive output in shared report. | NOT_RUN |
| U11 | Owner accepts sanitized evidence and any stated limitations. | NOT_RUN |

## 23 — Final fine-comb, post-merge and qualified freeze

| ID | Criterion | Initial status |
|---|---|---|
| G01 | All acceptance IDs have real evidence/status and no concealed exception. | NOT_RUN |
| G02 | Nine Daybreak findings and three independent findings individually reconciled on exact candidate. | NOT_RUN |
| G03 | No open P0/P1/P2 and no new unresolved substantive issue from independent final review. | NOT_RUN |
| G04 | Exact candidate/merged SHA and tree, actual Windows CI and Daybreak scan evidence aligned. | NOT_RUN |
| G05 | Separate verified DB1 and DB2 owner approvals, least privilege, TLS and bounded modes evidenced. | NOT_RUN |
| G06 | Actual distinct-source comparison, same-source history, export/regeneration evidence reviewed. | NOT_RUN |
| G07 | All source and historical pack/report hashes preserved; no private files committed. | NOT_RUN |
| G08 | Version/docs current status accurate, no legacy upgrade or unsafe behavior. | NOT_RUN |
| G09 | Owner decision explicitly recorded; risk exception cannot be unconditional PASS. | NOT_RUN |
| G10 | Git merge/tag/release/deploy separate authorization; final main verified after authorized merge. | NOT_RUN |
| G11 | HOLD/BLOCKED if any mandatory item lacks evidence; final verdict and retest plan truthful. | NOT_RUN |
