# Prompt 12 - Complete offline and security re-audit

**Prerequisite:** 11 accepted. **Acceptance:** T06-T12, G01-G06. **Suggested commit:** `test: complete v3.1.2 offline security and evidence gate` (only if there are authorized changes).

## Objective

Review the resulting source independently of implementation summaries. Re-audit all protected boundaries and execute the complete offline suite from a clean isolated checkout of the candidate or an explicitly documented clean working-tree snapshot. No live SQL Server connections.

## Full static review

1. Inventory actual tracked files and all changes from baseline; read every changed file and relevant unchanged dependency; inspect all SQL execution paths and registered statements. Enumerate `.execute`, cursor acquisition, raw driver access, dynamic SQL builders and connection helpers. Confirm final validation of every driver execution, no arbitrary SQL, no `EXEC`, no discovered object/job invocation, no DDL/DML/admin/external query capability. Inspect parser edge cases (comments, quoted identifiers, multi-statement, forbidden constructs) without adding unrelated functionality. Report newly found safety defects and stop if material.
2. Review graph eligibility for every user-data execution path, mode policy hard ceilings, SQL timeouts and no scans in metadata modes. Check that allowlist, cleanup, partial/failure statuses, error sanitization and stage boundaries cannot be bypassed via CLI, Web or alternate entry points.
3. Inspect Web routes, method guards, same-origin/CSRF, host/loopback, action/database allowlists, single job, file browser, reparse/junction containment, controlled renderers, HTML escaping, comparison export and regeneration path handling. No arbitrary shell, remote Web deployment or debug exposure. No unsafe changes to security configuration defaults.
4. Audit all local vs publication artifacts and staged export copy, independent publication verifier, no raw sample/profile duplicates, source hash preservation, manifest file set and checksums, safe failure handling. Treat historical runtime evidence as private. Compare Git diff and staged changes against forbidden paths and configured secret patterns without printing actual values. No raw PII fixtures or unreviewed generated evidence in tracked files.
5. Confirm no runtime pytest import/invocation, except the explicit fixed-argv self-test; no shell=True/eval/exec introduced, no eager runtime directory creation, no source mutation by offline report regeneration/compare. Compile/import all production modules, parse JSON/TOML, check prompt pack checksum sets and version identity. Review docs and help for truthful updated behavior, no stale freeze claims.

## Execute offline gate

Use the actual CI workflow commands and documented developer self-test. Typical commands (adapt paths and flags to current project):

```text
python -B -m compileall -q src
python -B -m pytest -q -m "not live" -p no:cacheprovider
python main.py self-test
python -m mssql_database_documenter dry-run
python main.py --help
```

Use an isolated clean environment, synthetic settings as needed, explicit empty sentinel roots and no production `.env`. Verify application import/Flask app creation/help/dry-run/self-test create neither runtime root and attempt no DB connection; assert all registered SQL specs validate. Capture actual test counts/skips/subtests, Python/OS and commands, not historical numbers. Review any failure and distinguish harness issue from product issue with evidence; never report a rerun as a substitute for explaining an actual failure.

## Version and docs

If authorized, align `pyproject.toml`, package version and relevant user-facing docs with product v3.1.2 / proposed package 0.3.2 using the established version convention. Do not declare ready to freeze yet. Record candidate version and SHA; historical version/evidence remains intact. Review `Prompts/README.md` authority only after owner authorizes tracking pack; mark earlier generations historical, current pack active until completed, then executed/historical at final freeze. Do not edit original prompt content or checksums.

## Gate

Full offline suite and security review pass with no unresolved P0/P1/P2. If CI or live gates not yet run, report that explicitly. Provide actual source inventory, security execution-boundary table, clean-root evidence, changed-file list, test result, known limitations and candidate SHA. STOP.
