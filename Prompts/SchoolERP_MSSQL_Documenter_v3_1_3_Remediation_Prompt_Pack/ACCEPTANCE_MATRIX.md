# v3.1.3 mandatory acceptance matrix

**156 mandatory acceptance criteria**, all initially NOT RUN. This matrix is immutable pack specification; copy to the current implementation ledger and record individual statuses plus actual evidence. A finding ID includes a hyphen (B-01 etc.); baseline acceptance B01 does not. PASS requires actual source/test/CI/live/smoke evidence as applicable. FAIL, BLOCKED, NOT RUN or unresolved P0/P1/P2 prevents freeze; no blanket PASS, waivers or fabricated proof. Read EVIDENCE_AND_RETEST_POLICY.md for evidence levels and invalidation. The gate owner is the applicable numbered prompt; preceding and dependent gates must also remain accepted.

| ID | Prompt | Mandatory acceptance criterion | Initial status |
|---|---|---|---|
| B01 | 01 | Current real repo/branch/SHA, audited reference and ancestry/dirty state verified without Git writes; moved baseline reconciled. | NOT RUN |
| B02 | 01 | Complete pack/master/protected scope/source audit and relevant AGENTS/current project docs read; authority and prior historical claims distinguished. | NOT RUN |
| B03 | 01 | All five findings mapped to actual owning files, call sites, tests and risks; changed/new issues disclosed. | NOT RUN |
| B04 | 01 | Bounded implementation/checkpoint order, owner authorization boundaries and no-live/no-publication plan documented. | NOT RUN |
| B05 | 01 | Initial individual ledger and review/stop plan produced; no unsupported PASS or application changes. | NOT RUN |
| B06 | 02 | Pinned accepted start and tracked corpus/blob inventory/delta/versions verified; historical packs/reports and checksum integrity preserved. | NOT RUN |
| B07 | 02 | Clean isolated offline baseline established, no real settings/runtime evidence used or deleted; source/worktree preserved. | NOT RUN |
| B08 | 02 | Actual registered SQL and driver-entry/guard inventory reviewed; no database or external operational query attempted. | NOT RUN |
| B09 | 02 | Baseline compile/import/help/dry-run and full regression commands/results captured or exact dependency/runner gaps disclosed; no green claim for unrun check. | NOT RUN |
| B10 | 02 | Both B-01 red cases and B-02 red canary reproduction attempted on pinned baseline synthetic inputs; actual red or justified evidence of pre-existing fix/nonreproduction recorded. | NOT RUN |
| B11 | 02 | B-03 distinct DB, B-04 actual object-level failure and B-05 literal-hash red regressions attempted; actual results/gaps captured, no fabricated red. | NOT RUN |
| B12 | 02 | Prior acceptance IDs mapped, scope and evidence/fingerprint/authorization ledger established; exact next step accepted. | NOT RUN |
| S01 | 03 | All runtime user-data entry points mapped to proof context, read kind, selected/filter/order/join fields, mode bounds and final guarded cursor. | NOT RUN |
| S02 | 03 | Authoritative root exists uniquely; missing root not fabricated; mismatched object ID/name/type, case ambiguity and absent projection proof denied. | NOT RUN |
| S03 | 03 | Transitive view to computed expression to UDF to outside DB/provider path denied with sanitized reason before driver attempt. | NOT RUN |
| S04 | 03 | Nested view/UDF/synonym/CLR/opaque dependencies and relevant computed expressions traversed or conservatively denied. | NOT RUN |
| S05 | 03 | Direct safe physical table projection still permitted under mode/proof with exact selected columns; unsafe/unproved projection or ORDER BY/filter/join denied, no SELECT * bypass. | NOT RUN |
| S06 | 03 | Local-only transitive computed path with complete proof allowed or documented safe conservative exclusion required by actual unavailable evidence; no blanket rejection of demonstrably safe direct reads. | NOT RUN |
| S07 | 03 | Stable object/column ID/minor-ID/collation-aware evidence used; unresolved source/target/attribution or same-name ambiguous identities fail closed. | NOT RUN |
| S08 | 03 | Positive catalogue visibility/completeness proven or unknown/inaccessible/unsupported safely denied; existing RLS/external/opaque safety retained. | NOT RUN |
| S09 | 03 | Cycle/budget/cache proof contexts safe for different projections and no infinite loop; decision reason/evidence/path redacted and truthful. | NOT RUN |
| S10 | 03 | Samples, exact counts, profiles, distributions, relationships/orphans and all alternative helper/public paths enforce denial before driver calls in both data modes. | NOT RUN |
| S11 | 03 | Metadata and metadata+logic no user-data scans; configured DB allowlist, SELECT guard, cleanup and hard bounds preserved. | NOT RUN |
| S12 | 03 | Permanent integrated red-to-green negative driver-call and positive safe-read regressions plus prior safety tests pass. | NOT RUN |
| P01 | 04 | Positive allowed artifact/field and derivation data-flow documented; unsupported/unproved representations omitted or rejected; no raw publication mode. | NOT RUN |
| P02 | 04 | Actual malformed unknown int/date profile value (extrema and distribution) cannot survive default export; synthetic canary absent in all emitted bytes/decoded artifacts. | NOT RUN |
| P03 | 04 | Independent verifier validates actual staged typed value content, rejects semantically tampered artifacts even if policy/checksums recomputed. | NOT RUN |
| P04 | 04 | Type/identity/classification/semantic provenance version coherent; mismatched, missing, ambiguous, conflicting or legacy unproved typed values withheld or rejected. | NOT RUN |
| P05 | 04 | Canonical numeric and temporal lexical/range/finite/precision validation; invalid calendar/range/exponent/NaN/Infinity/oversize cannot pass numeric/date labels. | NOT RUN |
| P06 | 04 | Correct valid zero/false/negative/null/blank/Decimal and supported temporal precision; no exact-value float loss and no double formula neutralization. | NOT RUN |
| P07 | 04 | Sensitive/credential/binary and valid reviewed override precedence preserved; unknown/unvalidated labels cannot bypass protection. | NOT RUN |
| P08 | 04 | CSV/schema/row/duplicate path/header/width checks and spreadsheet formula handling validated before and after representation escaping. | NOT RUN |
| P09 | 04 | Source run admissibility: lifecycle/manifest actual inventory, version and checksums verified; corrupt/stale/missing/unexpected records and unproved source rejected safely. | NOT RUN |
| P10 | 04 | Path/symlink/junction/reparse and source containment, duplicate normalized identity and stale/incomplete run protections preserved. | NOT RUN |
| P11 | 04 | All four synthetic sample/profile policy pairs verified across actual structured and derived outputs; masked-only transforms every nonempty cell and aggregate-only withholds every value label. | NOT RUN |
| P12 | 04 | Source hashes before/after unchanged, staged audit/copy failure leaves no new final publishable target, existing destination safe, valid output durable across process exit. | NOT RUN |
| P13 | 04 | Actual policy/schema version, per-artifact omission/transformation counts, privacy review required, source and staging verification evidence truthful and no absolute anonymization claim. | NOT RUN |
| P14 | 04 | Permanent integration tests reproduce malformed source, valid typed cases, tamper and failure/containment; no real evidence/publication. | NOT RUN |
| E01 | 05 | Explicit actual category/query/stage/status/feature/error mapping; no fragile substring-only alias or unrelated category contamination. | NOT RUN |
| E02 | 05 | ERROR_RECORDED actual object-level column_profile failure within stage PASS/warning cannot become complete metric availability. | NOT RUN |
| E03 | 05 | Versioned category/identity/row/field evidence state and reason/provenance emitted, parsed and preserved in comparison. | NOT RUN |
| E04 | 05 | Positive observed identities and successful fields retained when other metrics failed/skipped; truthful partial coverage. | NOT RUN |
| E05 | 05 | Missing/invalid schema, duplicate keys, missing artifacts, legacy header-only distinguished from genuinely queried complete empty. | NOT RUN |
| E06 | 05 | Mode/size/type/safety/permission/error/unsupported/unavailable states and null/zero/false/blank/not applicable distinguished. | NOT RUN |
| E07 | 05 | Pair field comparisons, deltas and status use compatible available metrics only; exact vs estimate, masking, units, population/mode and extrema semantics handled. | NOT RUN |
| E08 | 05 | No unsupported absence/change/unchanged or timeline event from unavailable/failed fields; diagnostic state changes distinguished. | NOT RUN |
| E09 | 05 | Lifecycle operation completion and evidence completeness remain distinct; old cancellation/partial/failed export protections intact. | NOT RUN |
| E10 | 05 | Producer-to-loader/comparison/UI/CLI and JSON/CSV/HTML fixture tests reconcile row/pair/field/category counts and filter/pagination; no source mutation. | NOT RUN |
| E11 | 05 | Legacy/incomplete evidence read conservatively without in-place upgrades; producer/reader compatibility documented. | NOT RUN |
| C01 | 06 | Versioned sanitized source identity separated from principal/visibility/coverage and category/field compatibility; no secret or raw login/host disclosure. | NOT RUN |
| C02 | 06 | Different DB names or same-name separate server cases distinguished by positive evidence or explicit unknown; no guessed chronology or assumed school mapping. | NOT RUN |
| C03 | 06 | Effective permissions/visibility evidence represented conservatively; same SID/DB name alone is not compatible completeness. | NOT RUN |
| C04 | 06 | Logical structural identity matching across DBs unambiguous and collation/case collisions unresolved; never reuse object IDs across servers as logical identity. | NOT RUN |
| C05 | 06 | Distinct-source commonly observed compatible schema fields compare CHANGED or UNCHANGED truthfully (original B-03 reproduced green). | NOT RUN |
| C06 | 06 | One-side presence with positive comparable missing-side coverage and valid identity supports source-relative structural difference, not causal history. | NOT RUN |
| C07 | 06 | One-side presence under partial/unknown/unproved/mode-limited coverage remains observed presence with unknown absence; no false ADDED/REMOVED. | NOT RUN |
| C08 | 06 | Same-source changed visibility cannot silently look like disappearance; compatible positively observed fields remain useful when other scope differs. | NOT RUN |
| C09 | 06 | Field/metric deltas only compatible actual observations, no unsupported numeric deltas/false definition equality or business equivalence. | NOT RUN |
| C10 | 06 | Two and three-run pair-specific statuses; same-source valid timeline/reversion retained, mixed-source temporal events not fabricated. | NOT RUN |
| C11 | 06 | Category status and summary accurately reflect pair/field evidence and observed vs unknown coverage; no blanket NOT_COMPARABLE or fake complete summary. | NOT RUN |
| C12 | 06 | Legacy/mixed-mode/local-vs-export omitted fields treated conservatively; no in-place edits or silent reclassification. | NOT RUN |
| C13 | 06 | CLI/Web/API, filter/pagination and JSON/CSV/static HTML export counts/status/reasons preserved and reconciled, no implicit export. | NOT RUN |
| C14 | 06 | Producer-to-comparison cross-source, same-source and mixed three-run synthetic tests pass; no connection or canonical artifact mutation. | NOT RUN |
| H01 | 07 | All relevant definition hash producers/consumers identified; versioned digest scheme and representation provenance clear. | NOT RUN |
| H02 | 07 | Original literal case/whitespace difference produces distinct reliable fingerprint; status/diff coherent. | NOT RUN |
| H03 | 07 | Quoted/bracket identifiers, escaped delimiters and Unicode preserved; scheme deterministic and no lossy meaning-bearing normalization. | NOT RUN |
| H04 | 07 | Exact textual change vs formatting and semantic behavior distinguished; documented encoding/line-end policy, no semantic equivalence overclaim. | NOT RUN |
| H05 | 07 | Missing/encrypted/inaccessible/empty/invalid hash proof safely unavailable; no fabricated equality. | NOT RUN |
| H06 | 07 | Legacy normalized vs new/different scheme conservative; no rehash from redacted text as authoritative or historical edits. | NOT RUN |
| H07 | 07 | Sanitized text/redaction separate from captured fingerprint; no raw SQL/secret publication; redacted diff or contradiction status accurately explained. | NOT RUN |
| H08 | 07 | Views/procedures/functions/triggers producer and two/three-run comparison/export integration tests verify scheme, filters, status/diff and no unsupported timeline. | NOT RUN |
| H09 | 07 | No discovered SQL executed; previous definition diff/privacy tests and local canonical evidence protection retained. | NOT RUN |
| I01 | 08 | Actual CLI/Web/launcher/compatibility entry points and driver guard/allowlist audited; no bypass/new arbitrary capability. | NOT RUN |
| I02 | 08 | End-to-end synthetic producer, persistence, loader, compare and publication cases exercise actual boundaries and expected denials/positive results. | NOT RUN |
| I03 | 08 | Versioned contract compatibility table for all new schemas and old/unknown/invalid/source-export combinations; no legacy mutation or unsupported claim. | NOT RUN |
| I04 | 08 | Prior A-03 masked-only/exclude/aggregate-only privacy and A-05 native extrema/precision/bounds preserved. | NOT RUN |
| I05 | 08 | Prior A-06 allowlist, A-07 lifecycle and A-08 cleanup independent rollback/close/primary error, cancellation/lazy roots preserved. | NOT RUN |
| I06 | 08 | Cross-school vs history and partial field evidence reflected across UI/CLI/exports; summary/filter/page counts align. | NOT RUN |
| I07 | 08 | Publication-specific vs local reports, source/stage admission and atomic destination/containment preserved; independent verifier tested. | NOT RUN |
| I08 | 08 | Source hashes before/after, no DB/network/external SQL or implicit default runtime roots during offline integration. | NOT RUN |
| I09 | 08 | No scope creep/new unapproved dependency; all discovered material integration issues resolved or blocked with re-entry. | NOT RUN |
| T01 | 09 | Every new mandatory offline finding ID linked to actual permanent executable test or appropriate review evidence; no invented names. | NOT RUN |
| T02 | 09 | Red-to-green provenance for all five baseline findings documented with actual results or honest nonreproduction reason. | NOT RUN |
| T03 | 09 | Negative actual production caller/proof and stage verifier tests confirm no affected driver call/no final publishable destination. | NOT RUN |
| T04 | 09 | Positive safe physical read, valid typed value, observed cross-source, compatible fields and genuine changed definition tests pass. | NOT RUN |
| T05 | 09 | Full synthetic regression catalogue covered by named deterministic tests, including legacy/partial/three-run/manifest/tamper cases. | NOT RUN |
| T06 | 09 | Historical tests retained and strengthened; no unjustified skip/xfail/removal/weakened assertions or fake results. | NOT RUN |
| T07 | 09 | Actual focused runner commands, exit codes, results and traceability completeness check pass; offline temporary fixtures only. | NOT RUN |
| T08 | 09 | Prior reopened IDs and protected source/test scope mapped; no new unresolved material issue; no raw/private artifacts. | NOT RUN |
| M01 | 10 | Product/package version convention and runtime/install/metadata/help labels aligned for authorized v3.1.3 target; historical version facts preserved. | NOT RUN |
| M02 | 10 | Current sanitized remediation report and supersession of historical status accurate, no premature freeze; actual acceptance and evidence status. | NOT RUN |
| M03 | 10 | README/operator guide/safety/output/help/docs reflect computed read proof, typed publication criteria and explicit private/publication separation. | NOT RUN |
| M04 | 10 | Docs correctly distinguish source identity/coverage/observed fields, cross-school vs history, partial/unknown availability and definition hash scheme. | NOT RUN |
| M05 | 10 | Legacy compatibility and actual command/mode/authorization/limits documented; no missing or misleading status, no full-readonly live or unsafe publication claim. | NOT RUN |
| M06 | 10 | Historical packs/reports/checksums unchanged, active v3.1.3 pack integrity and prompt sequence correct. | NOT RUN |
| M07 | 10 | Focused version/help/docs/config tests and scope diff pass; no hidden semantic changes in doc-only step. | NOT RUN |
| O01 | 11 | Fresh complete offline pytest suite, compile/import/help/dry-run, fixed-argv self-test and dependency sanity pass in controlled candidate environment; actual results and skips disclosed. | NOT RUN |
| O02 | 11 | All registered SQL and dynamic execution paths use final guard; no external/discovered/admin/mutation action; B-01 proof independently challenged. | NOT RUN |
| O03 | 11 | Configured DB allowlist, single connection/timeout/cleanup, mode bounds, cancellation and no runtime evidence roots/ODBC calls independently verified. | NOT RUN |
| O04 | 11 | All actual publication representation paths and typed admission/source integrity/independent verifier adversarial synthetic canaries pass; no real artifact publication. | NOT RUN |
| O05 | 11 | Path containment/reparse/junction/failure atomicity and durable export, source preservation, Web local-only/origin/CSRF/action and safe renderers independently audited. | NOT RUN |
| O06 | 11 | Cross-source/partial/definition contract independent fixtures including genuine positive and negative outcomes, legacy, filters and exports pass. | NOT RUN |
| O07 | 11 | Tracked/staged paths/corpus scanned for secrets/DB/runtime artifacts, historical/New pack hashes verified; limitations disclosed, no raw secret values. | NOT RUN |
| O08 | 11 | Actual baseline-to-candidate inventory/diff, owning source and public entry point semantic review, source/workflow/contract fingerprint captured. | NOT RUN |
| O09 | 11 | Each prior current mandatory offline ID reconciled; no open P0/P1/P2 or failed gate; limitations and re-entry plan recorded if any. | NOT RUN |
| O10 | 11 | No unauthorized writes/source mutation/DB or operational network connections, actual report and candidate evidence ready for Windows CI. | NOT RUN |
| W01 | 12 | Owner-approved branch/checkpoint/push scope or existing candidate, exact SHA and tree identity verified; no unrelated files/history rewrite. | NOT RUN |
| W02 | 12 | Actual Windows Python 3.11 workflow configured for full offline suite, compile/import, clean roots and no live settings/artifacts. | NOT RUN |
| W03 | 12 | Exact candidate SHA checked out per real run/job log; conclusion successful, required steps complete. | NOT RUN |
| W04 | 12 | Full CI test/subtest counts, actual skips/results/dependencies and Windows path coverage verified; no badge-only or stale CI claim. | NOT RUN |
| W05 | 12 | Any failure/change invalidated and re-run through relevant offline + new exact SHA CI; final documentation-only delta handling truthful. | NOT RUN |
| W06 | 12 | Sanitized candidate fingerprint, run/job URLs/IDs and scope ledger accepted before DB1 authorization; no live DB yet. | NOT RUN |
| V01 | 13 | Fresh explicit one-target DB1 authorization covers actual candidate, identity, mode limits, private local outputs, safe window and least privilege; no implicit DB2 approval. | NOT RUN |
| V02 | 13 | Exact unchanged green candidate and offline preflight verified, fixed approved identity/capability result matches configured DB1; cleanup and no unexpected target. | NOT RUN |
| V03 | 13 | Actual authorized DB1 metadata run verifies expected mode-aware stage/terminal status, no user-data scans, no discovered/external execution; manifest/checksums checked. | NOT RUN |
| V04 | 13 | Actual authorized DB1 metadata+logic run, new definition/identity/availability provenance and integrity verified, no user-data scans/discovered/external execution. | NOT RUN |
| V05 | 13 | Separate bounded DB1 safe-profile mode acceptance and actual run; read-safety denials before affected data calls, valid bounded projections and truthful field evidence; no unsafe probes or full-readonly. | NOT RUN |
| V06 | 13 | DB1 all artifacts private, actual file inventories/checksums and privacy audit independently verified, status and any contained warnings accepted without waiving mandatory proof. | NOT RUN |
| V07 | 13 | DB1 lifecycle and connection cleanup, configured bounds/safe window, sanitized observed/denied/partial counts recorded; no DB mutation or unapproved target/data access. | NOT RUN |
| V08 | 13 | DB1 source digests/private approved snapshot provenance for next offline gates; prior historical and DB2 evidence untouched; no real publication. | NOT RUN |
| V09 | 14 | Fresh separate DB2 approval for exact candidate, actual identity, mode limits, private destinations, safe window and least privilege (no inherited DB1 approval). | NOT RUN |
| V10 | 14 | Unchanged green candidate and DB2 offline preflight/fixed identity capability verifies actual target independent of DB1, protected cleanup. | NOT RUN |
| V11 | 14 | Actual authorized DB2 metadata run verifies expected stage/terminal/warning/mode status, no user-data scans/discovered/external action; manifest/checksum audit. | NOT RUN |
| V12 | 14 | Actual authorized DB2 metadata+logic run verifies definition scheme/identity/availability provenance and integrity, no user-data scans/discovered/external action. | NOT RUN |
| V13 | 14 | Separately authorized bounded DB2 safe-profile run verifies allowed physical projection and denied unsafe/unproved paths, partial metric evidence, no full-readonly/unsafe probing. | NOT RUN |
| V14 | 14 | DB2 manifest/checksum file inventories/private privacy audit independently verified; contained warning acceptance only where mandatory proof intact. | NOT RUN |
| V15 | 14 | DB2 actual sanitized lifecycle/connection cleanup, limits and observed/partial coverage, no external or unapproved data access/mutation. | NOT RUN |
| V16 | 14 | DB2 source digests and DB1 preservation verified for approved offline snapshots; no DB1 reconnect, shared mutable evidence or publication. | NOT RUN |
| Q01 | 15 | Owner-approved offline local use of verified distinct DB1/DB2 real snapshots, school alias mapping known privately, exact candidate/source provenance and source digests checked. | NOT RUN |
| Q02 | 15 | Actual offline cross-school metadata+logic comparison executed on distinct verified sources (not same-DB history or synthetic substitute); no ODBC/network access. | NOT RUN |
| Q03 | 15 | Useful both-observed structural comparison verified against actual local sources; no blanket NOT_COMPARABLE solely due to database-name mismatch, no fabricated changes. | NOT RUN |
| Q04 | 15 | One-side presence and positive/unknown absence decisions accurately reflect actual coverage; real rare-case absence disclosed with synthetic coverage, no unproved additions/removals. | NOT RUN |
| Q05 | 15 | Approved safe-profile snapshots verify field/metric compatibility, partial evidence and no unsupported numeric delta; definitions scheme available only when proved. | NOT RUN |
| Q06 | 15 | No cross-source chronology/reversion/causal or business equivalence claim; mixed-mode/legacy/export limits explicit. | NOT RUN |
| Q07 | 15 | Actual categories/row/pair/field/filter/page totals and Web/CLI evidence reasons reconcile; explicit private JSON/CSV/static HTML exports safe and complete per contract. | NOT RUN |
| Q08 | 15 | In-memory comparison creates no implicit output, approved export contained/private and source inventories/hashes unchanged; no original evidence edited/merged. | NOT RUN |
| Q09 | 15 | Sanitized real smoke record with useful observed results and limits, no raw DB evidence or Git publication; any failure blocks. | NOT RUN |
| U01 | 16 | Approved private real input sources and local derivative scope pinned, actual manifest/inventory/digests/admission checked; database connection hard blocked. | NOT RUN |
| U02 | 16 | Synthetic all four publication policy pairs and malformed typed/source integrity/tamper/atomic/reparse cases retested successfully. | NOT RUN |
| U03 | 16 | Actual private DB1 exclude+aggregate_only and exclude+mask_unknown_text derivatives independently verified, source integrity and no raw samples/publication. | NOT RUN |
| U04 | 16 | Actual private DB2 equivalent two derivatives independently verified with same contract, source intact and no public publication. | NOT RUN |
| U05 | 16 | All four real derivative file/checksum/policy/omission counts, typed value admission and independent actual bytes audit/durable readability pass; human review required. | NOT RUN |
| U06 | 16 | Actual approved offline versioned report regeneration with no DB, no overwrite, hashes/manifest and honest legacy/source limitations. | NOT RUN |
| U07 | 16 | Actual compatible real same-source two-run history checks and required compatible three-run same-source series; no fabricated events or substituted synthetic evidence, absent proof blocks. | NOT RUN |
| U08 | 16 | Actual pair/field/timeline/metrics/definition/filter/pagination and explicit private JSON/CSV/static HTML comparison export evidence reconciles; uncertain outcomes truthful. | NOT RUN |
| U09 | 16 | Before/after source hashes unchanged, no implicit default roots, no DB connection/unauthorized Git/data publication; limitations reported and prior cross-school evidence preserved. | NOT RUN |
| F01 | 17 | Independent exact final SHA/branch/ancestry/tracked inventory and full baseline-to-final changed path review; mechanical vs semantic scope disclosed. | NOT RUN |
| F02 | 17 | All B-01-B-05 closed with independent source/actual regression evidence, protected prior areas verified; no unresolved P0/P1/P2 within reviewed scope. | NOT RUN |
| F03 | 17 | All commit/checkpoint scopes, authorizations, traceability and CI evidence reconciled; no hidden product changes or historical rewrite. | NOT RUN |
| F04 | 17 | Fresh full offline suite/help/import/dry-run/self-test/SQL security and actual exact-final-SHA Windows CI all pass; no stale/circular future SHA claim. | NOT RUN |
| F05 | 17 | Both separately authorized DB1/DB2 live mode gates and private integrity evidence valid for final source/contract; limitations and warnings honestly accepted only as allowed. | NOT RUN |
| F06 | 17 | Actual distinct DB1-vs-DB2 offline comparison (useful observed fields and honest absence) and actual export/regeneration/same-source history smokes verified for final candidate. | NOT RUN |
| F07 | 17 | Tracked/staged secret/runtime/artifact/privacy/path scan, no unauthorized data/Git/DB action or source mutation; human review/publication separation clear. | NOT RUN |
| F08 | 17 | Product/package version, docs, compatibility contracts, historical/new prompt integrity and exact run evidence aligned. | NOT RUN |
| F09 | 17 | All 156 mandatory current IDs independently reconciled individually PASS; historical criteria reopened reconciled and residual lower-priority risks accepted without waiving proof. | NOT RUN |
| F10 | 17 | Truthful READY or NOT READY TO FREEZE verdict, exact blockers/retest if any; no merge/tag/release/deploy/publish authorization, STOP. | NOT RUN |
