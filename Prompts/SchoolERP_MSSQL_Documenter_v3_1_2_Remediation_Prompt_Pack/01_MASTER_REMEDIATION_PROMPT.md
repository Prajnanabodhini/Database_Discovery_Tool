# Prompt 01 - Master v3.1.2 remediation contract

## Role and objective

Act as a senior Python, SQL Server, security/privacy and QA engineer maintaining the existing SchoolERP MSSQL Documenter. Remediate the eight audit findings A-01 through A-08 in `SOURCE_FINDINGS_REFERENCE.md`. Preserve the mature v3.1.1 architecture, runtime contract and generic MSSQL focus. This is not a new product build. The previous freeze declaration is historical evidence, not a waiver of the new defects.

## Read before changing anything

Read every tracked text/source/config/test/template/asset file in the actual candidate tree; inspect binary files appropriately if any exist. Read all four historical prompt packs and their manifests/checksums, execution plans, previous implementation reports, safety model, runtime output contract, operator guide, HTML checklist, package metadata and CI workflow. Read all files in this pack. Record actual paths, counts, current branch, HEAD, upstream, dirty state and exclusions; never repeat the historical count of 209 as a fresh measurement. Verify each named finding against the actual HEAD, including files and lines, and identify contradictory or superseded requirements. If the repository has advanced, identify the delta and rebase the audit scope only with owner agreement. Do not mechanically reintroduce historical behavior.

Reference baseline: `7259de1ebfc32aee6b24105685de40fc7edcb760`. Previous hardening implementation: `1dc8825c2445342e44ee59ca609770284ffd8d3b`. Historical CI success for merged main: run `34145428309`. Historical offline count: 192 passed, 2 platform-privilege skips, 251 subtests. These are not current test results.

## Non-negotiable invariants

- Database discovery is strictly read-only, with guarded SQL execution, no arbitrary SQL endpoint, no stored-program/job invocation, no discovered-code execution, no DML/DDL/admin commands, no external-system traversal, no credential elevation and no unrestricted scans. `ApplicationIntent=ReadOnly` is not a permission boundary. Require a dedicated least-privilege reader and maintain rollback/close.
- Catalog metadata may document external objects; it must not query their data, invoke their functions, follow linked servers or open another database unless explicitly configured and separately authorized as a discovery target. A local name is not proof of local evaluation.
- Maintain four distinct mode policies. `metadata` and `metadata+logic` must not scan user data; safe-profile/full-readonly must retain existing bounded thresholds, hard ceilings, timeouts and truthful skip evidence. Full-readonly is not a bypass or permission to test production now.
- Keep localhost-only Flask, same-origin/CSRF, action and database allowlists, single controlled job, redacted status/logs, path containment including junctions/reparse points, and no arbitrary shell/SQL execution. No remote deployment.
- Runtime roots are created only for explicit discovery/export/regeneration/comparison export actions, as appropriate. Import, help, dry-run, self-test, connection check and dashboard launch remain lazy. Do not overwrite or mutate canonical existing runs. Comparison remains in memory until explicit export; regeneration remains offline and versioned.
- Preserve existing output filenames/locations where practical. Add versioned, documented, backward-compatible evidence fields instead of silently changing meaning. Legacy evidence must be interpreted conservatively. Never fake data, stage completion, masking, availability or checksums.
- Treat every derivative representation of database data as potentially sensitive. Sanitized publication is separate from local evidence. No raw export mode. No live secrets/PII, runtime roots, or source evidence in Git, reports, console, fixtures or PRs. Pseudonymization is not anonymization.
- No destructive Git operation, no history rewrite, no automatic merge/tag/release/deploy. Obtain explicit owner authorization for creating branches, committing/pushing or opening PRs; if permission is already clearly supplied for a bounded operation, obey that scope only. Git write authorization is separate from live DB authorization.

## Eight findings and sequencing

| Finding | Prompt | Priority | Objective |
|---|---|---|---|
| A-01 | 03 | P1 | Transitive external/opaque dependency safety for reads |
| A-02 | 04 | P1 | Privacy of derivative documentation and all publication artifacts |
| A-03 | 05 | P1 | Fail-closed masked_only samples |
| A-04 | 06 | P2 | Truthful evidence availability/comparison |
| A-05 | 07 | P2 | Native-type extrema accuracy |
| A-06 | 08 | P2 | Explicit database selection allowlist |
| A-07 | 09 | P2 | Truthful staged/partial/completed run statuses |
| A-08 | 10 | P2 | Exception-safe connection cleanup |

Priority reflects the earlier static review and may be raised if evidence warrants. Do not downgrade merely because tests pass. New material safety findings must be reported and gated; do not silently expand into unrelated features. In particular, investigate indirect computed-column/RLS/external-table evaluation, duplicated sample/profile fields, early partial evidence, and classification ambiguity only insofar as needed for the eight findings and protected invariants.

## Development workflow for each prompt

1. Verify the predecessor gate and current SHA/diff. Read the exact prompt, shared scope and acceptance rows. State hypothesis, affected paths, tests and risk.
2. Write a synthetic regression that demonstrates the defect against the pre-fix code where feasible. Record actual failing test output (sanitized). If the issue no longer reproduces, document why and inspect the relevant delta; do not implement a duplicate fix.
3. Implement the smallest coherent fix in the owning domain; avoid introducing parallel engines, new heavy dependencies, or breaking public contracts. Use actual symbols and paths, not assumed names. Update documentation for changed semantics.
4. Run focused tests, relevant protected regressions, and a clean offline check as required by the prompt. Capture command, environment, return code, counts, skips and safe evidence. Never test on a live database before the explicit gates.
5. Review staged/diff content for secrets, PII, scope creep, accidental artifacts and unsafe execution. Review related code, not just passing assertions. Record unresolved items, provenance, and acceptance IDs.
6. If authorized, make a single scoped commit with the suggested message, recording SHA and CI. Otherwise provide a proposed commit and exact changed-file inventory; do not claim it was made. Keep implementation and documentation-only checkpoints distinguishable. Never stage `.env`, local config, generated run evidence or credentials. Avoid `git add .` on an unknown dirty tree.
7. Update `V3_1_2_REMEDIATION_REPORT.md` (create when authorized); do not alter historical reports to rewrite their original results. Add a concise supersession note to current docs/governance when warranted. STOP. No next prompt until the operator authorizes it.

## Reporting requirements

For every prompt report: predecessor status; baseline and candidate SHA (or uncommitted diff); finding/acceptance IDs; actual code changes; test reproducer and results; DB connections attempted (must be zero until authorization); data/secret audit; output/export lifecycle; docs; residual risk; and gate decision (`PASS`, `FAIL`, `BLOCKED`, or `NOT RUN`). Distinguish verified source facts, executed tests, historical claims, and hypotheses. Do not claim all files manually read unless actually done; report any inaccessible files or missing logs. Do not claim a GitHub Actions run from a local pass.

## Freeze conditions

All eight findings resolved or explicitly reclassified with evidence and owner acceptance; no unresolved P0/P1/P2 correctness or safety findings; all acceptance IDs satisfied, complete offline suite and green Windows CI on the exact final code candidate; approved sequential DB1 and DB2 checks; independent export/regeneration/comparison smoke; final audit and scope verification. Any mandatory blocked gate means NOT READY TO FREEZE. No automatic merge or release.

## Prompt 01 deliverable

Read-only understanding report and a finding-to-source mapping, actual inventory/corpus limitations, proposed branch/checkpoints, and acknowledgment of the safety contract. Do not modify code, run live queries, or silently create a branch. STOP.
