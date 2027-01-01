# Safe synthetic regression catalog

Use these expected behaviors as test requirements, not attack instructions. All inputs are artificial and scoped to a temporary isolated workspace, test clients, mocks or small budgets. Never target real DBs, files, credentials, processes or spreadsheet clients. Tests must exercise actual production guards; fixture setup must not bypass them. State actual baseline observation if safely possible, then candidate result; OS-limited tests require explicit independent evidence. Use node IDs and assertions in current ledger.

| Finding | Prompt | Area | Negative expected behavior | Positive control | Evidence boundary |
|---|---|---|---|---|---|
| DB-01 | 04 | Guarded file open behavior | Benign temporary file, deterministic changed identity between validation/use; reject safely, no outside content. | Regular contained file can be rendered/downloaded using same validated object. | Windows reparse proof; source review confidence medium, do not claim real race reproduced. |
| DB-02 | 03 | Operator authority | Fresh unauthenticated test client requests private pages/jobs; rejected before any worker/driver. | Authorized test client fixed actions, valid CSRF/session and contained viewing. | Inventory every real route/method; no public listener. |
| DB-03 | 04 | Run descendants | Manifested synthetic run with invalid descendant identity or fixture link; reject before read/worker. | Valid entire manifested source accepted, checksums unchanged. | Use only harmless temporary data; actual OS-specific no-follow test. |
| DB-04 | 05 | Agent minimization | Synthetic job argument/unknown command metadata should not persist in any field. | Approved safe structural references and digest only. | No real command text or execution. |
| DB-05 | 06 | Transport | Mock driver; insecure remote/unknown config rejected; failure not downgraded. | Verified encrypted config builds secure flags; successful mocked connection cleanup. | No real certificate/host/DB changes. |
| DB-06 | 08 | CSV serialization | Harmless formula-shaped header/cell rejected or encoded; verifier sees headers and rows. | Signed numbers and ordinary dynamic names preserved in versioned logical representation. | Never evaluate formula; test encoding and decoding only. |
| DB-07 | 05 | Scope | Agent default disabled, missing authorization zero associated driver calls; unapproved registered metadata scope rejected. | Explicit approved narrow system metadata capability via mock only; normal app DB metadata. | No real system database read or arbitrary queries. |
| DB-08 | 12 | Resource admission | Small synthetic budget breach, timeout/cancel/concurrency/result/cache limits; clean rejection. | Normal valid small 2/3-run direct and isolated equivalent, source unchanged. | No unbounded stress, production load or process flood. |
| DB-09 | 09 | Typed publication | Unknown typed values and labels masked/omitted; conflicting reviewed proof and tampered staged data fail. | Reviewed per-field allowlisted typed positives retained according to explicit policy. | Synthetic only; no private data; all four pairs. |
| R-01 | 07 | Dependency proof | Indirect target lacks computed proof, deny actual stage before mocked driver. | Known physical count/projection and complete approved local chain eligible. | No actual SQL execution; prior direct controls retained. |
| R-02 | 10 | Evidence rejection | Duplicate/invalid identity or rejected category yields NOT_COMPARABLE/no delta, no last-wins data. | Valid compatible observed fields/deltas incl. partial and exact metrics. | Full engine, worker and output formats reconcile. |
| R-03 | 11 | Absence proof | LIMITED or UNKNOWN source capability with empty observed category not proven absent. | Positively proved complete source-local absence; observed matching fields still usable. | Real producer→loader→comparator; distinct/history and 3-run cases. |
| D-01 | 15 | Status reliability | Current docs cannot imply old approval transfers or contradictory current status. | Dated status/ledger pointer, old bytes preserved, version consistent. | Source review; not separate security priority. |
## Shared regression suites
- old read-only validator, exact allowlist, root proof, mode ceilings, lifecycle and connection cleanup;
- guarded source inventory, path validation, file browser/renderers and independent publication verification;
- exact native profile extrema, sample masking, legacy readers and safe structured CSV;
- comparison partial/failed fields, native values, precise fingerprints, cross-school observed comparisons, genuine temporal history and summary/filter/export integrity;
- CLI/launcher/UI security, no-private roots and CI quality gate.
