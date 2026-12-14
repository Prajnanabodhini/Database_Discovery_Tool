# Prompt 17 - Independent final fine-comb and v3.1.2 freeze gate

**Prerequisite:** 00-16 accepted. **Acceptance:** F01-F09 and all previous mandatory IDs. **Suggested commit:** `docs: record v3.1.2 final audit and freeze recommendation` (only with authorization).

## Objective

Independently audit final repository, prompt compliance, commit history, tests and live/export evidence. Do not copy the previous conclusion or accept PASS because the implementation report says so. The outcome may be NOT READY TO FREEZE.

## Full fine-comb review

- Pin actual candidate SHA, branch and upstream, clean/dirty state, merge base and baseline-to-candidate diff. Enumerate and read all tracked files, including production modules, tests, config, launchers, CI, HTML/CSS/JS, historical and current prompts, checksums and docs; report actual counts/lines, unreadable files and limitations. Verify pack integrity and historical prompts are preserved. Compare implementation and acceptance criteria with actual source and test evidence. Independently inspect all eight fixes, public entry points and protected scope. Identify regressions or new defects; assign severity, source lines, reproducer and required action.
- Audit every development commit: purpose, changed files, finding/acceptance IDs, focused tests, CI where applicable, SHA and authorized branch scope. Confirm no source changes hidden in documentation-only commits, no forbidden artifacts/secret material and no unrelated refactor. If checkpoints were not authorized or grouped, explicitly document reduced traceability rather than fabricating history.
- Rerun full offline suite, clean self-test/dry-run/import/help and registered SQL safety checks; recheck exact candidate Windows CI and all required steps. If code changes since live smoke, invalidate affected evidence and repeat relevant prompts. For documentation-only finalization, record candidate-to-final diff and verify no production/test changes; final SHA CI still required before any release recommendation. Verify version identity and prompt governance.
- Re-audit publication path across all artifact representations, independent verification, privacy policy, path containment, source preservation and clean-root behavior. Review actual DB1/DB2 authorized sequence and real smoke evidence from Prompts 14-16; distinguish unavailable historical logs or data, synthetic regressions, verified actual results, and residual risks. Never reconnect without authorization in this final review. Reconcile all acceptance IDs individually with evidence; no blanket PASS.
- Confirm README, safety model, runtime contract, operator guide, HTML checklist/help and `Prompts/README.md` reflect current behavior and status. Preserve historical reports and add explicit supersession references, not retroactive changes to results. If freeze succeeds and tracking authorized, mark v3.1.2 pack executed/historical; if blocked, leave status active/pending as appropriate. No automated release, tag, merge, deployment, data publication or database change.

## Final decision rule

Declare `MSSQL DOCUMENTATION TOOL v3.1.2 - READY TO FREEZE` only when every mandatory acceptance ID has evidence, all eight findings closed, no unresolved P0/P1/P2, current candidate code has green full offline and Windows CI, both authorized live gates and real smoke pass, source/secret checks clear, and remaining lower-priority limitations are disclosed and accepted. Otherwise declare `MSSQL DOCUMENTATION TOOL v3.1.2 - NOT READY TO FREEZE` and list exact blocking IDs, owners/actions and evidence needed. A missing live authorization is a blocked gate, not failure of the product and not a PASS.

## Required final report

- Executive verdict, current version/branch/SHA, baseline, source inventory and review limitations.
- Finding-by-finding closure table with source/test references, severity, regression and acceptance IDs.
- Per-prompt ledger and per-commit evidence; actual CI run links, offline counts, live and smoke results (sanitized).
- Final changed-file list, protected scope verification, privacy and database safety evidence, residual limitations, explicit no-publication/no-deployment note.
- Exact operator steps to review/merge/tag/release if desired, clearly marked as separate future authorization. Do not perform those operations.

Use `FINAL_FREEZE_CHECKLIST.md` and `IMPLEMENTATION_REPORT_TEMPLATE.md`. STOP after delivering the report and recommendation.
