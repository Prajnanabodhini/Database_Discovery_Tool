# Prompt 01 — Master v3.1.3 remediation contract

**Prerequisite:** 00 verified. **Acceptance:** B01-B05. **Phase:** read-only planning. No application edit, Git mutation, database connection or examination of private runtime evidence.

## Role and goal

Act as a senior Python/SQL Server safety engineer, evidence-forensics reviewer and independent release auditor. Remediate the actual existing SQL Server documentation tool used to prepare for unification of two School ERP deployments. Do not implement the unified ERP. Source code, tests, reports, prompt packs, workflows and runtime evidence are separate trust domains; a claim in a report is not proof of implementation. This contract and DO_NOT_CHANGE_SCOPE.md apply to every step.

The prior independent audit pinned main at f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b. It verified 248 tracked blobs, 279 Windows tests/359 subtests and documented a 199-case local subset. The historical v3.1.2 report's 113 PASS claims are historical; the independent findings below prevent treating them as current safety proof. Refer to SOURCE_FINDINGS_REFERENCE.md and the exact SOURCE_AUDIT_REFERENCE.md.

| Finding | Priority | Owner domain | Expected outcome |
|---|---|---|---|
| B-01 | P1 | profiling/read_safety, sampler, relationship/count paths | Missing, ambiguous and transitive computed-column dependencies deny before driver calls; safe direct local projections continue |
| B-02 | P1 | git_export, evidence_safety, publication_contract | Every retained value is independently proven admissible; malformed typed text never publishes; source and staging verified |
| B-04 | P2 | comparison/availability, fullrun, profiling/stages | Field/metric observations and completeness reflect actual row-level success or failure |
| B-03 | P2 | reporting, queries/metadata, comparison | Real DB1/DB2 observed structural differences useful; absence conditional on compatible positive coverage, not mere ID equality |
| B-05 | P2 | lineage/static_sql, comparison | Fingerprint preserves meaning-bearing bytes; diff/status and legacy compatibility truthful |

## Non-negotiable controls

- No live DB in Prompts 01-12 or 15-17. Offline code/test paths must not initiate SQL Server or external connections; CI/GitHub metadata actions only as explicitly permitted. Live Prompts 13/14 separately authorized for one configured target, one active bounded connection lifecycle at a time for each separately authorized operation, allowlisted SELECT only. Never execute discovered SQL, stored modules, jobs, DML, DDL, permission changes, admin commands, or external/cross-database/linked-server reads.
- No owner authorization inferred from existing Git access, database settings, previous reports, this pack, a test pass or project deadlines. Use OPERATOR_AUTHORIZATION_TEMPLATE.md. User controls branch creation, tracking the pack/report, commit/checkpoint/push, each database/mode/safe window, private local evidence processing, warning acceptance, release/merge/publication separately. No reset, stash, cleanup, overwrite, force-push or history rewrite.
- Preserve Python/Flask/ODBC project architecture, CLI/Web features, four modes, Windows launchers, least-privilege configuration, read-only guarded cursor, acquisition/cleanup, bounded limits, no discovery of extra databases, cancellation, path/reparse protections and offline lazy roots. Do not weaken old tests, hardcode fake results, weaken masks or disable safety checks to pass.
- Protect privacy: use synthetic fixtures containing harmless canaries; only private approved local snapshots for real smoke. No raw DB rows, SQL definitions, identifiers tied to real students, configured endpoints, connection strings, secrets or private diagnostics in source, public repo, prompt handoff or CI artifacts. Pseudonymization is not anonymization. No real evidence publication authorized.
- Establish objective red-to-green evidence on the pinned baseline in an isolated read-only copy or fixture; if baseline cannot run, record why. Do not reverse source history or modify the user's working tree to reproduce. Never silently substitute mocks for live validation.
- Maintain additive, versioned schemas; handle missing/old/unknown inputs conservatively without upgrading historical evidence in place. Do not add dependencies unless the smallest justified change and approved. Version bump is Prompt 10, not a label-only fix.
- Every step reports exact touched files, reason, commands/results/exit codes, SHA and changed tree fingerprint, acceptance IDs with individual evidence, known restrictions, next step and explicit STOP. Distinguish product fixes, tests, CI, live, smoke and report-only changes.

## Read-only orientation tasks

1. Inspect current branch, HEAD, remotes/refs, status, tracked tree and history; verify actual scope vs audit SHA (no credential URLs). Read AGENTS and project docs. If current main differs, compare and reconcile actual differences before accepting this pack; ask owner for the correct starting SHA when ambiguous.
2. Review actual owning code, test layout, relevant public entry points, SQL registry, Git publication boundary, schema versions, historical reports, workflow and prompt packs. Map five findings to actual lines and tests. Note any new material issue and its scope: block safe operation for safety-critical issues; request separate approval if unrelated.
3. Determine how to run offline baseline and reproduction tests without connections, output roots or modifying tracked files; identify Windows CI and test dependencies. Reserve isolated scratch for synthetic fixtures.
4. Propose the smallest changes and ordered commit/checkpoint scopes. Do not create a branch, commit or push without authorization. Provide an initial acceptance ledger, NOT RUN for all criteria not genuinely established.

**Gate:** B01-B05 must be evidenced in a planning handoff. No implementation begins until Prompt 02 baseline is accepted. STOP and await owner direction.
