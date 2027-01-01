# Prompt 04 — Unified file containment and guarded run admission

**Product target:** v3.1.4 / package 0.3.4 (proposed; not a release approval)  
**Prerequisite:** [03_OPERATOR_AUTHENTICATION_AND_AUTHORIZATION.md](03_OPERATOR_AUTHENTICATION_AND_AUTHORIZATION.md) accepted with actual evidence; exact current candidate identified.  
**Owning findings:** DB-01, DB-03  
**Primary inspection scope:** path_safety.py, web/file_browser.py, routes.py, renderers.py, comparison/loaders.py, worker/isolated, report_regeneration.py, git_export.py, tests.  
**Mandatory acceptance:** F01–F12 (12 criteria)  
**Authorization:** Offline synthetic implementation only. No real database or private evidence, Daybreak scan, Git publication or deployment.

## Send this complete prompt to the implementing agent

You are working in the actual repository Prajnanabodhini/Database_Discovery_Tool. Do not reconstruct the project or assume audited line numbers remain current. The audited v3.1.3 baseline is `3e01bb90cd7194af8dc9d92f44371aa60ef86393` with tree `3db066558d7acb106dd95b1a00b1c56ecf4eac98`. Reconcile current head and actual source before edits. Read 00, 01, SOURCE_AUDIT_REFERENCE, SOURCE_FINDINGS_REFERENCE, DO_NOT_CHANGE_SCOPE, EVIDENCE_AND_RETEST_POLICY and ACCEPTANCE_MATRIX. Follow repository instructions where compatible with these safety boundaries. Preserve all existing approved functionality and historical evidence unless the explicit target requires a bounded, documented change.

## Objective

Close both file access findings, which share one trust boundary but require distinct controls: safe actual opens and verified manifested-run descendants. Keep local viewing and offline comparison working.

## Finding and evidence references

- **DB-01:** Guard file access across validation/use (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f).
- **DB-03:** Contain all run descendant reads (P1); [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886).

## Work instructions

- Inventory every read/open/stat/iterate/render/download of evidence, including summary/manifest/checksums, CSV/JSON/Markdown, nested artifacts, comparison workers, regeneration and staged exports. Include path resolution from UI references and configured roots; no arbitrary path escape.
- Build/reuse one shared guarded artifact API. Validate root containment, ordinary file/type, path component identities, reject unexpected symlink/reparse/junction/hardlink policy, and ensure the object opened/read is the object validated. Do not call pathname resolution alone race-safe. Use secure handles or owner-controlled immutable snapshots with equivalent guarantees, and explicitly fail closed where the OS cannot provide proof.
- Perform admission before parsing or worker launch; verify exact manifest inventory/checksums for runs as required. Validate manifest/summary themselves, all contracted descendants, and parent directories without following untrusted links. Compare unchanged source identities after processing; prevent in-place mutation.
- Guard legacy run handling: missing or incompatible proof gets explicit unavailable/blocked state; no silent promotion or repair of original. Distinguish private source tree from sanitized output. Keep normalized run references, filename/extension presentation and original data integrity.
- Apply same primitive to raw/download/render, listing, report regeneration, comparator (direct and worker), publication source/staged scans and any file-serving new path. Use validated streams/handles, not reopen mutable pathname. Ensure file content checks, bounds and sanitized error handling at use time.
- Implement deterministic benign fixtures for invalid path, escaping links, inside-root link policy, Windows reparse/junction and controlled validation/use change. Use only temporary harmless data, not private file names/contents. Report OS limitations; privilege-dependent tests cannot be called passing when skipped.
- Test source preservation, source changed during admission, unexpected files, stale/recomputed inventory, malformed manifests/CSV, ordinary safe run and safe render/download. Combine DB-02 authenticated request guards, not use auth as substitute for containment.
- Keep secure temp snapshots private with lifecycle cleanup, preserve source hashes, verify no unexpected output roots, fail without partial publishable derivative.

## Mandatory test and evidence rules

Use only the authorized mode for this prompt. For offline programming/test prompts, use temporary benign synthetic fixtures, deterministic mocks, test clients and small bounded budgets. Do not execute, disclose, test against or copy actual credentials, private school evidence, unapproved database/server operations, real unsafe files or external endpoints. A historical scan assertion is not a runtime demonstration. Do not claim PASS from a spec, code inspection alone when actual test is required, a guessed output, a skipped check or a historic result. Report exact source, test selection, actual observed vs expected outcome, counts/exit status, source/file preservation, platform limitations and negative/positive regression coverage. Preserve original v3.1.3 pack and historical reports. Reopen affected gate on material changes.

## Acceptance matrix — this prompt

| ID | Required outcome and evidence | Initial status |
|---|---|---|
| F01 | Complete read-path inventory (all Web readers, comparator, worker, regeneration and publication) traceable. | NOT_RUN |
| F02 | Guard rejects traversal, ambiguous root, absolute/outside paths and nonregular targets. | NOT_RUN |
| F03 | Actual open/read uses verified stable object or equivalent immutable snapshot; validation/use mock fails safely. | NOT_RUN |
| F04 | Stable nested links/reparse and manifest/summary descendants rejected before parsing. | NOT_RUN |
| F05 | Windows junction/reparse behavior verified where supported; unavailable capabilities disclosed and safe behavior proved. | NOT_RUN |
| F06 | Source run inventory/checksums/identity validated, no partial or invalid admission. | NOT_RUN |
| F07 | Direct and isolated comparison protect every descendant read, including text render and export. | NOT_RUN |
| F08 | Existing valid contained file render/raw/download and manifested run smoke pass. | NOT_RUN |
| F09 | Legacy inputs fail conservatively without source mutation or status upgrade. | NOT_RUN |
| F10 | Concurrent change, failure/cancellation and cleanup preserve roots and existing destination. | NOT_RUN |
| F11 | Authentication combined with containment; unauthorized requests never reach file loader. | NOT_RUN |
| F12 | No outside-file benign canary reaches results, errors, logs or staged derivatives; DB-01 and DB-03 separately traced. | NOT_RUN |

## Deliverables

1. Exact baseline/candidate SHA, changed/inspected paths and source-to-finding mapping; owner authorization references where required.
2. Implementation/design summary and reason-coded positive and negative behavior; include compatibility and rollback/support notes, no private contents.
3. Actual test/review/authorized run evidence with commands or tool identity, timestamps/platform, counts, limitations and sanitized artifact/hash references.
4. Update only the current cycle ledger using IMPLEMENTATION_REPORT_TEMPLATE.md; include each owning acceptance row with expected vs actual, evidence and PASS/FAIL/BLOCKED/NOT_RUN disposition.
5. Explicit remaining findings, risks, unsupported/untested scenarios and next approval.

## Stop condition

Provide guarded API contract, platform guarantees, path/consumer matrix and test evidence; stop.

Do not begin [05_SQL_AGENT_SCOPE_AND_SECRET_MINIMIZATION.md](05_SQL_AGENT_SCOPE_AND_SECRET_MINIMIZATION.md) unless owner accepts this checkpoint and separately authorizes any required operation. If the previous gate was not accepted or any required safety check fails, stop and report BLOCKED/HOLD rather than continuing.
