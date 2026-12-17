# Protected scope and explicit exclusions

Apply to every prompt. Implement only the smallest coherent changes needed to close B-01 through B-05 and directly related regressions; new material issues need documented severity and scope/owner direction. Do not hide safety issues.

| Preserve | Do not do |
|---|---|
| Existing Python/Flask/ODBC package architecture and operator workflow | Rewrite framework, language, UI, install new ERP, add SaaS/cloud or other database engines |
| Configured exact DB selection and sequential discovery; four modes | Auto-enumerate/guess targets, scan concurrent DBs, cross-school SQL join, follow remote references |
| Existing ReadOnlyCursor guard, least privilege, bounded SELECT-only metadata/data queries, thresholds/timeouts, cleanup | Write/admin/permission change, execute discovered SQL/SP/jobs, bypass guard, run full-readonly live, increase production limits or alter DB to make tests pass |
| Complete physical-column safety proof; accurate conservative coverage | Fabricate roots, assume empty catalogues prove absence without visibility evidence, blanket allow risky projections or arbitrary SQL |
| Positive publication contract, exclude/masked_only and aggregate_only/mask_unknown_text, source integrity, human review | Add raw mode, trust type labels alone, downgrade verifier, publish real artifacts, claim anonymization |
| Actual source identities, evidence scope, mode compatibility and observed structural comparison | Pretend two DBs are same, compare incompatible absent fields as zero, infer business logic equivalence or migration causality |
| Native profiling values, exact type/precision semantics and truthful definition provenance | Use float for exact numeric data, normalize SQL literals destructively, recompute old hashes from redacted text as authoritative |
| Local canonical evidence, explicit private publication derivative, offline versioned regeneration/comparison | Edit or backfill historical evidence, auto-export, silently use an incomplete source, public publication or transfer of private data |
| Local-only Web binding/origin/CSRF/allowlisted actions, path containment/junction/reparse, cancellation/lazy roots | Arbitrary shell/file/SQL endpoints, expose debug/remote UI, weaken safe path checks, import/help/self-test creating roots |
| Original historical prompt packs/reports/tests and CI scope | Delete/rewrite past results, change old checksums, remove/skip failing tests or weaken assertions |
| Owner's branches, worktree and deployment controls | Force push/reset/stash/clean, commit unrelated files, alter history, automatically merge/tag/release/deploy |

**Allowed when specifically authorized:** small additive versioned source/evidence contracts, necessary bounded registry metadata SELECTs, targeted domain helpers, tests, version/docs and sanitized report/checkpoint. Fresh separate DB1 and DB2 authorization, separate mode authorization, actual private evidence processing permissions, explicit branch/commit/push authorization. No real data publication in this pack. No production DB mutation or full-readonly live testing under any prompt.

Every prompt ends with a gate and STOP. A blocked gate is not PASS. Owner acceptance of a residual limitation cannot waive mandatory safety/privacy/functional proof. Read SOURCE_AUDIT_REFERENCE.md and EVIDENCE_AND_RETEST_POLICY.md.
