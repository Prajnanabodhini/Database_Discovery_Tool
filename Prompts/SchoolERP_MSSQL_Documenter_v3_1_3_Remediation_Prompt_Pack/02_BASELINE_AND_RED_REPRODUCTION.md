# Prompt 02 — Baseline and red reproductions

**Prerequisite:** Prompt 01 accepted. **Acceptance:** B06-B12. **Phase:** offline baseline. No application edits, live SQL, export of real evidence, or unauthorized Git operations.

## Tasks

- Verify checked-out SHA and clean relevant work tree; record current main/branch, merge base, tracked file inventory and path types, package/product versions and actual changes from the audited reference. If the owner's tree is dirty, don't stash/reset/delete; ask for a safe authorized separate worktree/copy. If current main moved, show changes and reconcile the five findings before proceeding.
- Compute SHA-256 inventory or Git object hashes for relevant corpus, historical pack checksums, reports, workflow and source/test tree. Record totals and changed-path list. Read the original v3.1.2 historical pack and reports and any errata; no rewriting. Record which legacy criteria are reopened.
- Inspect .gitignore and tracked/staged names (not secret contents), clean starting state. Redact sensitive config; do not source or transfer real .env. Record that output/ and git_export/ were absent in clean offline test sandbox or isolate existing private evidence without moving/editing it.
- Run documented compilation/import/help/offline dry-run, test selection and existing full regression suite where dependencies available. Use documented Python 3.11 Windows expectations; local platform may differ. Record missing dependencies, skips and their reason, exact command and exit codes. Do not loosen the suite or substitute a subset for full pytest. Verify every registered SQL statement passes final guard and all runtime data access remains guarded.
- Use SYNTHETIC_REGRESSION_CATALOG.md to reproduce each of the five defects without executing SQL or touching real artifacts. For B-01 verify allowed decision and enabled plan only; hard-block driver on synthetic negative path. Reproduce missing-root proof. For B-02 use a temp synthetic run with manifest, typed field canary, and verifier (no real export; temporary fixture only). For B-03 use two distinct source IDs/hash scopes; B-04 use actual production status/error stage; B-05 compare literal-changing definitions without executing them. Capture expected vs actual, function and line references. If a finding is already corrected on newer source, demonstrate the permanent regression and relevant positive/negative cases; record reason, not a fabricated red.
- Establish reproducibility and a focused update workflow; allowed branch proposal v3.1.3-remediation, source snapshot pinned, approval before Git writes; keep test evidence outside repository runtime roots. Maintain before hashes for baseline source/historical report files, no mutation.
- Propose acceptance ledger mapped to actual source and tests, risks and invalidation rules. Record exact site that would issue SQL for each data read. No raw private data development fixtures.

**Deliver:** baseline table (SHA, versions, counts, commands, pass/fail/blocked), reproduced red scenarios and gaps, scope, evidence plan, authorization ledger and requested next step.

**Gate:** B06-B12 individually supported; missing full baseline local dependency is disclosed and the actual Windows run remains required later. Do not call a failed existing test unrelated without evidence. STOP.
