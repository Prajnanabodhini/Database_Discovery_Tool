# Source findings reference — v3.1.4

**Exact audited revision:** `3e01bb90cd7194af8dc9d92f44371aa60ef86393`  
**Daybreak run:** `wfr_10fea0cbd46280ff3cfff1fdec5b0534e5b33cf214d96f21c7a08a52ad027b97`  
**Output:** `wfo_c9dfe244ea70353cbd93c6ea0860a3ae329111fd0e58b159431c36b46f5cdd7f`  
**Scan completed:** 29 Dec 2026 23:44:33 UTC (30 Dec IST), status completed; no output validation warning. 9 results; complete pagination. All were NEW when retrieved. Scanner severity is preserved; pack priority is an explicitly proposed remediation priority. Static source acceptance does not mean an actual attack or data incident. R-01/R-02/R-03 are independently reproduced offline concerns and D-01 is a document/status reconciliation. Do not change Daybreak status without owner request.

| ID | Finding | Source severity | Pack priority | Owning prompt | Source |
|---|---|---|---|---|---|
| DB-01 | Guard file access across validation/use | high | P1 | 04 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f) |
| DB-02 | Authenticate and authorize the local operator | high | P1 | 03 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19) |
| DB-03 | Contain all run descendant reads | high | P1 | 04 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886) |
| DB-04 | Minimize SQL Agent metadata persistence | high | P1 | 05 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a) |
| DB-05 | Secure authenticated SQL transport | high | P1 | 06 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269) |
| DB-06 | Spreadsheet-safe serialization contract | medium | P2 | 08 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e) |
| DB-07 | Make SQL Agent scope separate and explicit | medium | P2 | 05 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6) |
| DB-08 | Bound comparison resources and cached results | medium | P2 | 12 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd) |
| DB-09 | Default deny exact values without reviewed publication authorization | medium | P2 | 09 | [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580) |
| R-01 | Complete indirect read dependency proof | independent P1 | P1 | 07 | Independent audit |
| R-02 | Gate every comparison by positive evidence | independent P2 | P2 | 10 | Independent audit |
| R-03 | Separate permission identity from absence proof | independent P2 | P2 | 11 | Independent audit |
| D-01 | Reconcile current status without rewriting history | documentation | DOC | 15 | Independent audit |

## DB-01 — Guard file access across validation/use

- Original finding: Symlink-swap races can make file routes disclose arbitrary app-readable files.
- Disposition at audit: new; accepted (Static source review); confidence: medium.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_95f2bbae1aca8870e8b51ed71a5f292f); canonical ID acf_95f2bbae1aca8870e8b51ed71a5f292f.
- Source points: [src/mssql_database_documenter/web/file_browser.py:38–56](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/file_browser.py#L38-L56), [src/mssql_database_documenter/web/routes.py:37–55](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/routes.py#L37-L55), [src/mssql_database_documenter/web/renderers.py:98–129](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/renderers.py#L98-L129).
- Required remedy: Resolve and read an immutable, verified handle; reject link/reparse and nonregular targets at every boundary, enforce root ownership and secure Windows semantics, fail closed when verification unsupported. Test with temporary harmless files and deterministic mocked boundary changes.
- Scope/qualification: Conditional on lower-trust root write access or supported link mechanisms; no timing-dependent race reproduced in this audit.
- Owner prompt(s): 04; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-02 — Authenticate and authorize the local operator

- Original finding: Any local process can reuse the dashboard’s database and evidence authority.
- Disposition at audit: new; accepted (Static source review with two independent reviewers); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_182d2a9a24d71daf8feb0f5782470e19); canonical ID acf_182d2a9a24d71daf8feb0f5782470e19.
- Source points: [src/mssql_database_documenter/web/security.py:34–46](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/security.py#L34-L46), [src/mssql_database_documenter/web/templates/base.html:6–6](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/templates/base.html#L6-L6), [src/mssql_database_documenter/web/api.py:97–142](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/api.py#L97-L142), [src/mssql_database_documenter/web/routes.py:46–55](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/routes.py#L46-L55).
- Required remedy: Keep loopback, origin, CSRF and action allowlist; require independent operator authentication before private reads or jobs, use short-lived scoped sessions and enforce authorization uniformly in production routes and worker admission. Verify unauthenticated requests are denied.
- Scope/qualification: Loopback is not identity authentication. Risk depends on local trust boundary and filesystem/OS isolation; do not assume shared workstation safe.
- Owner prompt(s): 03; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-03 — Contain all run descendant reads

- Original finding: Comparison follows run-internal symlinks and returns arbitrary app-readable files.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_982799ee09e6ae5bfecc1293e83e0886); canonical ID acf_982799ee09e6ae5bfecc1293e83e0886.
- Source points: [src/mssql_database_documenter/web/file_browser.py:102–105](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/file_browser.py#L102-L105), [src/mssql_database_documenter/comparison/loaders.py:38–62](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/loaders.py#L38-L62), [src/mssql_database_documenter/comparison/engine.py:112–115](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/engine.py#L112-L115), [src/mssql_database_documenter/comparison/diff.py:437–440](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L437-L440), [src/mssql_database_documenter/web/compare_api.py:51–70](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L51-L70).
- Required remedy: Apply shared guarded artifact admission to loader, comparison, report regeneration and browser; verify manifest, checksums, regular files and containment before worker and at actual read. Recheck source identity at completion and prevent outside-file content in results.
- Scope/qualification: Source-backed descendant read issue; platform-specific link/reparse functionality and lower-trust write access matter.
- Owner prompt(s): 04; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-04 — Minimize SQL Agent metadata persistence

- Original finding: Unrecognized SQL Agent credentials can be persisted and exposed through the local UI.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_30e2e0e63d5421b1e3d509761803e35a); canonical ID acf_30e2e0e63d5421b1e3d509761803e35a.
- Source points: [src/mssql_database_documenter/programmable_queries.py:131–143](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/programmable_queries.py#L131-L143), [src/mssql_database_documenter/lineage/agent.py:34–43](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L34-L43), [src/mssql_database_documenter/lineage/agent.py:118–127](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L118-L127), [src/mssql_database_documenter/lineage/agent.py:320–360](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/agent.py#L320-L360), [src/mssql_database_documenter/lineage/stages.py:251–264](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/stages.py#L251-L264).
- Required remedy: Persist only approved metadata, safe structural references and command hashes, not raw command text or arguments; treat unknown command forms conservatively, redact metadata and error/log paths, verify no canary leaks.
- Scope/qualification: No real job commands or credentials inspected. Potential impact depends on job visibility and content.
- Owner prompt(s): 05; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-05 — Secure authenticated SQL transport

- Original finding: Default MSSQL settings expose credentials and raw discovery data to network interception.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_9aa1a3a1ee145556e308a4853ea16269); canonical ID acf_9aa1a3a1ee145556e308a4853ea16269.
- Source points: [.env.example:12–13](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/.env.example#L12-L13), [src/mssql_database_documenter/config.py:173–183](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L173-L183), [src/mssql_database_documenter/connection.py:25–40](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/connection.py#L25-L40), [src/mssql_database_documenter/profiling/stages.py:213–238](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py#L213-L238).
- Required remedy: Secure defaults: encrypted connection with verified server certificate; reject insecure remote configurations automatically, preserve explicit documented local policy only after owner approval; validate configuration before connection.
- Scope/qualification: Actual SQL Server configuration and network unverified. Do not alter credentials, server certificates or server settings without authorization.
- Owner prompt(s): 06; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-06 — Spreadsheet-safe serialization contract

- Original finding: Database-controlled CSV values and headers can execute formulas in downstream spreadsheets.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e5de699824b81f41c0a26b24d59ee57e); canonical ID acf_e5de699824b81f41c0a26b24d59ee57e.
- Source points: [src/mssql_database_documenter/profiling/sensitivity.py:126–146](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/sensitivity.py#L126-L146), [src/mssql_database_documenter/runtime.py:30–36](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/runtime.py#L30-L36), [src/mssql_database_documenter/profiling/stages.py:182–248](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py#L182-L248), [src/mssql_database_documenter/git_export.py:438–467](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/git_export.py#L438-L467), [src/mssql_database_documenter/evidence_safety.py:244–258](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/evidence_safety.py#L244-L258).
- Required remedy: Neutralize or reject formula-like headers and cells at spreadsheet-facing output boundaries, including dynamically generated sample headers; independent validator checks both. Preserve canonical logical identities and exact comparison semantics with versioned encoding.
- Scope/qualification: Depends on opening output in a formula-capable downstream client. Do not execute formulas; use harmless synthetic strings.
- Owner prompt(s): 08; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-07 — Make SQL Agent scope separate and explicit

- Original finding: Default SQL Agent discovery reads outside the configured database allowlist.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a64903b06aa2671a718322306c62cbe6); canonical ID acf_a64903b06aa2671a718322306c62cbe6.
- Source points: [src/mssql_database_documenter/config.py:116–116](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L116-L116), [src/mssql_database_documenter/programmable_queries.py:131–143](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/programmable_queries.py#L131-L143), [src/mssql_database_documenter/safety.py:112–149](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/safety.py#L112-L149), [src/mssql_database_documenter/lineage/stages.py:251–264](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/lineage/stages.py#L251-L264).
- Required remedy: Default SQL Agent discovery off; require explicit, bounded, separately authorized system-catalog scope; final SQL policy enforces current database or exact approved registered metadata capability. Record disabled/denied/unsupported states distinctly.
- Scope/qualification: Read-only query is project-owned, but system database metadata is outside ordinary configured application DB scope.
- Owner prompt(s): 05; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-08 — Bound comparison resources and cached results

- Original finding: Unbounded comparison work lets a local client exhaust workstation resources.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_3f6f422acfb688ea1466acd6ecb2fadd); canonical ID acf_3f6f422acfb688ea1466acd6ecb2fadd.
- Source points: [src/mssql_database_documenter/comparison/normalizers.py:12–27](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/normalizers.py#L12-L27), [src/mssql_database_documenter/comparison/isolated.py:55–81](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/isolated.py#L55-L81), [src/mssql_database_documenter/web/compare_api.py:23–42](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L23-L42), [src/mssql_database_documenter/web/compare_api.py:51–70](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/web/compare_api.py#L51-L70).
- Required remedy: Enforce file/field/row/result budgets, bounded worker admission/concurrency, cancellation and deadline, memory/resource limits and serialized-byte/TTL cache; no silent truncation; preserve truthful unavailable states.
- Scope/qualification: No load test against production; limits should be calibrated with synthetic benchmarks and authorized private smoke.
- Owner prompt(s): 12; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## DB-09 — Default deny exact values without reviewed publication authorization

- Original finding: The default Git export can publish exact sensitive numeric and temporal profile values.
- Disposition at audit: new; accepted (Static source review); confidence: high.
- Source: [Daybreak finding](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_0d77c62a6426494208a0ea2311e1d580); canonical ID acf_0d77c62a6426494208a0ea2311e1d580.
- Source points: [src/mssql_database_documenter/config.py:126–128](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/config.py#L126-L128), [src/mssql_database_documenter/profiling/sensitivity.py:126–146](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/sensitivity.py#L126-L146), [src/mssql_database_documenter/publication_contract.py:87–107](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/publication_contract.py#L87-L107), [src/mssql_database_documenter/git_export.py:375–425](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/git_export.py#L375-L425).
- Required remedy: Require explicit reviewed non-sensitive publication permission and typed provenance; mask/omit all Unknown native values and labels; keep aggregate-only default or equally conservative policy and independent staged verification.
- Scope/qualification: Current typed preservation is intentional under existing policy and has human-review caveats, but does not establish non-sensitivity. No actual sensitive value exposure asserted.
- Owner prompt(s): 09; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## R-01 — Complete indirect read dependency proof

- Original finding: Unproved computed dependencies behind local synonyms remain eligible.
- Disposition at audit: OPEN; reproduced offline (actual production sample stage with mocked driver); confidence: synthetic reproduction.
- Source: Independent audit; canonical ID not applicable.
- Source points: [src/mssql_database_documenter/profiling/read_safety.py:335–445](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/read_safety.py#L335-L445), [src/mssql_database_documenter/profiling/stages.py:182–239](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/profiling/stages.py#L182-L239).
- Required remedy: Normalize indirect targets to the same proof as direct tables; prove computed expressions and exact projected identities or deny without a driver call. Distinguish unknown projection from physical count-only.
- Scope/qualification: Mocked call only; no external SQL was executed.
- Owner prompt(s): 07; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## R-02 — Gate every comparison by positive evidence

- Original finding: Rejected comparison evidence can still produce a numeric delta.
- Disposition at audit: OPEN; reproduced offline (real comparison engine with duplicate synthetic identity); confidence: synthetic reproduction.
- Source: Independent audit; canonical ID not applicable.
- Source points: [src/mssql_database_documenter/comparison/engine.py:212–224](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/engine.py#L212-L224), [src/mssql_database_documenter/comparison/diff.py:269–435](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L269-L435).
- Required remedy: Reject duplicate/invalid source identities before indexing; gate every comparison branch, field and delta by trustworthy observed evidence.
- Scope/qualification: No actual historical comparison was asserted incorrect.
- Owner prompt(s): 10; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## R-03 — Separate permission identity from absence proof

- Original finding: Limited permission coverage can be mistaken for proven absence.
- Disposition at audit: OPEN; reproduced offline (producer-to-comparator with LIMITED capability evidence); confidence: synthetic reproduction.
- Source: Independent audit; canonical ID not applicable.
- Source points: [src/mssql_database_documenter/comparison/source_identity.py:51–66](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/source_identity.py#L51-L66), [src/mssql_database_documenter/reporting/stages.py:78–85](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/reporting/stages.py#L78-L85), [src/mssql_database_documenter/comparison/availability.py:583–586](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/availability.py#L583-L586), [src/mssql_database_documenter/comparison/diff.py:49–64](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/src/mssql_database_documenter/comparison/diff.py#L49-L64).
- Required remedy: LIMITED or UNKNOWN permissions must never provide absence proof solely via a fingerprint or PASS stage; require positive missing-side category coverage.
- Scope/qualification: Demonstrated only on synthetic source contracts.
- Owner prompt(s): 11; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## D-01 — Reconcile current status without rewriting history

- Original finding: Current status and historical freeze text need reconciliation.
- Disposition at audit: OPEN; source observation (README and audit ledger reconciliation); confidence: source review.
- Source: Independent audit; canonical ID not applicable.
- Source points: [README.md:7–20](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/README.md#L7-L20), [V3_1_3_REMEDIATION_REPORT.md:514–530](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/V3_1_3_REMEDIATION_REPORT.md#L514-L530), [V3_1_3_AUDIT_EVIDENCE.md:1–54](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/3e01bb90cd7194af8dc9d92f44371aa60ef86393/V3_1_3_AUDIT_EVIDENCE.md#L1-L54).
- Required remedy: Publish a dated authoritative version/status pointer and new ledger; preserve immutable prior pack, old report bodies, approvals, exceptions and evidence.
- Scope/qualification: Not a separate security severity.
- Owner prompt(s): 15; independent closure gates: 16, 17, 18 (Daybreak only), 23; affected private gates 19–22.
- Starting v3.1.4 acceptance: NOT_RUN. Actual implementation and closure must be established.


## Prior-cycle preservation map

- B-01/A-01: root and transitive proof — R-01 extends indirect unknown proof, preserve successful direct controls.
- B-02/A-02: typed admission and publication source integrity — DB-09 strengthens non-sensitivity authorization; DB-06 headers/cells; DB-01/DB-03 artifact safety. Preserve prior typed and atomicity fixes.
- B-03/A-04: cross-school aligned observation — R-03 extends missing-side permission proof.
- B-04: partial profile evidence — R-02 extends shared category rejection across comparison branches.
- B-05: exact versioned definition fingerprint — R-02 ensures rejected category cannot bypass fingerprint gate.
- Preserve masked-only sample contract, native extrema, configured allowlist, truthful partial lifecycle, exception-safe connection cleanup, independent report/manifest validation, source preservation and existing positive tests.
