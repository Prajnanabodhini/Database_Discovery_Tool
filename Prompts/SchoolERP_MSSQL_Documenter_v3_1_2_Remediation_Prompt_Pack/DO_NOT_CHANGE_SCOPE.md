# Protected scope and explicit exclusions

This applies to every prompt. Implement the smallest coherent changes required by A-01 through A-08 and direct regressions to protected invariants. Report newly discovered issues; obtain separate owner direction for unrelated expansion. Security issues that block safe operation must be gated, not hidden.

| Preserve | Do not do |
|---|---|
| Existing Python/Flask/ODBC architecture and package layout | Rewrite as a different framework, language, microservice or cloud app |
| Generic MSSQL discovery, distinct four modes, sequential database processing | Add other DB engines, auto-enumerate databases, concurrent live scans or cross-server data discovery |
| Read-only guard, least privilege, bounded thresholds/timeouts | Execute discovered SQL/SP/jobs, add DML/DDL/admin/permissions, bypass guard, increase production limits to make tests pass |
| Existing UI and CLI actions, Windows launchers and offline self-test | Add arbitrary SQL/shell endpoints, remote Web host, debug mode, new unrelated UI features |
| Local canonical evidence, explicit Git handoff, versioned offline regeneration, in-memory comparison | Edit historical evidence, automatic exports, publish raw samples, claim pseudonymization is anonymity |
| Path containment, lazy roots, controlled cancellation, redacted logs | Weaken reparse/junction checks, create roots during import/help/self-test, expose secrets |
| Historical prompts/reports and version provenance | Delete or rewrite historical prompts, change checksums to hide edits, fabricate past test results |
| Prior test coverage and CI | Remove tests, skip failures, weaken assertions, substitute mock results for real validation |
| User's Git working tree and branches | Reset/stash/clean user's changes, force push, commit unapproved files, merge/tag/release/deploy automatically |

## Authorized changes

Additive evidence schemas and targeted changes to dependency safety, export staging/verification, comparison availability, extrema calculation, allowlist, lifecycle, cleanup, tests and supporting documentation. Small domain-level helpers are acceptable where they preserve architecture. Avoid new dependencies unless demonstrably needed and approved. Use synthetic data only for tests. Git writes require explicit scope authorization. DB1 and DB2 require separate, current authorization. Full-readonly live testing is not part of this remediation pack. No public data publication is authorized.
