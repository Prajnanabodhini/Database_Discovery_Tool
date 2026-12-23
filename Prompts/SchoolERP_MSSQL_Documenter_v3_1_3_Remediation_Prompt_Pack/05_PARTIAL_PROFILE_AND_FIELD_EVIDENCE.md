# Prompt 05 — Partial profiling availability and per-field evidence

**Prerequisite:** 04 accepted. **Finding:** B-04/P2 (reopens A-04). **Acceptance:** E01-E11.  
**Suggested commit subject:** fix: distinguish object and metric evidence from stage completion  
**Primary domains:** comparison/availability.py, comparison/loaders.py, comparison/engine.py, comparison/diff.py, profiling/stages.py, reporting/stages.py, fullrun.py, lifecycle.py and actual test fixtures.

## Problem

A dynamic object-level profile error uses stage column_profile and query_name equal to the column name. The category column_profiles (plural) was matched loosely and can miss it. Stage PASS + existing CSV led to AVAILABLE_COMPLETE despite failed/inaccessible metrics. The producer uses ERROR_RECORDED; preserve actual statuses, not fictional test-only spellings. A known column identity is not proof its values, count, extrema or distribution were discovered successfully. Lifecycle operation success/complete expected stage plan is separate from data/metric availability.

## Implementation requirements

- Inventory actual query names, stages, category contract artifacts, producer statuses, mode policy, per-object/column errors, metadata feature support, profile coverage and reasons. Use explicit mapping (plural/singular aliases and structured affected category/read scope), not substring matching that misses actual names or contaminates unrelated categories. Preserve redacted error information and canonical stage evidence.
- Extend/add versioned positive availability contract recording category state, identity/row presence coverage, per-object and per-field metric availability, reason/provenance, source scope, query/mode execution and artifact integrity. Avoid uncontrolled artifact-level assumptions. Distinguish not requested, skipped by mode/policy or size/type safety, failed/error, inaccessible/unsupported, missing/invalid/legacy, observed partial, observed complete, genuinely queried empty. A present header or successful stage alone is insufficient.
- Validate actual CSV/JSON schemas, required headers/keys/types, uniqueness and object status fields; explicitly handle duplicate normalized identities, malformed rows, missing metrics and empty artifacts. Distinguish valid zero, false, blank, null, unavailable and not applicable. If proof lacking, mark affected metric unsupported; do not coerce unavailable to zero/empty or infer absence from incomplete profile rows.
- Column identity derived from trusted catalog may be observable even when metrics unavailable; compare structural identity/fields independently from unavailable values. Metric evidence needs compatible definition/unit, sampling mode, thresholds, population, scale, extrema fingerprint/semantics, type and representation (local vs omitted/masked export). Exact counts cannot compare with approximate counts as equivalent. Profile failure or policy skip must not emit value delta/unchanged claim merely because identical blank cells; expose NOT_COMPARABLE/UNKNOWN at field level and pair reason. Category may retain useful observed structure but not claim complete metrics. If one compatible field changed and another unavailable, represent partial evidence truthfully; don't claim all fields unchanged.
- Make category status consistent with actual object/field and pair results. Use explicit comparison context and field-level applicability rather than overriding complete category status on first row; source labels not causal chronology. Preserve two/three-run pair evidence A-B/B-C/A-C, supported status/timeline events, filtering/pagination/JSON/CSV/static HTML/CLI/Web summaries. Avoid false changes from error status changes: show diagnostic changes separately.
- Keep existing lifecycle stages truthful and mode-consistent; operation completion may be COMPLETE_WITH_WARNINGS even if metric coverage is partial. Do not fabricate stage failure to fix category semantics. Existing terminal states, partial/failed/cancelled export restrictions and integrity handling preserved.
- Legacy snapshots (missing new contract or row-level statuses) are read-only, conservative, not rewritten. Do not infer complete absence from headers, old reports or absence of errors. Missing required scoped evidence cannot be backfilled by guessing. Document producer and reader schema transition; add explicit compatibility reason.
- Audit all other categories where stage PASS may obscure optional query/feature access, suppressed or partial results. Only fix directly related availability semantics; report unrelated issues. Avoid treating same error as applying to every category. Verify producer output and downstream comparison.

## Required regression gates

1. Actual column_profile error metadata: column name query_name, ERROR_RECORDED, parent stage PASS and run COMPLETED_WITH_WARNINGS; available identity remains but metric unavailable, no false delta/absence.
2. Mixed successful and failed columns within same object/category; positive observed fields remain useful, failed only marked partial. Unavailable min/max vs known zero/null; skipped read safety/threshold/type/computed/row estimate vs genuine queried empty.
3. Valid complete empty catalog, missing required artifact, legacy header-only, malformed header/duplicate rows and unsupported feature: distinguish all. Manifest PASS and malformed contents must not become complete.
4. Pair mixed mode/count semantics and masks, direct compatibility with two and three runs; uncertainty cannot produce unsupported timeline/reverted/event/delta. Filter/summary counts reconcile exactly across UI and exported formats.
5. Test actual producer -> persisted availability -> load -> comparison -> rendered/exported result with synthetic runs; assert source hashes unchanged and no DB or default output roots created. Existing comparison and lifecycle tests stay green.

**Gate:** E01-E11 individually evidenced. No live operation; STOP.
