# Prompt 02 - Baseline, reproducibility and guardrails

**Prerequisite:** Prompt 01 accepted. **Finding scope:** A-01 through A-08. **Acceptance:** B01-B06.

## Objective

Establish a trustworthy baseline with no code changes. Separate historical evidence from new execution. Use a clean isolated checkout or worktree only if authorized; protect the owner's active files.

## Actions

- Record `git status --short --branch`, `git rev-parse HEAD`, `git log --oneline --decorate -n 20`, branch/upstream and `git diff --stat`; inspect tracked inventory with `git ls-files`. Do not reset, stash, clean, checkout over or overwrite existing user changes. If untracked pack files exist, identify them explicitly. Verify pack checksums (see `PACK_CHECKSUMS.sha256` and manifest) without modifying content.
- Confirm whether baseline SHA is ancestor of HEAD and inspect intervening changes. Verify version identity in `pyproject.toml` and package `__init__.py`; record current Python, OS, ODBC driver availability without logging host credentials.
- Establish a sanitized test environment in an isolated directory. No real `.env`, no MSSQL settings or production secrets passed to tests. Do not leak inherited env values; report variable names only if necessary. Use synthetic test data and temporary roots. Ensure test dependencies installed only in an approved isolated environment.
- Read `.github/workflows/test.yml`. Run its actual offline commands, plus explicit self-test and CLI dry-run in a clean environment. Adapt commands to documented entry points if they have changed. Do not run any live-marked test or connection test. Typical examples: `python -B -m compileall -q src`, `python -B -m pytest -q -m "not live" -p no:cacheprovider`, `python main.py self-test`, `python -m mssql_database_documenter dry-run` (verify command syntax first). Suppress/clean only your own temporary build files; do not delete user data.
- Verify import, help, dry-run, self-test and app construction make no DB calls and create no repository-level output/export roots. Existing runtime folders, if any, are not evidence of a failure; use isolated empty sentinel roots.
- Inspect latest available CI status for exact HEAD, job steps and logs if available. Record unavailable logs or status, do not invent. Baseline failures are distinct from introduced regressions.
- Prepare one synthetic red/green reproducer per finding. At this stage, use temporary harnesses or notes; do not commit changes without authorization. Include nested view graph, full derivative export canary, unknown sample, unavailable catalogue, numeric extrema, database override, staged completion and cleanup exceptions.
- Verify protected surface inventory: query registry, actual execute sites, runtime subprocess use, web endpoints, filesystem writes, privacy artifacts, mode policies and current tests. Record gaps explicitly.

## Gate

PASS when baseline is reproducible, corpus and findings traced, offline baseline results captured (pre-existing failures explicitly recorded and approved for remediation), no live connections or evidence leaks, and owner has approved a safe working scope. If environment/dependencies prevent execution, record BLOCKED rather than manufacturing a green baseline. No implementation changes. If owner authorizes a branch, use the proposed `v3.1.2-remediation` or agreed name; never modify main directly by default.

Suggested checkpoint (only if authorized and nonempty): `docs: establish v3.1.2 remediation baseline`.

Deliver baseline report, exact commands, test results and blockers; STOP.
