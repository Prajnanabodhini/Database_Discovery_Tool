# Evidence, authorization and invalidation policy

## Evidence levels

| Level | Meaning | Valid use |
|---|---|---|
| Source | Actual pinned repo code/path/line/commit/diff | Show implementation; not execution proof |
| Red reproduction | Pinned baseline synthetic reproducer actual behavior | Demonstrate defect or disclosed nonreproduction |
| Green regression | Actual targeted candidate test name, command, result | Demonstrate specific synthetic behavior |
| Offline suite | Complete runner output, exit code, skips, platform, clean sandbox | Offline quality; not live SQL proof |
| CI | Actual matching SHA checked out, run/job/log and required steps | Windows candidate proof; not live SQL |
| Live | Explicit approved one-target mode, candidate identity, bounds, status, private validated evidence/digests | Real DB operation; not cross-school or publication proof |
| Offline real smoke | Owner-approved verified real snapshots, candidate identity, no connection attempted, outputs/checksums | Actual use case; not permission to publish |
| Historical report | Recorded prior claim/summary not currently reverified | Context only; never substitute for current required evidence |

Use PASS only when evidence demonstrates criterion; FAIL for observed contradiction, BLOCKED for missing environment/approval/evidence/dependency, NOT RUN for not started. Mandatory criteria cannot be waived or marked N/A. Acceptance IDs and evidence source required per row. Tests skipped for platform/environment reasons must be disclosed and applicable cases executed in exact Windows CI. A synthetic positive fixture cannot substitute for actual DB1-vs-DB2 smoke; real absence of a rare status/change can be disclosed with synthetic branch coverage, not fabricated real changes.

## Evidence fingerprint

Pin exact Git commit for candidate and actual CI; independently hash production source + schema/SQL registry/contracts + workflow/config defaults influencing behavior + relevant tests. Record actual file list/digests or deterministic aggregate with algorithm and ordered relative paths; include version and fixture/expected-schema provenance. Hash source-run trees with exact relative paths and bytes; verify manifest and checksum inventories using actual contract (checksum file is not its own hash; manifest lists actual set according to schema). Do not confuse before/after equality with trustworthy admission. No credentials, secret paths, student data, raw SQL definitions or private log in public report; private owner-approved local file references via aliases/digests and sanitized counts. A fingerprint is not a permission or authenticity guarantee.

## Retest matrix

| Change/condition after a gate | Invalidate/re-enter |
|---|---|
| Read-safety proof, projections, SQL registry, query policy, connection/identity metadata | 03 or owning prompt; affected 08-12; both authorized DB gates 13/14 if candidate semantics affect both; 15/16/17 |
| Publication value/manifest/verification or staging contract | 04; 08-12; re-admit affected snapshots; 16 and any 15 export path affected; repeat 13/14 only if source production/manifest changed or real runs no longer compatible; 17 |
| Availability producer, field schema or source identity change | 05/06; 08-12; 13/14 when producer/identity evidence changed; 15/16/17 |
| Comparison-only semantics or reader | 05/06/07 as appropriate; 08-12; re-verify unchanged source compatibility and rerun 15/16/17; no unnecessary DB rerun if original source proof remains valid |
| Definition producer/hash/version change | 07; 08-12; 13/14 if new authoritative fingerprint required; 15/16/17 |
| Test/CI/security workflow or version/config changes | Affected test/docs gates and 11/12; assess impact on source and prior live/smoke evidence, rerun as necessary; 17 |
| Documentation-only changes, no source/test/workflow/semantic contract change | Verify identical affected source/evidence fingerprint and actual diff; no automatic new live run; exact latest SHA CI nonetheless mandatory; 17 |
| Source snapshot altered, missing/invalid manifest, failed live read, unexpected permission change, unsafe proof | Block downstream; preserve failed evidence, new authorization for relevant live re-entry only after code/offline/CI correction where needed |
| New scope/defect or changed main after baseline | Reconcile baseline/diff/owner approval; repeat affected gates. No automatic merge or history rewrite. |

A later untested code change cannot inherit exact-SHA CI. Never mark final freeze based on code-equivalent assumptions alone. Keep final audit external to tested repository if necessary to avoid circular claim ("this report changed the tested SHA"); if final ledger is committed, repeat exact-SHA CI and verify scope before release recommendation. Record actual CI externally without requiring endless report-only commits.

## Stop rules for live validation

No connection without explicit target/mode/current candidate/window/least-privilege authorization; no write test, external SQL, unsafe-path invocation or full-readonly. On unexpected DB identity, permissions/visibility issue, unproved read gate, load/time/bounds breach, privacy or manifest failure, cancellation, unexpected warning/error: stop, cleanup, record sanitized evidence, ask owner before continuation. Owner may accept contained warning only where mandatory proof remains satisfied (e.g. truthfully skipped inaccessible view), never waive actual unsafe path, failed mandatory check or false completeness. Preserve DB1 prior evidence when validating DB2. No automatic retries or changing permissions/timeouts to get green. After live steps, offline comparison uses approved local evidence only.
