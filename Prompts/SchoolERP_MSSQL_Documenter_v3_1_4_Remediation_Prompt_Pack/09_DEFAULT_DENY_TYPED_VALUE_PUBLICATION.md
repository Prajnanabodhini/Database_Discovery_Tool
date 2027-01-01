# Prompt 09 — Privacy-first publication and reviewed typed values

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [08_SPREADSHEET_SAFE_CSV_CONTRACT.md](08_SPREADSHEET_SAFE_CSV_CONTRACT.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-09  
**Primary inspection scope:** config.py, profiling policy/sensitivity, publication_contract.py, git_export.py, evidence_safety.py, reports/UI, tests.  
**Mandatory acceptance:** P01–P12 (12 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Extend the v3.1.3 typed-native validation: a value valid for a SQL type is not necessarily safe to share. Unknown sensitivity must be masked or omitted unless an independent reviewed publication authorization specifically permits an exact value field.

## Finding and evidence references

- **DB-09:** Default deny exact values without reviewed publication authorization (P2); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580).

## Work instructions

- Introduce or strengthen a default-deny publication policy. Choose owner-reviewed conservative default (aggregate-only or equally restrictive policy); retain four documented profile/sample combinations with clear versioned behavior and compatibility. Unknown, sensitive, conflicting, malformed or unavailable proof never preserves exact value-bearing extrema/distribution labels.
- Separate sensitivity classification from publication authorization. Exact typed values require authoritative type/lexical/range/precision/provenance evidence AND explicit per-column/per-value-field reviewed non-sensitive publication authorization. No inference from neutral names, type validity, legacy status, SIDs, existing masks or human-review banner.
- Preserve stricter precedence for Credentials/PII, masking and sample payload policy (masked-only independently transforms every nonempty cell; exclude omits). No raw sample values, definitions, SQL Agent commands, comparison/private reports or uncontracted files in Git derivatives.
- Validate source manifest/checksum/inventory and authoritative catalogues; refuse conflicts, duplicate IDs, stale/tampered evidence and unsupported legacy projections. No automatic upgrades of historical run proof.
- Implement independent staged verifier (reparse actual staged bytes, including headers from 08), policy counters, source integrity and atomic final handoff. Publication and classification metadata must not leak values or identifiers beyond authorized scope. Never auto-publish or commit a derivative.
- Test unknown integer/decimal/money/bit/date/time/float/text and low-cardinality labels using safe synthetic values; reviewed allowlisted valid typed positives; unreviewed, conflicting, malformed, formula-shaped, stale or missing proof negatives. Repeated approved distribution values still supported, but value-bearing labels protected.
- Ensure regenerated README/manifest/summary reflect policy, omitted evidence, provenance version and human review still mandatory. Explicit private review only in later gates.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| P01 | Default policy does not preserve any exact Unknown value-bearing typed extrema or distribution label. | NOT_RUN |
| P02 | Separate reviewed non-sensitive publication authorization documented and enforced per column/field. | NOT_RUN |
| P03 | Typed validation retains exact native lexical/range/scale/time/precision/provenance verification. | NOT_RUN |
| P04 | Sensitive/credential/mask precedence unchanged; sample exclude/masked-only safe. | NOT_RUN |
| P05 | All supported SQL type families tested with reviewed positives and unreviewed/invalid negatives. | NOT_RUN |
| P06 | Repeated distribution handling remains correct with protected labels. | NOT_RUN |
| P07 | Source admission rejects malformed, stale, duplicate, conflicting or incomplete provenance. | NOT_RUN |
| P08 | Independent staged verifier rejects policy or checksum/header/data tampering. | NOT_RUN |
| P09 | All four profile/sample combinations tested; no uncontracted or private derivative paths. | NOT_RUN |
| P10 | Atomic failure/source preservation and no overwrite of existing destination tested. | NOT_RUN |
| P11 | Legacy artifacts not promoted, changed or automatically republished. | NOT_RUN |
| P12 | Documentation, UI, counters and publication version consistent; DB-09 traced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Report policy decision and independent verifier evidence. Do not export or share real data.

Do not begin [10_COMPARISON_EVIDENCE_REJECTION_AND_DELTAS.md](10_COMPARISON_EVIDENCE_REJECTION_AND_DELTAS.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
