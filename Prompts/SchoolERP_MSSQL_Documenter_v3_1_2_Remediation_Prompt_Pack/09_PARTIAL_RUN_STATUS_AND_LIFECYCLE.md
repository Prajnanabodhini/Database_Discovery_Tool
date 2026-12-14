# Prompt 09 - Truthful partial/staged run lifecycle

**Prerequisite:** 08 accepted. **Finding:** A-07 (P2). **Acceptance:** R01-R08. **Suggested commit:** `fix: distinguish staged completion from full discovery completion`.

## Problem

`reporting/stages.py:_snapshot_integrity` marks a run COMPLETED when all statuses present are PASS/SKIPPED_BY_MODE, without verifying the complete expected stage plan. A staged CLI command intentionally stopping early can look like a complete discovery run.

## Required design

- Define run kind, intended operation, resolved mode, expected stage plan/IDs, actually accounted stages, stop reason and terminal state. A full discovery needs all expected stages accounted for; legitimate SKIPPED_BY_MODE may count as accounted only when consistent with the resolved policy. A direct inventory run has its own complete two-stage contract and must not be treated as a failed full discovery. An intentionally stopped staged run may have operation status SUCCESS but discovery completeness PARTIAL (use explicit additive fields or documented terminal status). Warnings must not mask partial/failure/cancellation.
- Centralize or share lifecycle calculation between `fullrun.py`, reporting, inventory, CLI, run registry/loaders and Web/UI. Distinguish initializing/running, complete, complete-with-warnings, intentional partial, partial failure, failed, cancelled and unknown legacy. Record truthful counts/denominators, expected/observed unique stage IDs, timestamps, stop reason, error/warning counts. Do not let duplicate or missing stages satisfy full completion.
- Ensure connection or early-stage failure, cancellation, filesystem write error and user-requested stop yield truthful manifested evidence where possible (or explicit no-run failure before reservation). Do not claim a successful audit or complete manifest when required files are missing. Preserve lazy roots, collision naming, junction protection and existing inventory connection-failure repair. Do not overwrite old evidence.
- CLI command result and exit code must distinguish successful requested operation from discovery coverage; expose warnings/failure honestly, preserve documented machine-readable contract with additive versioning where possible. Web job status is separate from run status; UI registry/details clearly show partial coverage. Export eligibility and comparison availability must use actual evidence, not a green run label. Partial or failed evidence must not be automatically published; any permitted export must be policy-audited with truthful coverage and explicit owner/operator action.
- Coordinate category availability from Prompt 06 and connection cleanup from Prompt 10. Legacy summaries are interpreted conservatively, not rewritten. Update runtime contract and docs.

## Tests

- Full discovery in all four modes: expected accounted stages, valid mode skips, complete vs complete-with-warnings. Missing, duplicate, failed or invalid skipped stages never produce complete.
- Each staged CLI stop (programmable/profile/relationships/lineage/pipelines and others actually supported), intentional partial with warnings, full run early connect failure, cancellation before/mid-stage, fatal stage failure. Assert requested operation result and run completeness separately.
- Direct inventory success/with-warnings/initial connection failure and subsequent metadata failure remain truthful; no unmanifested orphan on covered failure paths. Simulate safe finalization errors; no misleading success.
- Registry/UI/API/loader display, manifest/checksum consistency and comparison category behavior for partial runs. Export behavior is explicit and safe. Existing containment/laziness/collision/CLI semantics regressions pass.

## Gate

Provide lifecycle transition table, exact status semantics and compatibility mapping, synthetic artifacts for each case, tests and no-DB proof. No existing output edited. STOP.
