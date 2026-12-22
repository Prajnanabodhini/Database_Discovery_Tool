# Prompt Authority and Supersession Index

This file is the authority index for every prompt generation stored directly
under `Prompts/`. It determines whether a prompt set is an active instruction
source or retained historical evidence.

| Prompt set | Status | Can be executed now? |
|---|---|---|
| `SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack` | ACTIVE / SEQUENTIAL EXECUTION IN PROGRESS | Yes, only the next explicitly authorized prompt |
| `SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack` | EXECUTED / HISTORICAL | No |
| `MSSQL_DB_Documentation_Prompt` | HISTORICAL | No |
| `REPAIR_AND_LAYMAN_UI_IMPLEMENTATION_PLAN.md` | EXECUTED / HISTORICAL IMPLEMENTATION PLAN | No |
| `SchoolERP_MSSQL_Documenter_v3_WebUI_Prompt_Pack` | HISTORICAL / SUPERSEDED | No |
| `V3_PROMPT_PACK_SEQUENTIAL_EXECUTION_2026-09-05.md` | HISTORICAL EXECUTION RECORD | No |
| `SchoolERP_MSSQL_Documenter_v3_1_Remediation_Prompt_Pack` | EXECUTED / HISTORICAL IMPLEMENTATION SPEC | No |
| `SchoolERP_MSSQL_Documenter_v3_1_1_Hardening_Prompt_Pack` | EXECUTED / HISTORICAL | No |

Historical prompts and execution records are evidence, not current
instructions. Keep them for provenance and auditability; do not delete them.
They must not be used to revert the current implementation to an earlier
prompt generation's architecture or behavior.

The v3.1.3 remediation pack is the current authority and must be executed in order,
one owner-authorized prompt at a time. Its target is product v3.1.3 / package `0.3.3`;
the version identifies a candidate and is not a release or freeze approval. Prompts
11-17 retain the complete offline, exact-SHA Windows CI, separately authorized live,
private offline smoke and final audit gates. The checksum-protected pack is immutable;
implementation status belongs in the sanitized remediation report, not in pack files.

The v3.1.2 remediation pack completed its sequential gates and independent final
fine-comb. It is retained as executed historical specification and evidence for
findings A-01 through A-08; it is not a currently executable instruction source.
The freeze recommendation and accepted limitations are recorded in
`V3_1_2_REMEDIATION_REPORT.md`. Earlier prompt generations likewise remain
historical and cannot override the implemented protected scope.

Two numbering cross-reference mistakes in the checksum-protected
`00_START_HERE.md` are clarified by
`V3_1_2_PROMPT_PACK_ERRATA.md`. The original pack remains immutable: Prompt 13
is CI, Prompts 14 and 15 are the separate DB1/DB2 live gates, Prompt 16 is the
offline smoke gate, and Prompt 17 is the final freeze gate.

The v3.1.1 hardening pack completed its original sequence and the authorized
Prompt 07, 09, 10, and 15 corrective cycle on 2026-09-07. The repaired
candidate passed its local gates and Windows/Python 3.11 CI. The pack is
retained as historical specification and execution provenance, not as a
currently executable prompt source. Current release evidence is recorded in
`V3_1_1_HARDENING_REPORT.md`.
