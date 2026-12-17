# Prompt 03 - Recursive external and opaque dependency safety

**Prerequisite:** 02 accepted. **Finding:** A-01 (P1). **Acceptance:** S01-S10. **Suggested commit:** `fix: prove local-only dependency closure before data reads`.

## Problem

`profiling/sampler.py:evaluate_view_sample_eligibility` in the audited baseline inspects direct edges matching the current view. A local view A can reference view B, which reaches a linked server, another database, an external synonym, an opaque function or another indirect evaluation path. A bounded outer SELECT is not proof of local-only execution. Do not validate this with real external data or a real remote connection.

## Required implementation

1. Trace the current metadata and programmable-object inventory, `lineage/static_sql.py`, `lineage/stages.py`, `fullrun.py`, `profiling/stages.py`, `profiling/sampler.py`, query registries and relationship stages. Identify when metadata is gathered relative to the first data read. Inventory every user-data SQL generation path, not just view sampling (table samples, profiles, exact counts, distribution/relationship validation).
2. Add or extend a reusable, metadata-only local-evaluation decision contract in the owning domain. Inputs must include current database identity, object IDs/types and catalog/static edges, definition availability, metadata visibility/completeness and synonym/external-object evidence. Prefer stable object IDs; use safely parsed multipart identifiers where IDs are absent. Do not collapse case-distinct SQL identifiers without proof of collation equivalence. Treat ambiguous/missing targets as unresolved, not local.
3. Traverse the complete reachable graph (iterative DFS/BFS or memoized equivalent) across local views, SQL functions, synonyms and other executable dependencies. Track visited and active nodes, bound graph work, and reject cycles or budget exhaustion unless safety can be conclusively established. Record a useful dependency path and reason, without raw sensitive server details. Never issue a remote query to resolve an edge.
4. Deny any reachable cross-database/linked-server/external-source reference, remote synonym, pass-through primitive, missing/encrypted/opaque definition, unresolved or caller-dependent reference, ambiguous identity, unavailable dependency/synonym/external-object evidence, unsafe CLR/external/provider access, or other unprovable evaluation surface. Direct references to the current DB are allowed only when unambiguously resolved and local. A view with no edges may be allowed only if sufficient evidence proves no hidden source/evaluation; catalog visibility gaps are not proof of emptiness.
5. Review ordinary table reads for external tables, computed columns (including non-persisted UDF calls), RLS predicates, and other SQL Server features that may execute indirectly. Use local catalog evidence to establish safety, with explicit conservative exclusions when evidence cannot prove local-only evaluation. If a safe projection can avoid an unsafe computed column, preserve truthful per-column coverage; do not use `SELECT *` when it would evaluate an unproved expression. Ensure table-level predicates/relationships/COUNT paths are also guarded when they can evaluate the risk. Do not change the database to make evidence available. Where a version lacks a catalog, distinguish unsupported from inaccessible; fail closed where needed. Preserve normal local base-table sampling and metadata modes.
6. Integrate the decision before **any** affected driver execution. No bypass through full-readonly, CLI staged calls or alternate sampling routes. Reuse existing `SKIPPED_EXTERNAL_OR_OPAQUE_VIEW_DEPENDENCY` for view coverage; add a documented analogous status for non-view surfaces if required. Preserve truthful sample index, profile and relationship coverage, skip reasons, and explicit evidence provenance. Avoid treating an intentional safety skip as an execution failure or a successful sample.
7. Keep SQL generation identifier-safe and every final SQL statement behind `ReadOnlyCursor`. Do not loosen SQL validation, expand permissions or introduce external connection helpers. Preserve mode ceilings and lazy output.

## Regression tests (offline, synthetic)

- Direct local base table and local-only view chain with sufficient metadata are allowed; ordinary safe-table sampling is unchanged.
- Local view -> local view -> other DB; nested linked server; local UDF with external dependency; view -> synonym chain -> external object; each is denied before cursor call.
- Missing/opaque/encrypted intermediate definition, unresolved same-DB reference, failed/partial dependency catalog, ambiguous names, caller-dependent reference, unsupported or inaccessible required metadata; each fails closed.
- Cyclic graph, repeated shared dependencies and traversal budget: terminate deterministically, no unsafe approval; stable reason and coverage.
- Local-only three-part reference resolved to current DB succeeds; case-sensitive/quoted identifier and multipart cases cannot incorrectly approve an external target.
- Synthetic external table, unsafe computed expression and opaque predicate fixtures: affected data queries blocked or safely excluded with coverage. Include counts, profile, sample and relationship paths as applicable.
- Run safe-profile and full-readonly orchestration with patched cursor/connect. Assert no prohibited fetch occurs and generated permitted SQL validates. Metadata/logic modes issue no user-data scans.
- Regress previous direct primitive, synonym, opaque-view, sample-ordering, large-table and mode tests.

## Gate and handoff

Provide pre-fix reproducer, graph decision contract, exact metadata provenance/coverage, all affected execution paths and deny reasons, regression counts, source links/lines, no-DB proof and residual SQL feature limitations. If complete local-only proof cannot be made for a surface, disable that surface conservatively and document the limitation. No live test. PASS only if every affected path is guarded and the protected regressions pass. STOP.
