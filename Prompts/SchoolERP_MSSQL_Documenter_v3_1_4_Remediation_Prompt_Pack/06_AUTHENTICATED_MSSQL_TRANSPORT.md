# Prompt 06 — Authenticated encryption and safe connection configuration

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [05_SQL_AGENT_SCOPE_AND_SECRET_MINIMIZATION.md](05_SQL_AGENT_SCOPE_AND_SECRET_MINIMIZATION.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-05  
**Primary inspection scope:** config.py, connection.py, .env.example, CLI/Web config displays, OPERATOR_RUN_GUIDE, SAFETY_MODEL, tests.  
**Mandatory acceptance:** L01–L10 (10 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Require authenticated transport for supported remote SQL connections by default and reject insecure configuration before connection. Keep local SQL deployment working only through a safe documented decision, not silent trust bypass.

## Finding and evidence references

- **DB-05:** Secure authenticated SQL transport (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269).

## Work instructions

- Review all connection string builders, authentication modes, driver selection, TLS settings, CLI/Web configuration paths and default examples. Secure defaults must request encryption and server certificate validation; ensure effective ODBC options rather than cosmetic config fields.
- Reject remote or unclassified endpoints requesting no encryption or trust bypass before any connection, reservation or job. Treat ambiguous host aliases, named instances and network addresses conservatively; do not assume strings denote local trust. If an exceptional strictly local configuration is necessary, seek specific owner decision, document residual exposure and keep it explicit and narrow. No remote insecure override by default.
- Preserve Windows integrated authentication and approved SQL authentication with no credential disclosure. Do not create/install certificates, change server policy, authentication permissions or secret stores. Explain how owner validates trust chain and hostname using supported SQL Server/ODBC configuration; operator handles actual changes outside this implementation.
- Centralize validation in config and actual connection boundary, including test-connection and all discovery modes. Do not silently downgrade when certificate or encryption negotiation fails. Return sanitized reason codes and no raw connection string, credential or server details.
- Preserve allowlist, timeout, autocommit false, rollback/close once and primary failure behavior. Explicitly differentiate connection failure from unknown compatibility; truthful dry-run makes no connection.
- Regression-test default ODBC flags, rejected settings, alias/unknown endpoints, positive verified configuration with mocked driver, certificate validation failure with no retry/downgrade, log/config sanitization and cleanup.
- Document secure setup, migration from existing insecure env values and owner-specific decisions. Actual DB1/DB2 readers and TLS must be verified before live gates.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| L01 | Settings/default environment contract requests encryption and server certificate validation. | NOT_RUN |
| L02 | Every connection string path uses effective secure ODBC flags. | NOT_RUN |
| L03 | Remote/unknown insecure configurations rejected before driver call/reservation. | NOT_RUN |
| L04 | No automatic downgrade or retry after verification failure. | NOT_RUN |
| L05 | Explicit local compatibility decision documented without broad insecure override or server change. | NOT_RUN |
| L06 | Integrated and SQL authentication supported; logs/errors never contain credentials/connection string. | NOT_RUN |
| L07 | Allowlist/timeout/autocommit/rollback-close primary-error tests pass. | NOT_RUN |
| L08 | CLI/Web/test-connection share guard and truthful dry-run; no DB connected. | NOT_RUN |
| L09 | Operator guide documents certificate trust and owner responsibility, not bypass instructions. | NOT_RUN |
| L10 | DB-05 trace includes default, negative, error and positive mock tests. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Submit secure transport contract and compatibility note. Do not alter real .env or certificates.

Do not begin [07_INDIRECT_COMPUTED_READ_PROOF.md](07_INDIRECT_COMPUTED_READ_PROOF.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
