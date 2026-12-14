# v3.1.2 Prompt Pack Governance Errata

Date recorded: 2026-12-15 (Asia/Calcutta)

This errata is external to the checksum-protected
`SchoolERP_MSSQL_Documenter_v3_1_2_Remediation_Prompt_Pack`. It clarifies two
cross-reference mistakes in `00_START_HERE.md` without changing the original
pack, its manifest, or its checksums.

## Authoritative sequence corrections

1. `00_START_HERE.md` item 7 says Prompts 13 and 14 are the separate live
   database authorization gates. The authoritative execution table and the
   numbered prompt files establish that the live gates are:
   - Prompt 14: separately authorized DB1 validation.
   - Prompt 15: separately authorized DB2 validation.
   - Prompt 13 remains the Windows CI and exact-candidate gate.
2. `00_START_HERE.md` item 8 says Prompt 16 produces the freeze
   recommendation. The authoritative execution table and numbered prompt files
   establish that:
   - Prompt 16 is the export, regeneration, and comparison smoke gate.
   - Prompt 17 is the independent final fine-comb and freeze gate.

## Required interpretation

Use the numbered prompt files, `ACCEPTANCE_MATRIX.md`, and the execution table
in `00_START_HERE.md` as the authority for the sequence:

`13 CI -> 14 DB1 -> 15 DB2 -> 16 smoke -> 17 final freeze`

This errata does not waive any authorization gate, acceptance criterion,
protected invariant, stop condition, or prohibition. It does not authorize a
database connection, Git write, export, merge, release, or deployment.

## Integrity rule

Do not edit the original prompt-pack files to apply these corrections. The
pack remains historical/contract evidence with its original byte-level
checksums. Record execution results and later clarifications in current reports
or external governance documents only.
