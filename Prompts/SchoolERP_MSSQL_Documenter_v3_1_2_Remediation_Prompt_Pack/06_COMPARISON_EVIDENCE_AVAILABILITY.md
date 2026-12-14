# Prompt 06 - Truthful comparison evidence availability

**Prerequisite:** 05 accepted. **Finding:** A-04 (P2). **Acceptance:** C01-C09. **Suggested commit:** `fix: distinguish unavailable evidence from absent objects in comparisons`.

## Problem

`comparison/engine.py` uses file existence as availability. `reporting/stages.py:_ensure_contract_files` creates header-only placeholders for skipped or inaccessible categories. A missing row from a placeholder can appear as a genuine removal/addition. A mixed-mode warning alone is insufficient.

## Required implementation

- Inspect the actual comparison catalog mapping, `comparison/loaders.py`, `diff.py`, `engine.py`, `normalizers.py`, exporters, web comparison API and JS/templates, run manifests, stage status/errors, mode policy and placeholder generation. Establish category-to-source/stage mappings for every category including definitions, profiles, relationships, pipeline/Agent, derived summaries, coverage and risks. Do not use file existence as the sole decision.
- Define machine-readable category availability with provenance: e.g. AVAILABLE_COMPLETE, AVAILABLE_PARTIAL, SKIPPED_BY_MODE, INACCESSIBLE, UNSUPPORTED, NOT_STARTED, FAILED, UNKNOWN_LEGACY (names may follow existing conventions). Distinguish an explicitly queried empty catalogue from a placeholder, a malformed/missing artifact, an inaccessible catalogue, a failed/partial run, and an artifact outside a mode's scope. Metadata visibility matters even if a query succeeded; make comparisons of absence conditional on comparable visibility and evidence scope. Preserve actual observed records where partial evidence is useful.
- Persist additive, versioned availability evidence for new runs; use manifest/stage/query status/error and existing support evidence to infer legacy state conservatively. Never modify historical runs or invent completeness. For legacy runs without proof, show uncertainty; do not silently declare additions/removals from missing rows. If a manifest and artifact disagree, mark uncertainty or reject malformed evidence.
- For each A-B/B-C/A-C pair: only emit ADDED/REMOVED where presence on one side and reliable absence on the other are supported and comparable. Where neither side has evidence use NOT_AVAILABLE; where one side is incomplete/incompatible use NOT_COMPARABLE or explicit uncertainty. Consider observed same-object changes separately from absence, and do not infer business equivalence or causality. Suppress unsupported deltas/definition diffs; preserve meaningful deltas for comparable observations. Timeline events, primary status, totals and filters must be consistent with per-pair evidence.
- Preserve two/three-run functionality, stable identities, existing category rows, filters, pagination, numeric deltas and static HTML/CSV/JSON export. Add evidence availability/reason fields to UI and all exports; retain exact counting semantics. Comparison remains offline/in memory until explicit export. Comparison export is local evidence, not public Git handoff. No live SQL or source mutation.
- Coordinate with Prompt 09's run-level status contract without assuming it alone proves category completeness. Preserve backward compatibility for existing consumers with documented schema/version evolution.

## Tests

- Real metadata-only run with placeholder vs metadata+logic run containing programmable objects: no false ADDED/REMOVED. Header-only actually queried empty vs complete nonempty category: true changes where visibility comparable. Empty file/missing schema, partial catalog/error and unsupported catalog: correct uncertainty.
- Compare incomplete/failed/cancelled/staged run against complete, including one-sided visible records; no false disappearance. Legacy runs with insufficient manifest evidence behave conservatively.
- Three-run mixture where only one interval is comparable; verify A-B/B-C/A-C statuses, events and row counts, no false reverted/removed/additions. Verify genuine add/change/remove/revert behavior unchanged for complete compatible evidence.
- Mixed modes, changed permissions/visibility, local output vs sanitized Git export with omitted fields: warn and suppress unsupported comparisons; no fabricated deltas. Definition availability per actual object category, not any one catalogue.
- Verify API filters, summaries (primary counts reconcile), pagination, CSV/JSON/static HTML content and rendering, no source mutation or output when not exported. Include synthetic full-run placeholder generation rather than only handcrafted missing files.

## Gate

Provide category mapping and truth table, before/after synthetic comparison, complete regression results, compatibility notes and evidence that unavailable is never silently equated with absence. STOP.
