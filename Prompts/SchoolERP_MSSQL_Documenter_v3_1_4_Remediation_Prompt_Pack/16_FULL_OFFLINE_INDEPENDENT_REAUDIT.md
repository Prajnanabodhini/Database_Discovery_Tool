# Prompt 16 — Complete offline independent re-audit

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [15_VERSION_DOCUMENTATION_AND_CURRENT_STATUS.md](15_VERSION_DOCUMENTATION_AND_CURRENT_STATUS.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-02, DB-03, DB-04, DB-05, DB-06, DB-07, DB-08, DB-09, R-01, R-02, R-03  
**Primary inspection scope:** Fresh isolated full current candidate; all code/tests/docs/security boundaries.  
**Mandatory acceptance:** O01–O12 (12 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Challenge the combined implementation independently, using a fresh isolated candidate without private files or live services. Re-audit all prior and new boundaries; do not just trust test counts.

## Finding and evidence references

- **DB-01:** Guard file access across validation/use (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f).
- **DB-02:** Authenticate and authorize the local operator (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19).
- **DB-03:** Contain all run descendant reads (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886).
- **DB-04:** Minimize SQL Agent metadata persistence (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a).
- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).
- **DB-06:** Spreadsheet-safe serialization contract (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e).
- **DB-07:** Make SQL Agent scope separate and explicit (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6).
- **DB-08:** Bound comparison resources and cached results (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd).
- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).
- **R-01:** Complete indirect read dependency proof (P1); Independent audit.
- **R-02:** Gate every comparison by positive evidence (P2); Independent audit.
- **R-03:** Separate permission identity from absence proof (P2); Independent audit.

## Work instructions

- Freeze a candidate source manifest with exact file hashes (including actual influence sources/tests/config/workflow) and check no private files or .env/output/git_export in candidate. Record branch/base/dirty state. Use fresh isolated checkout and authorized test dependencies.
- Run dependency sanity, compileall, import, help/version, registered query dry-run, fixed self-test and independent full offline runner. Record commands, runner, actual counts, skips/xfails, subtests and exit values; confirm no live markers, driver connections or unintended roots.
- Review all read-only SQL execution and scope final boundary, allowlist, TLS, Agent, data dependency proof, lifecycle, cleanup and mode ceilings. Mock no-call negative and eligible positive at real stage owners.
- Review operator auth/CSRF/Host/origin/action controls, guarded stable file handles/run manifest, containment/reparse, unauthorized access, worker admission/budgets and private cache/outputs. Validate platform-specific safety and absence of alternate bypass paths.
- Review publication: typed, reviewed authorization, sensitive precedence, sample policies, header/cell encoding, independent staged verification, manifest/checksum/atomicity, source invariants, derivative exclusion and sanitized logs. Check malicious-looking and benign synthetic fixtures without real attack or sensitive material.
- Review producer/loader comparison contract, invalid/duplicate/partial evidence, limited coverage, history vs cross-school pair, fingerprint versions, exact-vs-estimated, counts/output reconciliation. Verify secure legacy readers and no source mutation.
- Review tracked tree for forbidden private files, source/test/documentation and histories; report heuristics limitations, never print possible secrets. Verify old and new prompt packs; no application or test edits during independent read-only re-audit unless new issue requires reopening owning prompt.
- Resolve all newly identified substantive findings or HOLD. No exceptions silently converted to PASS; report evidence references and exact candidate fingerprint. Candidate must be accepted before CI/commit decision.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| O01 | Isolated candidate inventory, exact hashes, platform and dependency state recorded. | NOT_RUN |
| O02 | Compile/import/help/version/dry-run pass with no driver connection. | NOT_RUN |
| O03 | Full actual fixed self-test and independent offline suite green, no invalid skip/xfail. | NOT_RUN |
| O04 | SQL scope, TLS, Agent, proof, lifecycle and mode boundaries independently reviewed. | NOT_RUN |
| O05 | Authentication/session/route/containment and platform-specific file controls reviewed. | NOT_RUN |
| O06 | Comparison resources, guarded worker, cache and failure cleanup challenged. | NOT_RUN |
| O07 | CSV/header and publication proof/privacy/counters/atomicity reviewed with synthetic cases. | NOT_RUN |
| O08 | Comparison evidence, absence, history and full export reconciliation independently challenged. | NOT_RUN |
| O09 | No private files/roots/logs accidentally created or secret values emitted. | NOT_RUN |
| O10 | All 12 finding dispositions backed by red/green or independent source evidence; no open P0/P1/P2. | NOT_RUN |
| O11 | All prior protected historical hashes unchanged; pack integrity confirmed. | NOT_RUN |
| O12 | Actual candidate manifest and retest scope recorded; no DB or external scan during this gate. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Independent offline verdict only; stop. Reopen owning prompt if any P0/P1/P2.

Do not begin [17_WINDOWS_CI_AND_EXACT_CANDIDATE.md](17_WINDOWS_CI_AND_EXACT_CANDIDATE.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
