# Prompt 13 - Windows CI and exact candidate gate

**Prerequisite:** 12 accepted. **Acceptance:** T13-T16. **Suggested commit:** `docs: record v3.1.2 offline and Windows CI gate` (only if authorized).

## Objective

Prove the repaired code candidate passes the established Windows/Python 3.11 offline GitHub Actions gate on its exact SHA. Local green tests cannot substitute for GitHub CI.

## Actions

- Check workflow `.github/workflows/test.yml`, event triggers, Python and dependency setup, clean-root assertion, compile/import, live-test exclusion and full offline regression command. Preserve Windows coverage, actual symlink/junction tests and no secrets/SQL access. No workflow weakening, fake workflow result, forced green, or unapproved use of production credentials.
- Record code candidate SHA, branch, clean state, diff, previous commits and local results. If authorized, commit/push only intended source/tests/docs/pack files to the agreed remediation branch. If not authorized or no GitHub access, report BLOCKED and provide exact commands for owner action; do not claim CI ran.
- Verify GitHub Actions run ID, job name, trigger, head SHA, start/end status, conclusion, actual test step and no-runtime-evidence assertion. Retrieve sanitized logs when available; if unavailable, say so and distinguish verified step status from test counts. A green run for a different SHA is not sufficient. A workflow run queued/in-progress is not PASS.
- If red, identify actual failure, return to relevant implementation/test prompt, fix narrowly, rerun offline suite and exact-SHA CI. Document superseded candidates. Do not run DB1/DB2 until this gate passes.
- Any subsequent code change invalidates this exact-SHA gate; rerun offline/CI and assess whether live/export evidence must be repeated. Documentation-only finalization may use a separately identified SHA with verified zero production/test changes; final merged code tree and CI must be checked before any final release action. Merge/tag/deploy not authorized here.

## Gate

Verified green Windows/Python 3.11 workflow on candidate implementation SHA; all required steps successful; no live connection or tracked runtime data. If GitHub CI cannot be verified, STOP with BLOCKED. Return link, SHA and summary; no live action in this prompt.
