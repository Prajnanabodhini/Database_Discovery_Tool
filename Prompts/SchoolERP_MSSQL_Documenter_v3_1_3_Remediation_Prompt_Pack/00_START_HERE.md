# SchoolERP MSSQL Documenter v3.1.3 — Start here

**Purpose:** A focused post-merge remediation cycle closing five independently reproduced defects in v3.1.2, not a rewrite, new ERP implementation, deployment or declaration of safety.

**Repository:** Prajnanabodhini/Database_Discovery_Tool  
**Audited reference:** main at `f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b` (17 Dec 2026).  
**Proposed branch:** `v3.1.3-remediation`, only with authorization and from a verified accepted base.  
**Release target:** product v3.1.3; proposed Python package version 0.3.3 (verify existing convention).  
**Project objective:** trustworthy, private documentation and offline structural comparison of the two independently deployed School ERP databases for subsequent unification. DB1 and DB2 are aliases until the owner privately confirms their mapping; never assume DB1 is Chikhali or Shirgaon.

## Use the pack

1. Extract the complete ZIP, validate PACK_MANIFEST.json and PACK_CHECKSUMS.sha256 (see VERIFY_PACK.md), and preserve the pack's bytes. Read this file, master, protected scope, source audit, acceptance matrix, evidence/retest policy, and all numbered prompts. Copy into Prompts/ only if tracking is authorized, without changing historical packs.
2. Start the coding agent at the actual repository checkout, not a guessed or reconstructed tree. Check all relevant AGENTS.md instructions. Do not paste credentials, environment files, real database rows, private outputs, logs or connection strings in chat or public Git.
3. Paste the instruction below. Authorize exactly one numbered prompt at a time. Prompt 00 is orientation; 01 and 02 are read-only/offline preflight, not application fixes.
4. After each prompt, inspect the handoff and explicit PASS/FAIL/BLOCKED/NOT RUN results. Record it using IMPLEMENTATION_REPORT_TEMPLATE.md. Stop on a failed gate, fix the smallest relevant problem, invalidate dependent evidence and repeat as directed; never skip ahead.
5. Prompts **13 and 14** are separate DB1/DB2 live authorization gates. Prompt 12 is offline Windows candidate CI. Prompts **15 and 16** are offline real-evidence smoke tests; Prompt **17** is the independent final freeze gate. The numbered files and acceptance matrix are authoritative.
6. A green CI job, a historical PASS, a staged commit, or a report asserting 100% completion is not sufficient. Retest the exact final source, prove the new defects are closed and retain actual evidence.
7. Prompt 17 issues a recommendation only. It never authorizes merge/tag/release/deployment/publication/DB mutation or Git write.

### First instruction to paste

> Read the entire SchoolERP MSSQL Documenter v3.1.3 remediation prompt pack and the actual current repository. Follow the master contract, scope boundaries, acceptance matrix, source audit and evidence/retest policy. Start with Prompt 01 only, then STOP. Do not modify application files, switch branches, alter Git history, connect to SQL Server, read private runtime data, create exports, or upload database-derived artifacts. Pin the actual checkout, reconcile the audit reference, outline the smallest bounded remediation and report the exact gates. Wait for my specific authorization for each subsequent numbered prompt. Treat all evidence as unverified until reproduced or explicitly verified; never mark unrun or blocked items PASS.

## Execution sequence

| Prompt | Purpose | Key gate |
|---|---|---|
| 00 | Instructions and pack verification | Orientation |
| 01 | Master contract and corpus review | Read-only |
| 02 | Baseline, red reproduction and guardrails | Offline |
| 03 | Indirect computed-expression and missing-root safety | B-01 / P1 |
| 04 | Typed publication value validation and independent verifier | B-02 / P1 |
| 05 | Partial profile availability and per-field comparison | B-04 / P2 |
| 06 | Cross-school source identity, coverage and comparison | B-03 / P2 |
| 07 | Versioned SQL definition fingerprints and truthful diff | B-05 / P2 |
| 08 | Cross-domain integration, legacy and security invariants | Offline |
| 09 | Targeted regressions and acceptance traceability | Offline |
| 10 | Version, operator documentation and evidence migrations | Offline |
| 11 | Complete offline suite and independent security audit | Offline |
| 12 | Windows/Python 3.11 exact-candidate CI | CI |
| 13 | Separately authorized DB1 read-only validation | Live gate |
| 14 | Separately authorized DB2 read-only validation | Live gate |
| 15 | Real offline DB1-vs-DB2 comparison and compatibility | Offline smoke |
| 16 | Export, report regeneration and same-DB history smoke | Offline smoke |
| 17 | Independent end-to-end fine-comb and freeze decision | Final gate |

Prompt 05 deliberately precedes 06: object/metric availability must be trustworthy before making cross-school comparison claims. Prompt 07 follows 06 so definition fingerprints are integrated into the comparison contract.

## Immediate operational restrictions

Until the affected gates are accepted, do not run safe-profile/full-readonly against school databases outside controlled and independently authorized validation, do not publish database-derived Git exports, and do not rely on the cross-school comparison to choose ERP unification changes. Metadata modes require ordinary least-privilege/safe-window approval and honest uncertainty. No public database evidence, raw SQL results, sensitive definitions, secrets, private logs, or reversible masks may be committed. Full-readonly live testing is explicitly excluded.

If an environment, authorization, dependency, or real snapshot is unavailable, complete safe offline work and report BLOCKED. Never invent live evidence or declare a freeze with unresolved mandatory gates.
