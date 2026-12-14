# v3.1.2 acceptance matrix

**113 mandatory acceptance criteria.** Every row starts NOT RUN. PASS requires actual source/test/CI/live evidence as applicable. Historical PASS is not current PASS. Record exact evidence and status in the implementation report. BLOCKED and FAIL prevent final freeze; explain NOT APPLICABLE only if explicitly approved and supported by the contract. Do not waive a mandatory safety or live gate.

| ID | Prompt | Acceptance criterion | Initial status |
|---|---|---|---|
| B01 | 02 | Actual HEAD, ancestry, branch, dirty state and inventory verified | NOT RUN |
| B02 | 01-02 | All packs, prior reports and actual source corpus reviewed; gaps disclosed | NOT RUN |
| B03 | 02 | Pack checksums verified and historical prompts preserved | NOT RUN |
| B04 | 02 | Offline baseline commands/results and pre-existing failures recorded | NOT RUN |
| B05 | 02 | No live settings, SQL connections or runtime evidence from baseline | NOT RUN |
| B06 | 02 | Eight findings mapped to actual source and reproducer plan; scope agreed | NOT RUN |
| S01 | 03 | Resolved local-only direct and transitive references allowed with proof | NOT RUN |
| S02 | 03 | Nested other DB / linked-server / pass-through dependencies denied | NOT RUN |
| S03 | 03 | Nested functions and synonym chains resolved or denied | NOT RUN |
| S04 | 03 | Opaque, inaccessible, ambiguous, missing intermediate evidence denied | NOT RUN |
| S05 | 03 | Cycles and traversal limits fail closed without infinite loop | NOT RUN |
| S06 | 03 | Same-DB multipart and case-sensitive identifiers resolve safely | NOT RUN |
| S07 | 03 | External table, computed expression and RLS/other indirect read surfaces assessed and guarded | NOT RUN |
| S08 | 03 | Deny before any affected driver call; safe and full modes do not bypass | NOT RUN |
| S09 | 03 | Truthful per-object/column/sample coverage and reason path | NOT RUN |
| S10 | 03 | Ordinary safe table, metadata no scans, guarded SQL and hard limits preserved | NOT RUN |
| P01 | 04 | All data-bearing artifact paths/representations inventoried | NOT RUN |
| P02 | 04 | Default profile policy removes unknown raw text from derivatives | NOT RUN |
| P03 | 04 | Aggregate-only removes all extrema/distribution labels from derivatives | NOT RUN |
| P04 | 04 | Exclude removes all sample payloads and copies from derivative artifacts | NOT RUN |
| P05 | 04 | Unsupported/legacy artifact schemas fail closed or omitted truthfully | NOT RUN |
| P06 | 04 | Independent verifier rejects tampered derivative and unexpected artifacts | NOT RUN |
| P07 | 04 | Policy record, file inventory, checksums and omissions reconcile | NOT RUN |
| P08 | 04 | Source hashes unchanged; failed staging/copy not published; containment preserved | NOT RUN |
| P09 | 04 | Public handoff distinguished from local reports/comparison; human review required | NOT RUN |
| P10 | 05 | Masked-only transforms every nonempty sample cell including unknown/non-sensitive | NOT RUN |
| P11 | 05 | Credential and binary redacted; zero/false/null/Unicode correctly handled | NOT RUN |
| P12 | 05 | Missing/invalid classifications and malformed samples fail closed | NOT RUN |
| P13 | 05 | Independent verifier rejects raw unknown samples and derivative copies | NOT RUN |
| P14 | 05 | Export policy combinations and already-masked provenance tested; no raw mode | NOT RUN |
| P15 | 05 | Early persistence/reconciliation privacy assessed and no unresolved protected-invariant violation | NOT RUN |
| C01 | 06 | Category-level availability contract and provenance recorded | NOT RUN |
| C02 | 06 | Queried empty distinguished from placeholder/missing/inaccessible | NOT RUN |
| C03 | 06 | Partial/failed/cancelled and legacy evidence treated conservatively | NOT RUN |
| C04 | 06 | No false additions/removals from mismatched visibility/modes | NOT RUN |
| C05 | 06 | Three-run pair status and timeline uncertainty correct | NOT RUN |
| C06 | 06 | Genuine complete compatible changes and deltas preserved | NOT RUN |
| C07 | 06 | Definition/metric comparisons and local-vs-export compatibility correct | NOT RUN |
| C08 | 06 | Filters, pagination, summaries, HTML/CSV/JSON preserve availability | NOT RUN |
| C09 | 06 | Offline in-memory comparison and source integrity preserved | NOT RUN |
| D01 | 07 | Native type extrema computed before serialization | NOT RUN |
| D02 | 07 | Integer/decimal/date precision and null semantics tested | NOT RUN |
| D03 | 07 | Text/bit/unsupported/alias types have truthful documented policy | NOT RUN |
| D04 | 07 | Extrema status distinct from other available metrics | NOT RUN |
| D05 | 07 | Historic lexical vs native extrema not misleadingly compared | NOT RUN |
| D06 | 07 | Read bounds, mode gating, masking and export privacy preserved | NOT RUN |
| L01 | 08 | Configured single/multi DB selection allowed and canonical identity preserved | NOT RUN |
| L02 | 08 | Unknown/empty/ambiguous CLI targets rejected before output/connection | NOT RUN |
| L03 | 08 | Web selection and connection boundary share allowlist | NOT RUN |
| L04 | 08 | No DB enumeration; offline commands still usable | NOT RUN |
| L05 | 08 | Docs explain configured allowlist and separate live authorization | NOT RUN |
| R01 | 09 | Full expected stage plan and run kind explicitly recorded | NOT RUN |
| R02 | 09 | Staged operation success distinct from partial discovery | NOT RUN |
| R03 | 09 | Direct inventory retains truthful independent completion contract | NOT RUN |
| R04 | 09 | Missing/duplicate/invalid skipped stages cannot mark full completion | NOT RUN |
| R05 | 09 | Warnings/failure/cancellation/early setup correctly reflected | NOT RUN |
| R06 | 09 | CLI/Web/registry/loader and coverage semantics agree | NOT RUN |
| R07 | 09 | Manifest/checksum and lazy root/collision/containment preserved | NOT RUN |
| R08 | 09 | Export/comparison do not assume partial or failed evidence complete | NOT RUN |
| X01 | 10 | Acquired connection protected before timeout setup | NOT RUN |
| X02 | 10 | Rollback attempted and close attempted exactly once even on rollback failure | NOT RUN |
| X03 | 10 | Acquisition failure has no invalid cleanup; cancel/interrupt handled | NOT RUN |
| X04 | 10 | Primary exception retained; secondary errors sanitized | NOT RUN |
| X05 | 10 | Cleanup-only failures surfaced truthfully in caller lifecycle | NOT RUN |
| X06 | 10 | Read-only ODBC/autocommit/timeout/allowlist contract; no commit or extra connection | NOT RUN |
| T01 | 11 | Red-to-green regressions for all eight findings or documented baseline nonreproduction | NOT RUN |
| T02 | 11 | All required synthetic negative and integration-style cases passed | NOT RUN |
| T03 | 11 | Acceptance IDs linked to actual test methods and source | NOT RUN |
| T04 | 11 | No tests weakened, hidden skips or production fixtures | NOT RUN |
| T05 | 11 | Existing protected regression families pass | NOT RUN |
| T06 | 12 | Complete offline regression suite passes | NOT RUN |
| T07 | 12 | Explicit self-test passes with no live tests or DB access | NOT RUN |
| T08 | 12 | Compile/import/help/app construction clean and lazy | NOT RUN |
| T09 | 12 | Dry-run registry all safe with actual count recorded | NOT RUN |
| T10 | 12 | Windows path/junction tests and justified platform skips preserved | NOT RUN |
| T11 | 12 | No production pytest coupling or arbitrary shell/SQL execution | NOT RUN |
| T12 | 12 | Actual clean-root and no-network/DB proof captured | NOT RUN |
| T13 | 13 | Exact candidate SHA and authorized Git checkpoint recorded | NOT RUN |
| T14 | 13 | Windows/Python 3.11 workflow completed successfully on candidate | NOT RUN |
| T15 | 13 | Required CI steps and live-test exclusion verified; missing logs disclosed | NOT RUN |
| T16 | 13 | Red/stale CI blocks live gates; no unapproved Git writes | NOT RUN |
| G01 | 12 | Every SQL execution site guarded; no discovered-code or mutation execution | NOT RUN |
| G02 | 12 | Web host/CSRF/origin/action/job security preserved | NOT RUN |
| G03 | 12 | Path containment and safe filesystem lifecycle across all operations | NOT RUN |
| G04 | 12 | Privacy and secret scan covers changed files and staged publication evidence | NOT RUN |
| G05 | 12 | No tracked runtime roots or credentials; historical evidence unchanged | NOT RUN |
| G06 | 12 | Version, prompt authority and operator/runtime docs consistent | NOT RUN |
| V01 | 14 | Explicit DB1 authorization, least privilege, scope and window recorded | NOT RUN |
| V02 | 14 | DB1 dry-run/connection identity and metadata sequence passed | NOT RUN |
| V03 | 14 | DB1 metadata+logic no scans/external execution; coverage reviewed | NOT RUN |
| V04 | 14 | Authorized DB1 safe-profile bounded and eligibility/skip evidence reviewed | NOT RUN |
| V05 | 14 | DB1 local privacy/integrity evidence independently audited | NOT RUN |
| V06 | 14 | DB1 limitations and unexercised branches disclosed; no DB2/full live | NOT RUN |
| V07 | 15 | Separate DB2 authorization and correct identity verified | NOT RUN |
| V08 | 15 | DB2 ordered metadata/logic/safe-profile validation passed | NOT RUN |
| V09 | 15 | DB2 independent evidence audit and read-only/coverage checks passed | NOT RUN |
| V10 | 15 | DB1 evidence unchanged; no cross-DB contamination or traversal | NOT RUN |
| V11 | 16 | Approved real DB1/DB2 local Git exports and full representation verification | NOT RUN |
| V12 | 16 | Synthetic four-policy matrix and tampered derivative rejection | NOT RUN |
| V13 | 16 | Offline report regeneration versioned, checksummed and source unchanged | NOT RUN |
| V14 | 16 | Real two-run comparison compatible evidence and export smoke passed | NOT RUN |
| V15 | 16 | Real three-run comparison and all interval/status filters passed | NOT RUN |
| V16 | 16 | Mixed mode/partial comparison no false changes; exports truthful and parseable | NOT RUN |
| V17 | 16 | Zero DB connections, source hashes unchanged and no publication/committed evidence | NOT RUN |
| F01 | 17 | Actual final tracked corpus and baseline-to-final diff independently reviewed | NOT RUN |
| F02 | 17 | Each finding closed with source/test evidence, no unresolved P0/P1/P2 | NOT RUN |
| F03 | 17 | Per-prompt and per-commit traceability with authorization gaps disclosed | NOT RUN |
| F04 | 17 | Final complete offline suite and exact-SHA Windows CI verified | NOT RUN |
| F05 | 17 | DB1/DB2 and smoke evidence valid for final code candidate | NOT RUN |
| F06 | 17 | No forbidden tracked files, secrets or unauthorized mutation/publication | NOT RUN |
| F07 | 17 | Version/docs/prompt governance and checksums verified | NOT RUN |
| F08 | 17 | All mandatory IDs reconciled and residual limitations accepted | NOT RUN |
| F09 | 17 | Truthful freeze verdict; merge/tag/release/deploy separate authorization | NOT RUN |

Evidence type: B = baseline; S = database read safety; P = publication privacy; C = comparison; D = data profiling; L = allowlist; R = run lifecycle; X = connection cleanup; T = testing/CI; G = protected guardrails; V = live/smoke; F = final audit. Use actual test IDs, source paths/lines, sanitized artifacts, SHA and run links.
