# Synthetic regression catalogue (safe fixtures, not live SQL)

This catalogue specifies permanent regression cases and oracle behavior. Implement in the actual test framework and owning domain; do not paste discovered SQL, real configurations or actual values into fixtures. Never execute any SQL definition or external dependency. Driver mocked/hard blocked; temporary synthetic manifested outputs only. The original five red cases are based on the prior audit; revalidate exact baseline via Prompt 02. New positive cases must use actual production helper and/or caller, not a mock that returns the expected result.

## B-01 / S — data-read proof

| Case | Fixture and exercise | Required assertions |
|---|---|---|
| SR-01 original | Metadata-only graph: local view ID 10 -> table ID 20, projected column DerivedValue; computed expression at table column ID 2 -> function ID 30 -> unresolved other-db target. Invoke actual proof then actual sample plan. | Baseline allowed/enabled; candidate deny reason/path, plan disabled, zero affected driver executions |
| SR-02 original | Requested USER_TABLE absent from all catalogues, completeness flags true. | Missing root denied, no synthesized catalogue row |
| SR-03 | Exact table ID/name/type mismatch, duplicate ID/name, case-distinct names and mismatched projection identity. | Fail closed, redacted reason |
| SR-04 | Direct physical known column on table with unrelated unsafe computed column; separate projection/order/filter referencing computed/unknown field. | Safe direct projection allowed/guarded, unsafe/unproved denied, no SELECT * |
| SR-05 | View/UDF -> table expression -> local-only nested function with complete dependency proof; change edge to opaque/linked/external/CLR/RLS. | Positive proof allowed under bounds; unsupported paths before driver denied |
| SR-06 | Missing column/minor-ID attribution, metadata visibility unavailable, security predicate/external catalogue unavailable; cycle/budget and cache with different projection contexts. | Deny uncertainty, no prior positive cached across unproved context |
| SR-07 | Real caller paths (count, column profile, low-cardinality, samples, relationship/orphan) in safe-profile and full-readonly with synthetic unsafe object. | All affected driver mocks have zero calls; safe known valid projection only, metadata modes no data scans |
| SR-08 | Existing RLS catalogue correctness, local/remote synonyms, exact same-DB multipart, case matching, SQL guard and cleanup. | Prior safety regressions preserved |

## B-02 / P — type/manifest/representation safety

| Case | Fixture and exercise | Required assertions |
|---|---|---|
| PR-01 original | Actual profile fixture, unreviewed Unknown column asserted int; replace minimum_value with harmless synthetic canary text; create exclude+mask_unknown_text staged export. Use valid synthetic manifest/checksums where appropriate so value gate is actually exercised. | No canary survives, exporter rejects/omits/masks; independent verifier rejects malicious raw stage even if policy/counters/checksums recalculated |
| PR-02 | Same with date/invalid day/offset, malformed numeric/exponent, NaN/Infinity, excessive length/precision/range, type alias/semantic provenance absent. | Deny or withhold, no raw text or invalid value |
| PR-03 | Valid native forms: integers/bit zero/false, negative, precision-boundary Decimal, money, finite supported float, valid time/date/datetime2/datetimeoffset at supported precision, null vs blank. | Exact allowed representation, no loss from float conversion, proper formula neutralization and independently validated decoding, no unsafe drop of safe negative |
| PR-04 | Known-sensitive numeric/date, credential, binary, unknown/invalid/conflicting labels, invalid "reviewed" override, missing classification, duplicate headers/object keys and row widths. | Privacy wins, unproved type/override never raw; ambiguity denied or safe omission |
| PR-05 | Leading =/+/-/@, leading whitespace/control, quoted and already-escaped formula-like payload, Unicode; legitimate typed negative. | Safe output, no raw disallowed derivatives, no double neutralize |
| PR-06 | Actual producer/report derivative with synthetic canaries across samples, extrema, distribution and local HTML/Markdown/JSON; all four policy combinations. | exclude no sample payload; masked_only every nonempty cell transformed; aggregate_only no value labels; default valid reviewed/typed as allowed; entire file set/decoded derived contents checked |
| PR-07 | Altered source without checksum refresh, invalid/missing manifest, malformed hash, extra/missing/duplicate/escaped path, invalid lifecycle, link/junction/reparse, unsupported/legacy contract. | Source admission fails closed, no staging destination/partial publish |
| PR-08 | Tamper staged profile/derivative/policy; recompute manifest/checksum to simulate inconsistent semantic claims. | Independent verifier detects actual disallowed value/schema/path, not just checksum mismatch |
| PR-09 | Failed staging/copy, source modified during stage, duplicate/pre-existing target, process exit. | No newly publishable partial target, preserve existing/source bytes; valid output durable per policy |

## B-04 / E — identity vs metric evidence

| Case | Fixture | Required assertions |
|---|---|---|
| ER-01 original | COLUMN_PROFILE.csv with ERROR_RECORDED; producing stage column_profile PASS, run COMPLETED_WITH_WARNINGS, query_name actual column, impact object-level evidence unavailable. | Identity observed if catalogued; metric unknown/partial; no AVAILABLE_COMPLETE for failed metric |
| ER-02 | Good and skipped/failed columns in same category, null/zero vs unavailable, truncated/sensitivity-masked extrema. | Good field useful; no false change/delta for bad field |
| ER-03 | Queried valid empty vs header-only, legacy, missing/invalid artifact/schema, duplicate identifiers, unsupported/mode-disabled. | Explicit distinct state/provenance, no unproved absence |
| ER-04 | Mixed exact/estimate, mode limits, extrema semantics, units, omitted exports, partial relationship metrics. | Compatible only; unavailable metrics no delta/false unchanged |
| ER-05 | Producer -> persisted contract -> loader -> two/three runs -> filters/CSV/JSON/HTML. | Correct pair/field and summary totals; source unchanged; no implicit output |

## B-03 / C — cross-school structural comparison

| Case | Fixture | Required assertions |
|---|---|---|
| CR-01 original | DB1 vs DB2 differing source identity/visibility fingerprints, same logical object/column directly observed with changed type. | Observed CHANGED even with distinct source, pair reason and no temporal causality |
| CR-02 | Observed same field on both distinct sources, different permissions elsewhere. | Observed field UNCHANGED, no assertion full schema equivalent |
| CR-03 | One side only, missing side proves complete compatible category/identity and known mapping. | Proof-backed source-relative presence difference, not historical add/remove cause |
| CR-04 | One side only, missing side partial/limited/unknown/mode-skipped/legacy. | Observed one-side presence with unknown absence, no false ADDED/REMOVED |
| CR-05 | Same database/server alias but effective permission change, or different servers with same DB name, ambiguous identity/collation. | Conservative mapping/absence; no false timeline or equality |
| CR-06 | Same-source chronological complete cases, two/three run changes/reversion/unchanged and partial unknown. | Valid timeline retained; uncertainty suppresses unsupported events/deltas |
| CR-07 | Mixed-source three-run A/B/C, local vs export masked/deleted fields, legacy. | Pair-specific coverage and no cross-source timeline/reversion assumption |
| CR-08 | Actual producer/loader/UI/API/JSON/CSV/HTML coverage, filter and pagination. | Count sums reconcile; not all NOT_COMPARABLE solely due to different DB name; no DB or source mutation |

## B-05 / H — definitions

| Case | Fixture | Required assertions |
|---|---|---|
| HR-01 original | Synthetic literal contents 'Alpha  Beta' vs 'alpha beta' in captured definition text (never execute). | Baseline same hash + UNCHANGED/non-empty diff; new scheme distinguishes, CHANGED or truthful redaction note |
| HR-02 | Unicode/escaped quotes, quoted/bracket identifiers and meaningful whitespace/case. | No lossy normalization of meaning-bearing content |
| HR-03 | Exact same bytes, harmless formatting outside literal, line endings. | Document exact textual scheme, deterministic; formatting change not semantic/behavior claim |
| HR-04 | Encrypted/missing/empty/unknown, legacy normalized or malformed hash, sanitized text differs/withheld. | Not comparable or explicit diagnostic, no false equality or raw private text exposure |
| HR-05 | Actual view/proc/function/trigger producer fixture, two/three comparison and exports. | Scheme/provenance consistent, status/diff coherent, no unsupported timeline, no source mutation/code execution |

**Integrate:** all cases have actual test names/path, assertions and runner evidence mapped in V3_1_3_TEST_TRACEABILITY.md. Preserve historical tests; no real DB/samples and no public data publication.
