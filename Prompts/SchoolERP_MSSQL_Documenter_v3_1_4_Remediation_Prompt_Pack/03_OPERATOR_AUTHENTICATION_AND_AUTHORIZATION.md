# Prompt 03 — Operator identity, dashboard authority and session security

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [02_BASELINE_AND_GUARDRAILS.md](02_BASELINE_AND_GUARDRAILS.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-02  
**Primary inspection scope:** web/app.py, security.py, api.py, routes.py, compare_api.py, templates, job_manager.py, config and tests.  
**Mandatory acceptance:** A01–A10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Enforce a real operator authorization boundary, not just loopback or CSRF. Keep the existing localhost workflow and avoid a new public service or arbitrary actions.

## Finding and evidence references

- **DB-02:** Authenticate and authorize the local operator (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19).

## Work instructions

- Define the deployment trust model: school workstation, same-user/admin trust, multi-user/local clients. Select an owner-reviewed local operator authentication design with secure bootstrap, no credential in URL, process arguments, logs, generated artifacts, source or browser referrer. Prefer OS-bound/per-user controls where available; document residual trust assumptions.
- Require an authenticated authorized operator before rendering private pages, run lists, raw/preview/download, configuration, health details containing private state, comparison reads/exports, job start/status/cancel, regeneration, Git-export and any future path. A minimal unauthenticated login/health route must carry no evidence. Use centralized guard and explicit default denial.
- Preserve loopback bind/Host restrictions, origin and CSRF defenses, strict cookies/security headers, allowlisted fixed actions and one discovery job. Issue/rotate CSRF independent of authentication; invalidate session on logout/expiry; handle direct local non-browser clients and requests without authorization safely.
- Generate unique transient secret/session material with a well-defined expiry and scope. Do not loosen protections in testing mode; fixture authentication must exercise the real guard. Scope comparison IDs/results and job ownership to authenticated sessions or equivalent approved single-operator boundary.
- Bind browser usage to the startup identity without broad permission grants. Authorization failures must be generic, not reveal private paths, user identity, SQL settings or whether protected objects exist. No arbitrary SQL, shell, file, or worker commands exposed.
- Update operator-facing configuration, startup and logout instructions, including how to recover/restart safely; preserve supported local UX. No public deployment, account/password change, or credentials created in real environment.
- Add explicit route inventory tests and a positive logged-in end-to-end synthetic smoke; inspect request guards for all HTTP methods and production app settings. Preserve prior CSRF/Host/origin rejection tests.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| A01 | Owner-approved threat model and local authentication mechanism documented, including residual same-user trust. | NOT_RUN |
| A02 | Unauthenticated operator cannot access private pages or any evidence API. | NOT_RUN |
| A03 | Unauthenticated job, cancel, comparison, export and regeneration requests are denied without work. | NOT_RUN |
| A04 | Authenticated authorized client can perform the existing fixed safe actions and file browsing. | NOT_RUN |
| A05 | Session bootstrap/rotation/expiry/logout operate correctly; secrets absent from URL/log/artifacts. | NOT_RUN |
| A06 | Host, loopback, CSRF, Origin and action allowlist regressions pass. | NOT_RUN |
| A07 | Job and comparison results do not cross unauthorized session/scope; stale or guessed IDs are rejected. | NOT_RUN |
| A08 | Production-mode guards exercised; test mode cannot silently disable auth. | NOT_RUN |
| A09 | Error/status responses sanitized and non-sensitive; unauthorized request makes no database/worker call. | NOT_RUN |
| A10 | No remote listener or arbitrary action introduced; behavior and tests trace to DB-02. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Deliver authorization design and route matrix, code/test differences, actual tests; stop.

Do not begin [04_GUARDED_FILE_AND_RUN_ARTIFACT_ACCESS.md](04_GUARDED_FILE_AND_RUN_ARTIFACT_ACCESS.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
