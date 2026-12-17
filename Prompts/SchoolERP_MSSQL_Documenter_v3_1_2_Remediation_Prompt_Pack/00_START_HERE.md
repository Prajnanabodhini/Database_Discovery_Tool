# SchoolERP MSSQL Documenter v3.1.2 - Start here

**Purpose:** Targeted remediation of the eight findings identified in the independent review of v3.1.1. This pack is an implementation specification, not a claim that remediation has already occurred.

**Repository:** `Prajnanabodhini/Database_Discovery_Tool`  
**Reference baseline:** `7259de1ebfc32aee6b24105685de40fc7edcb760` (merged v3.1.1, 2026-09-07).  
**Branch proposal:** `v3.1.2-remediation`.  
**Product release target:** v3.1.2; proposed Python package version `0.3.2`, subject to baseline version verification and the existing version convention.

## How to use this pack

1. Extract the entire ZIP. Keep the directory structure, manifest, and checksums intact.
2. Copy this folder into the repository's `Prompts/` directory only if the owner authorizes adding it. Never delete historical packs. If the pack is supplied as an attachment instead, read it from that location until the owner authorizes tracking it.
3. Start a coding-agent session with the actual repository checkout. Supply the instruction below and `01_MASTER_REMEDIATION_PROMPT.md`. The agent must read the pack and actual checkout, not reconstruct the application from these prompts.
4. Execute the numbered prompts **one at a time, in order**. Start each from the prior accepted checkpoint. Do not ask the agent to implement every prompt in one uninterrupted change. Paste the next prompt or explicitly authorize the next numbered step after reviewing its handoff.
5. Use `IMPLEMENTATION_REPORT_TEMPLATE.md`, `ACCEPTANCE_MATRIX.md`, `FINAL_FREEZE_CHECKLIST.md`, `DO_NOT_CHANGE_SCOPE.md` and `SOURCE_FINDINGS_REFERENCE.md` throughout. The master and scope files apply to every prompt.
6. A failed gate stops progression. Document the failure, fix the smallest relevant issue, rerun the affected tests and any invalidated downstream gates. Never mark a failed or unrun test as PASS.
7. Prompts 13 and 14 are separate live-database authorization gates. Do not provide passwords in chat, copy `.env`, connect to either database, or infer consent from the presence of connection settings.
8. Prompt 16 produces a freeze recommendation only; it does not merge, tag, publish, deploy, or commit runtime evidence.

## First instruction to paste into your coding agent

> Read the entire v3.1.2 remediation prompt pack, the current repository and the historical implementation reports. Treat v3.1.2 as targeted remediation, not a rewrite. Follow the master contract, protected scope, acceptance matrix and per-prompt gates. Start with Prompt 01 and then Prompt 02 only when authorized. Do not change application code during baseline review, do not connect to MSSQL, and do not perform unapproved Git writes. Return the actual baseline, findings reproduction plan, blockers, and proposed checkpoints. Do not claim completion from documentation or historical green CI alone. STOP at the end of each prompt and wait for the next instruction.

## Execution sequence

| Prompt | Purpose | Gate |
|---|---|---|
| 00 | Instructions and pack verification | Read-only |
| 01 | Master contract and corpus review | Read-only |
| 02 | Baseline and guardrails | Offline baseline |
| 03 | Recursive dependency and indirect read safety | P1 |
| 04 | Derivative-document Git privacy | P1 |
| 05 | Fail-closed masked sample exports | P1 |
| 06 | Comparison evidence availability | P2 |
| 07 | Native-type profiling extrema | P2 |
| 08 | Configured database allowlist | P2 |
| 09 | Partial-run status and lifecycle | P2 |
| 10 | Exception-safe connection lifecycle | P2 |
| 11 | Targeted regression suite | Offline |
| 12 | Full offline and security re-audit | Offline |
| 13 | Windows CI and candidate checkpoint | CI |
| 14 | Authorized DB1 live validation | Live gate |
| 15 | Authorized DB2 live validation | Live gate |
| 16 | Export, regeneration and comparison smoke | Offline using approved evidence |
| 17 | Independent final fine-comb and freeze | Final gate |

Numbering includes a separate master, baseline and CI step. It intentionally differs from the earlier proposed 00-16 outline so the baseline and implementation gates remain distinct.

## Immediate operational restrictions until fixed

- Do not publish existing or new database-derived Git exports. `aggregate_only` alone is not sufficient in v3.1.1 because derivative documents may duplicate values.
- Do not use live view/data profiling on unknown indirect dependency paths. Metadata-only inspection still requires owner authorization and a least-privilege reader.
- Do not upload historical runtime evidence, student data, credentials, logs, environment files or raw database content to a public repository, coding agent or ticket.

The pack is designed to be useful even if live validation is unavailable: finish offline work, state the blocked gate, and report **NOT READY TO FREEZE** until all mandatory acceptance conditions are actually satisfied.
